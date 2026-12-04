#!/usr/bin/env python3
"""push_queue · a shared push queue for parallel Claude Code sessions on one branch.

The problem
-----------
Several sessions work on the same branch (worktrees of one repository, or the main checkout).
Each push runs a long pre-push check (a preflight of several minutes). Git reads the remote tip
when the push starts, not when the check ends: while one session checks, another pushes, and
the first is refused with "cannot lock ref" or "non-fast-forward" after its whole check. It
merges, checks again, and may lose again (worst case for N sessions: N(N+1)/2 checks).

A plain lock fixes the refusals but not the wait: if the check runs under the lock, N sessions
still pay N checks one after another.

What this does
--------------
1. Outside the lock, in parallel with the others: fetch, merge the remote branch if it moved,
   then run the preflight on the exact commit that will be pushed, in a detached worktree (never
   on the working tree, which may hold another session's unfinished files). A red preflight stops
   here: nothing is pushed and the queue is never joined.
2. Under the lock (kernel `flock`, so a killed holder releases it; tickets give first-come order):
   fetch again. If the remote has not moved, push now. If it moved, the commits that arrived touch
   none of the files our commits touch, and what leaves is exactly the merge of the checked commit
   with the remote, merge and push: each side was checked separately. Otherwise (overlap, or a local
   commit added after the preflight) merge and run the full preflight under the lock.
3. The push carries `PUSH_QUEUE_VERIFIED=<sha>`; the example pre-push hook (skills/push-queue/SKILL.md) skips its check for
   that exact sha only.
4. Every wait and every push is appended to `<git-common-dir>/push-queue/log.jsonl`, so the queue
   can be measured instead of guessed.

Known blind spot: in the "no shared file" case, an invariant that links two files, each changed on
one side, is not re-checked. Run the full preflight on the branch on a schedule (a nightly job), or
set PUSH_QUEUE_STRICT=1 to always re-check after a merge.

Usage
-----
  push_queue.py push [<remote>]     push the current branch through the queue
  push_queue.py status              who holds the queue, who waits
  push_queue.py --self-test         two simulated sessions on a throwaway repository

Configuration (environment)
---------------------------
  PUSH_QUEUE_BRANCH     branch the queue protects (default: main)
  PUSH_QUEUE_PREFLIGHT  command run in the detached worktree (default: none, no preflight)
  PUSH_QUEUE_MAX_WAIT   seconds before giving up the wait, naming the holder (default: 2700)
  PUSH_QUEUE_STRICT     1 = always re-run the preflight after a merge under the lock

Fail-open: if the queue itself breaks before git runs, run `git push` yourself; your own pre-push
hook still checks that push, since PUSH_QUEUE_VERIFIED is not set.

Requires git 2.31 or later. The detached worktree has no ignored files, installed dependencies or
submodules: the preflight command must prepare what it needs.
"""

from __future__ import annotations

import fcntl
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BRANCH = os.environ.get("PUSH_QUEUE_BRANCH", "main")
MAX_WAIT = float(os.environ.get("PUSH_QUEUE_MAX_WAIT") or 45 * 60)  # arbitrary default
STEP = 0.3
RACE = ("cannot lock ref", "fetch first", "non-fast-forward", "[rejected]")


def say(text: str) -> None:
    print(f"[queue] {text}", file=sys.stderr, flush=True)


def git(args: list[str], cwd: str, env: dict | None = None, timeout: float = 120):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, env=env, timeout=timeout)


def out(args: list[str], cwd: str) -> str | None:
    r = git(args, cwd)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def queue_dir(cwd: str) -> Path:
    common = out(["rev-parse", "--path-format=absolute", "--git-common-dir"], cwd)
    d = Path(common) / "push-queue"
    d.mkdir(exist_ok=True)
    return d


def log(d: Path, event: str, **fields) -> None:
    try:
        with open(d / "log.jsonl", "a") as f:
            f.write(json.dumps({"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "event": event,
                                "pid": os.getpid(), **fields}) + "\n")
    except OSError:
        pass


