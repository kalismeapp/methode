#!/usr/bin/env python3
"""Collision probe: several Claude Code sessions, one working tree, no silent overwrite.

The problem: when two sessions edit the same checkout, nothing says which modified
file belongs to whom, and "git add -A" sweeps up the other session's half-done work.
The answer here is a claims register: a session that writes a file claims it, and
another session that wants to write the same file is refused while the file still
has uncommitted changes and the claim is alive.

Claims live in the git common directory (<repo>/.git/claude-claims/), so they are
never committed and are shared by every worktree of the repository; each claim is
keyed by the file's absolute path, so the same name in two worktrees is two files.

  collision_probe.py hook                PreToolUse hook for Edit|Write|MultiEdit|NotebookEdit.
                                         Refuses a write to a modified file claimed by
                                         another session; otherwise claims it for this one.
  collision_probe.py check [session]     Before a task or a commit: lists every modified file
                                         with the session that holds it, and the modified
                                         files nobody claimed (written outside the hook).
                                         With a session id, exits 1 if another session
                                         holds a modified file.
  collision_probe.py mine <session>      The files this session holds: commit exactly these,
                                         with "git commit -- <paths>".
  collision_probe.py release <session>   Drops this session's claims (after its commit).

The session id is the one Claude Code passes to hooks; inside a skill or a slash
command it is available as ${CLAUDE_SESSION_ID}.

Limits: only writes made through Claude Code's editing tools are claimed; a file
written by a shell command shows up in "check" as claimed by nobody. Only files that
git shows (tracked or untracked) are protected: an ignored file is not. A claim expires
after CLAIM_TTL_MINUTES (default 120) without a new write, so a session that died
does not hold files forever. MIT license.
"""
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

try:
    import fcntl
except ImportError:  # Windows: no lock, the race between two sessions remains
    fcntl = None

try:
    TTL = max(1, int(os.environ.get("CLAIM_TTL_MINUTES", "120"))) * 60
except ValueError:
    TTL = 120 * 60
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True)


def repo_root(cwd):
    r = git("rev-parse", "--show-toplevel", cwd=cwd)
    return Path(os.fsdecode(r.stdout.strip())) if r.returncode == 0 else None


def claims_dir(root, create=True):
    common = os.fsdecode(git("rev-parse", "--git-common-dir", cwd=root).stdout.strip())
    d = (root / common).resolve() / "claude-claims"
    if create:
        d.mkdir(parents=True, exist_ok=True)
    return d


def claim_file(d, session):
    """The session id never becomes a path: the file is named by its hash."""
    return d / (hashlib.sha256(session.encode("utf-8")).hexdigest()[:32] + ".json")


@contextmanager
def locked(d):
    if fcntl is None:
        yield
        return
    with open(d / ".lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def read_claims(f):
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("session"), str):
        return None
    files = data.get("files")
    if not isinstance(files, dict):
        files = {}
    data["files"] = {p: t for p, t in files.items() if isinstance(p, str) and isinstance(t, (int, float))}
    return data


def norm(path, fold):
    return path.casefold() if fold else path


def ignorecase(root):
    return git("config", "--bool", "core.ignorecase", cwd=root).stdout.strip() == b"true"


def load(d, fold=False):
    """{normalized absolute path: {"session", "t", "path"}} for the live claims."""
    claims, now = {}, time.time()
    if not d.is_dir():
        return claims
    for f in d.glob("*.json"):
        data = read_claims(f)
        if data is None:
            continue
        for path, t in data["files"].items():
            if math.isfinite(t) and t <= now + 60 and now - t < TTL and os.path.isabs(path):
                claims[norm(path, fold)] = {"session": data["session"], "t": t, "path": path}
    return claims


def save_claim(d, session, path):
    f = claim_file(d, session)
    data = read_claims(f) if f.exists() else None
    if data is None:
        data = {"session": session, "files": {}}
    data["files"][path] = time.time()
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        json.dump(data, out)
    os.replace(tmp, f)


def drop_claim(d, session, path):
    f = claim_file(d, session)
    data = read_claims(f) if f.exists() else None
    if data is None:
        return
    stale = [p for p in data["files"] if p.casefold() == path.casefold()]
    if not stale:
        return
    for p in stale:
        del data["files"][p]
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        json.dump(data, out)
    os.replace(tmp, f)


