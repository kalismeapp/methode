#!/usr/bin/env python3
"""The Second's radar: a Claude Code hook that makes the assistant look up from the task.

Two modes, both reading the hook JSON on stdin:

  second_radar.py message   UserPromptSubmit hook. Looks for families of signal in
                            the user's message (money, deadline, budding idea,
                            anticipation gap, validation). On a match, it injects a
                            short "[THE SECOND] ..." instruction as additional
                            context, and appends the signal to a private log.
  second_radar.py session   SessionStart hook. Replays the signals logged in the
                            last 7 days for the same project, so a new session knows
                            what was said in an earlier one. SECOND_RADAR_GLOBAL=1
                            replays every project's signals instead.

The log lives OUTSIDE the repository (default ~/.claude/second/signals.jsonl,
override with SECOND_RADAR_LOG), readable by you only, because what the user says
is not project data. It keeps the first 160 characters of each flagged message:
anything pasted there (a secret, a client's words, third-party text) is replayed
into a later session as the user's own words. Do not use it where that matters.
It is trimmed to its last 1000 lines once it passes 512 KB.
The lexicon is a list of regular expressions per family; replace it with your own
words in guards/second_radar.json (same shape as LEXICON below).

The radar is lexical: it misses a stake worded differently. It is a net under the
assistant's own reading, not a replacement for it. It never blocks. MIT license.
"""
import json
import math
import os
import re
import sys
import time
from pathlib import Path

LEXICON = {
    "money": {
        "words": [r"\bprice\b", r"\bpricing\b", r"\bbudget\b", r"\binvoice\b", r"\bcostly\b",
                  r"\brevenue\b", r"\bquote for\b", r"[$€£]\s?\d"],
        "say": "Money is involved: do the task, then say in one line what it changes for that stake.",
    },
    "deadline": {
        "words": [r"\bdeadline\b", r"\bdue (on|by|date)\b", r"\bby (monday|tuesday|wednesday|thursday|friday|tomorrow|the end of)",
                  r"\bexpires?\b", r"\bbefore the \d"],
        "say": "A date was mentioned: set its trigger before the end of the turn (reminder or decision register).",
    },
    "budding_idea": {
        "words": [r"\bi('m| am) thinking (about|of)\b", r"\bwe should\b", r"\bwhat if\b", r"\bmaybe we\b",
                  r"\bi wonder\b"],
        "say": "A budding idea: answer the two next questions the user will ask, or propose them.",
    },
    "anticipation_gap": {
        "words": [r"\byou do have\b", r"\bdid you (check|think|forget)\b", r"\bwhy didn'?t you\b",
                  r"\byou forgot\b"],
        "say": "The user had to ask what you should have seen: answer, then check the neighboring cases.",
    },
    "validation": {
        "words": [r"\bperfect\b", r"\bwell done\b", r"\bthat works\b", r"\bi validate\b", r"\blooks great\b"],
        "say": "A delivered result was approved: record the success in the user's words, with what made the difference.",
    },
}
REPLAY_DAYS = 7


MAX_BYTES, KEEP_LINES = 512 * 1024, 1000


def valid_lexicon(lexicon):
    """True if every family has a list of compilable patterns and a 'say' string."""
    if not isinstance(lexicon, dict) or not lexicon:
        return False
    for spec in lexicon.values():
        if not (isinstance(spec, dict) and isinstance(spec.get("say"), str)
                and isinstance(spec.get("words"), list) and spec["words"]):
            return False
        try:
            for w in spec["words"]:
                re.compile(w)
        except (re.error, TypeError):
            return False
    return True


def load_lexicon():
    custom = Path(__file__).with_suffix(".json")
    if custom.exists():
        try:
            lexicon = json.loads(custom.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            lexicon = None
        if valid_lexicon(lexicon):
            return lexicon
    return LEXICON


def log_path():
    path = Path(os.environ.get("SECOND_RADAR_LOG") or Path.home() / ".claude" / "second" / "signals.jsonl")
    return path if path.is_absolute() else Path.home() / path  # never inside the project


def detect(text, lexicon):
    """Families whose words appear in text, in lexicon order."""
    return [family for family, spec in lexicon.items()
            if any(re.search(w, text, re.I) for w in spec["words"])]


def emit(event, context):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}))


def project(payload):
    cwd = payload.get("cwd")
    return cwd if isinstance(cwd, str) else ""


def on_message(payload, lexicon):
    prompt = payload.get("prompt")
    if not isinstance(prompt, str):
        return
    families = detect(prompt, lexicon)
    if not families:
        return
    path = log_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as f:
            for family in families:
                f.write(json.dumps({"t": time.time(), "family": family, "cwd": project(payload),
                                    "excerpt": prompt[:160]}) + "\n")
        if path.stat().st_size > MAX_BYTES:
            kept = path.read_text(encoding="utf-8", errors="replace").splitlines()[-KEEP_LINES:]
            path.write_text("\n".join(kept) + "\n", encoding="utf-8")
    except OSError:
        pass
    emit("UserPromptSubmit", "\n".join(f"[THE SECOND] {lexicon[f]['say']}" for f in families))


def on_session(payload):
    path = log_path()
    if not path.exists():
        return
    since = time.time() - REPLAY_DAYS * 86400
    everywhere = os.environ.get("SECOND_RADAR_GLOBAL") == "1"
    here = project(payload)
    lines = []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return
    for line in text.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if not isinstance(e, dict) or not isinstance(e.get("t"), (int, float)):
            continue
        if not math.isfinite(e["t"]) or e["t"] > time.time() + 60:
            continue
        if e["t"] < since or e.get("family") == "validation":
            continue
        if not everywhere and e.get("cwd") != here:
            continue
        day = time.strftime("%d-%m", time.localtime(e["t"]))
        name = Path(str(e.get("cwd") or ".")).name
        lines.append(f"- {e.get('family')} · {day} ({name}): \"{e.get('excerpt', '')}\"")
    if lines:
        emit("SessionStart", "[THE SECOND] What the user said in earlier sessions in the last "
             f"{REPLAY_DAYS} days (their words, not a state: verify before relying on it):\n"
             + "\n".join(lines[-8:]))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "message"
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    if mode == "session":
        on_session(payload)
    else:
        on_message(payload, load_lexicon())
    return 0


if __name__ == "__main__":
    sys.exit(main())