class Turn:
    """`with Turn(d):` waits for its turn, holds it, gives it back."""

    def __init__(self, d: Path):
        self.d, self.fd, self.ticket = d, None, None

    def __enter__(self) -> "Turn":
        tickets = self.d / "tickets"
        tickets.mkdir(exist_ok=True)
        self.ticket = tickets / f"{time.time_ns():020d}-{os.getpid()}"
        self.ticket.write_text(os.getcwd())
        self.fd = os.open(self.d / "push.lock", os.O_RDWR | os.O_CREAT, 0o644)
        start, said = time.monotonic(), None
        try:
            while True:
                ahead = [t for t in sorted(tickets.iterdir())
                         if t.name < self.ticket.name and self._live(t)]
                if not ahead:
                    try:
                        fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        break
                    except BlockingIOError:
                        pass
                waited = time.monotonic() - start
                if len(ahead) != said:
                    say(f"position {len(ahead) + 1} in the queue (waited {waited:.0f} s)")
                    said = len(ahead)
                if waited > MAX_WAIT:
                    raise TimeoutError(f"waited {waited:.0f} s; holder: {self._holder()}")
                time.sleep(STEP)
        except BaseException:
            self.__exit__()
            raise
        waited = time.monotonic() - start
        (self.d / "holder.json").write_text(json.dumps({"pid": os.getpid(), "cwd": os.getcwd()}))
        self.ticket.unlink(missing_ok=True)
        self.ticket = None
        log(self.d, "wait", waited=round(waited, 1))
        return self

    def __exit__(self, *_exc) -> None:
        if self.ticket:
            self.ticket.unlink(missing_ok=True)
            self.ticket = None
        if self.fd is not None:
            holder = self.d / "holder.json"
            try:
                if json.loads(holder.read_text()).get("pid") == os.getpid():
                    holder.unlink()
            except (OSError, ValueError):
                pass
            fcntl.flock(self.fd, fcntl.LOCK_UN)
            os.close(self.fd)
            self.fd = None

    @staticmethod
    def _live(ticket: Path) -> bool:
        try:
            pid = int(ticket.name.split("-")[1])
        except (IndexError, ValueError):
            return False
        if alive(pid):
            return True
        ticket.unlink(missing_ok=True)
        return False

    def _holder(self) -> str:
        try:
            return (self.d / "holder.json").read_text()
        except OSError:
            return "unknown"


def is_ancestor(a: str, b: str, cwd: str) -> bool:
    return git(["merge-base", "--is-ancestor", a, b], cwd).returncode == 0


def sync(cwd: str, remote: str) -> tuple[str, str | None, str | None]:
    """Fetch, merge if diverged. Returns (state, remote_tip, head): ready | done | refused."""
    tracking = f"refs/remotes/{remote}/{BRANCH}"
    if git(["fetch", "-q", remote, f"+refs/heads/{BRANCH}:{tracking}"], cwd).returncode != 0:
        return "refused", None, None
    tip, head = out(["rev-parse", tracking], cwd), out(["rev-parse", "HEAD"], cwd)
    if is_ancestor(head, tip, cwd):
        say(f"{head[:9]} is already on {remote}/{BRANCH}")
        return "done", tip, head
    if not is_ancestor(tip, head, cwd):
        r = git(["merge", "--no-edit", "-q", tracking], cwd)
        if r.returncode != 0:
            git(["merge", "--abort"], cwd)
            say("merge refused by git, nothing pushed: " + " ".join((r.stderr or r.stdout).split())[:300])
            return "refused", tip, head
        head = out(["rev-parse", "HEAD"], cwd)
        say(f"merged {remote}/{BRANCH}")
    return "ready", tip, head


def preflight(cwd: str, sha: str, d: Path) -> int | None:
    """The preflight on the exact commit, in a detached worktree. None when none is configured:
    then nothing is marked verified, and your own pre-push hook checks the push as usual."""
    command = os.environ.get("PUSH_QUEUE_PREFLIGHT")
    if not command:
        return None
    temp = Path(tempfile.mkdtemp(prefix="push_queue_"))
    tree = temp / "tree"
    start = time.monotonic()
    clean = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        if git(["worktree", "add", "-q", "--detach", str(tree), sha], cwd).returncode != 0:
            say("detached worktree impossible: the preflight cannot judge this exact commit")
            rc = 1
        else:
            rc = subprocess.run(command, shell=True, cwd=tree, env=clean, stdin=subprocess.DEVNULL).returncode
    finally:
        git(["worktree", "remove", "--force", str(tree)], cwd)
        shutil.rmtree(temp, ignore_errors=True)
    log(d, "preflight", sha=sha[:12], seconds=round(time.monotonic() - start, 1), rc=rc)
    return rc


def files(a: str, b: str, cwd: str) -> set[str] | None:
    r = git(["diff", "--name-only", "--no-renames", a, b], cwd)
    return set(r.stdout.split("\n")) - {""} if r.returncode == 0 else None