def modified_abs(root, fold):
    """Normalized absolute paths of the files with uncommitted changes."""
    return {norm(str(root / p), fold) for p in modified(root)}


def modified(root):
    """Paths with uncommitted changes, relative to the root, exactly as on disk."""
    out = git("status", "--porcelain=v1", "-z", "-uall", cwd=root).stdout
    entries = out.split(b"\0")
    paths, i = [], 0
    while i < len(entries):
        entry = entries[i]
        i += 1
        if len(entry) < 4:
            continue
        paths.append(os.fsdecode(entry[3:]))
        if entry[:1] in (b"R", b"C") or entry[1:2] in (b"R", b"C"):
            i += 1  # the original name of a rename or copy follows
    return paths


def hook():
    try:
        return claim_or_deny(json.load(sys.stdin))
    except (OSError, ValueError, TypeError):
        return 0  # an unreadable payload never blocks the edit, and claims nothing


def claim_or_deny(payload):
    if not isinstance(payload, dict) or payload.get("tool_name") not in WRITE_TOOLS:
        return 0
    tool_input = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    target = tool_input.get("file_path") or tool_input.get("notebook_path")
    session = payload.get("session_id")
    if not isinstance(target, str) or not isinstance(session, str) or not session:
        return 0  # without a session id, a claim would be shared by everyone: claim nothing
    target = Path(target).resolve()
    cwd = payload.get("cwd") if isinstance(payload.get("cwd"), str) else "."
    start = target.parent if target.parent.is_dir() else cwd
    if not Path(start).is_dir():
        return 0
    root = repo_root(start)
    if root is None:
        return 0
    root = root.resolve()
    try:
        target.relative_to(root)
    except ValueError:
        return 0
    fold = ignorecase(root)
    key = norm(str(target), fold)
    d = claims_dir(root)
    with locked(d):
        owner = load(d, fold).get(key)
        if owner and owner["session"] != session:
            if key in modified_abs(root, fold):
                minutes = max(0, int((time.time() - owner["t"]) // 60))
                print(json.dumps({"hookSpecificOutput": {
                    "hookEventName": "PreToolUse", "permissionDecision": "deny",
                    "permissionDecisionReason": (
                        f"{target.relative_to(root).as_posix()} has uncommitted changes held by "
                        f"another session ({owner['session'][:8]}, last write {minutes} min ago). Do "
                        "not overwrite it: work elsewhere, wait until that session commits, or ask "
                        "the user.")}}))
                return 0
            drop_claim(d, owner["session"], owner["path"])  # committed since: the claim is stale
        save_claim(d, session, str(target))
    return 0


def check(session=None):
    root = repo_root(".")
    if root is None:
        print("not a git repository")
        return 2
    root = root.resolve()
    fold = ignorecase(root)
    claims = load(claims_dir(root, create=False), fold)
    others, unclaimed, yours = [], [], []
    for path in modified(root):
        owner = claims.get(norm(str(root / path), fold))
        if owner is None:
            unclaimed.append(path)
        elif owner["session"] != session:
            others.append(f"{path}  (session {owner['session'][:8]})")
        else:
            yours.append(path)
    held = "Held by another session" if session else "Held by a session"
    for title, items in (("Yours", yours), (held, others), ("Modified, claimed by nobody", unclaimed)):
        if items:
            print(f"{title}:")
            print("\n".join(f"  {i}" for i in items))
    if not others and not unclaimed:
        print("No collision: every modified file is yours.")
    return 1 if (others and session) else 0


def mine(session):
    root = repo_root(".")
    if root is None:
        return 2
    root = root.resolve()
    claims = load(claims_dir(root, create=False))
    paths = []
    for o in claims.values():
        if o["session"] == session:
            try:
                paths.append(Path(o["path"]).relative_to(root).as_posix())
            except ValueError:
                pass  # held in another worktree
    print("\n".join(sorted(paths)))
    return 0


def release(session):
    root = repo_root(".")
    if root is None:
        return 2
    d = claims_dir(root, create=False)
    if d.is_dir():
        with locked(d):
            f = claim_file(d, session)
            if f.exists():
                f.unlink()
    return 0


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    mode, rest = sys.argv[1], sys.argv[2:]
    if mode == "hook":
        return hook()
    if mode == "check":
        return check(rest[0] if rest else None)
    if mode in ("mine", "release") and rest and rest[0]:
        return {"mine": mine, "release": release}[mode](rest[0])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