def no_overlap(checked: tuple[str, str], tip: str, head: str, cwd: str) -> bool:
    """Is what leaves exactly the merge of the checked commit with the remote, and do the commits
    that arrived since our preflight touch none of the files ours touch?"""
    head0, tip0 = checked
    if os.environ.get("PUSH_QUEUE_STRICT") == "1" or not is_ancestor(tip0, tip, cwd):
        return False
    # A local commit added after the preflight was never checked: with an unchanged remote, the
    # overlap below would be empty and it would leave unchecked.
    if (out(["rev-list", "--parents", "-n", "1", head], cwd) or "").split()[1:] != [head0, tip]:
        return False
    ours, theirs = files(tip0, head0, cwd), files(tip0, tip, cwd)
    return ours is not None and theirs is not None and not (ours & theirs)


def push(cwd: str, remote: str = "origin") -> int:
    if out(["symbolic-ref", "--short", "-q", "HEAD"], cwd) is None:
        say("detached HEAD: check out a branch first")
        return 1
    d = queue_dir(cwd)
    state, tip, head = sync(cwd, remote)
    if state != "ready":
        return 0 if state == "done" else 1
    rc = preflight(cwd, head, d)
    if rc not in (0, None):
        say("preflight red: nothing pushed, the queue was not joined")
        return 1
    checked = (head, tip) if rc == 0 else None
    with Turn(d):
        for attempt in (1, 2):
            state, tip, head = sync(cwd, remote)
            if state != "ready":
                return 0 if state == "done" else 1
            if checked is None:
                verified, why = None, "no preflight configured: your pre-push hook checks"
            elif checked == (head, tip):
                verified, why = head, "remote unchanged since the preflight"
            elif no_overlap(checked, tip, head, cwd):
                verified, why = head, "remote moved without touching our files"
            else:
                why = "the commit changed since the preflight: full preflight under the lock"
                if preflight(cwd, head, d) != 0:
                    say("preflight red after merge: nothing pushed")
                    return 1
                verified = head
            say(f"pushing {head[:9]}: {why}")
            env = dict(os.environ, LC_ALL="C")  # RACE markers are git's English messages
            env.pop("PUSH_QUEUE_VERIFIED", None)
            if verified:
                env["PUSH_QUEUE_VERIFIED"] = verified
            p = subprocess.run(["git", "push", remote, f"HEAD:refs/heads/{BRANCH}"], cwd=cwd, env=env,
                               capture_output=True, text=True)
            sys.stderr.write(p.stderr)
            log(d, "push", sha=head[:12], reason=why, rc=p.returncode)
            if p.returncode == 0 or attempt == 2 or not any(m in p.stderr for m in RACE):
                return p.returncode
            say("remote moved outside the queue during the push: integrating again")
    return 1


def status(cwd: str) -> int:
    d = queue_dir(cwd)
    holder = d / "holder.json"
    print("holder:", holder.read_text() if holder.exists() else "none")
    tickets = sorted((d / "tickets").iterdir()) if (d / "tickets").exists() else []
    print("waiting:", len([t for t in tickets if Turn._live(t)]))
    return 0


def self_test() -> int:
    """Two sessions push at once. Disjoint files: both preflights run in parallel, no re-check.
    Same file: the second re-runs its preflight under the lock. Red preflight: nothing pushed."""
    root = Path(tempfile.mkdtemp(prefix="push_queue_test_"))
    failures: list[str] = []
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PUSH_QUEUE_"))}
    me = os.path.abspath(__file__)

    def sh(args: list[str], cwd: Path) -> None:
        subprocess.run(args, cwd=cwd, env=env, capture_output=True, check=True)

    def setup(name: str) -> tuple[Path, Path, Path]:
        r = root / name
        r.mkdir()
        sh(["git", "init", "-q", "--bare", "-b", "main", "origin.git"], r)
        sh(["git", "clone", "-q", "origin.git", "a"], r)
        a = r / "a"
        for k, v in (("user.name", "t"), ("user.email", "t@t"), ("commit.gpgsign", "false")):
            sh(["git", "config", k, v], a)
        sh(["git", "checkout", "-q", "-b", "main"], a)
        (a / "x.txt").write_text("1\n2\n3\n4\n5\n6\n")
        (a / "y.txt").write_text("0\n")
        sh(["git", "add", "."], a)
        sh(["git", "commit", "-q", "-m", "init"], a)
        sh(["git", "push", "-q", "origin", "main"], a)
        sh(["git", "worktree", "add", "-q", "-b", "b", str(r / "b"), "main"], a)
        log_file = r / "preflight.log"
        return a, r / "b", log_file

    def commit(tree: Path, name: str, text: str) -> None:
        (tree / name).write_text(text)
        sh(["git", "commit", "-q", "-m", text, "--", name], tree)

    def both(a: Path, b: Path, log_file: Path, preflight_cmd: str):
        e = dict(env, PUSH_QUEUE_PREFLIGHT=preflight_cmd)
        procs = []
        for tree in (a, b):
            procs.append(subprocess.Popen([sys.executable, me, "push"], cwd=tree, env=e,
                                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
            time.sleep(0.3)
        res = [(lambda o: (p.returncode, o[1]))(p.communicate(timeout=120)) for p in procs]
        lines = log_file.read_text().split("\n") if log_file.exists() else []
        return res, [l for l in lines if l]

    try:
        slow = "echo start >> {0}; sleep 1.5; echo end >> {0}"
        a, b, lf = setup("disjoint")
        commit(a, "x.txt", "1A\n2\n3\n4\n5\n6\n")
        commit(b, "y.txt", "B\n")
        res, lines = both(a, b, lf, slow.format(lf))
        if [r[0] for r in res] != [0, 0]:
            failures.append(f"disjoint: both pushes should pass {res}")
        if lines != ["start", "start", "end", "end"]:
            failures.append(f"disjoint: two preflights in parallel expected, got {lines}")

        a, b, lf = setup("overlap")
        commit(a, "x.txt", "1A\n2\n3\n4\n5\n6\n")
        commit(b, "x.txt", "1\n2\n3\n4\n5\n6B\n")
        res, lines = both(a, b, lf, slow.format(lf))
        if [r[0] for r in res] != [0, 0] or lines.count("start") != 3:
            failures.append(f"overlap: three preflights expected, the third under the lock {lines} {res}")

        # A local commit lands after the preflight: it was never checked, so it is checked under the lock.
        a, _b, lf = setup("head_moves")
        commit(a, "y.txt", "A\n")
        mark = a.parent / "done"
        moving = (f"echo start >> {lf}; if [ ! -f {mark} ]; then touch {mark}; echo z > {a}/z.txt; "
                  f"git -C {a} add z.txt; git -C {a} commit -q -m z; fi")
        r = subprocess.run([sys.executable, me, "push"], cwd=a, capture_output=True, text=True,
                           env=dict(env, PUSH_QUEUE_PREFLIGHT=moving))
        if r.returncode != 0 or lf.read_text().split().count("start") != 2:
            failures.append(f"head moves: the new local commit must get its own preflight {r.stderr[-300:]}")

        # No preflight configured: nothing is marked verified, the pre-push hook checks as usual.
        a, _b, lf = setup("no_preflight")
        hooks = a.parent / "hooks"
        hooks.mkdir()
        (hooks / "pre-push").write_text(f"#!/bin/bash\necho \"hook[${{PUSH_QUEUE_VERIFIED:-}}]\" >> {lf}\n")
        (hooks / "pre-push").chmod(0o755)
        sh(["git", "config", "core.hooksPath", str(hooks)], a)
        commit(a, "y.txt", "A\n")
        r = subprocess.run([sys.executable, me, "push"], cwd=a, capture_output=True, text=True, env=env)
        if r.returncode != 0 or lf.read_text().split() != ["hook[]"]:
            failures.append(f"no preflight: the hook must run unverified {lf.read_text() if lf.exists() else ''}")

        a, _b, lf = setup("red")
        commit(a, "y.txt", "red\n")
        r = subprocess.run([sys.executable, me, "push"], cwd=a, capture_output=True, text=True,
                           env=dict(env, PUSH_QUEUE_PREFLIGHT="exit 1"))
        remote_y = subprocess.run(["git", "show", "main:y.txt"], cwd=a.parent / "origin.git",
                                  capture_output=True, text=True, env=env).stdout
        if r.returncode == 0 or remote_y != "0\n":
            failures.append("red: a red preflight must push nothing")
    finally:
        shutil.rmtree(root, ignore_errors=True)
    for f in failures:
        print("FAIL", f)
    print("push_queue self-test:", "ok" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test()
    if argv[:1] == ["push"]:
        return push(os.getcwd(), argv[1] if len(argv) > 1 else "origin")
    if argv[:1] == ["status"]:
        return status(os.getcwd())
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
