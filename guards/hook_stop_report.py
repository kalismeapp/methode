#!/usr/bin/env python3
"""Claude Code Stop hook: a report hands control back with its two lines.

The harness sends JSON on stdin (session_id, transcript_path,
stop_hook_active, and depending on the version last_assistant_message). To
block the stop, the hook writes {"decision": "block", "reason": "..."} on
stdout and exits 0; to let it through, it writes nothing.

Arming: the last assistant message carries a section HEADING "What I did" or
"What remains" (at the start of a line, after #, ** or a number; the same
phrase inside a paragraph arms nothing). It then blocks if the line
"Capitalization:" is missing. The Second is optional: only when the project has
the skill (.claude/skills/second/), the line "The Second:" is required too, and
it may not admit a finding without action ("not handled", "not addressed",
"to be handled").
The stop_hook_active flag breaks the loop on the second stop. MIT license.
"""
import json
import os
import re
import sys
from pathlib import Path

REPORT = re.compile(
    r"^[ \t>]*(?:#+[ \t]*|\*\*|\d+[.)][ \t]*)*(?:\*\*)?[ \t]*(?:what i did|what remains)",
    re.I | re.M)
CAPITALIZATION = re.compile(r"capitalization[\s*_]*:", re.I)
SECOND = re.compile(r"the second[\s*_]*:", re.I)
ADMISSION = re.compile(r"the second[\s*_]*:[^\n]*\b(?:not handled|not addressed|to be handled)", re.I)


def last_message(path):
    """Text of the last assistant message in a JSONL transcript."""
    text = ""
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                m = e.get("message") if isinstance(e, dict) else None
                if e.get("type") != "assistant" or not isinstance(m, dict):
                    continue
                c = m.get("content")
                if isinstance(c, str):
                    t = c
                else:
                    t = "\n".join(b.get("text", "") for b in c or []
                                  if isinstance(b, dict) and b.get("type") == "text")
                if t.strip():
                    text = t
    except OSError:
        pass
    return text


def second_enabled(payload):
    """The Second is checked only in a project that installed its skill."""
    project = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd")
    return isinstance(project, str) and (Path(project) / ".claude" / "skills" / "second").is_dir()


def missing(message, second=False):
    """Lines absent from a report; empty list if nothing to reproach."""
    if not REPORT.search(message):
        return []
    lines = [("Capitalization:", CAPITALIZATION)] + ([("The Second:", SECOND)] if second else [])
    absent = [f'the "{name}" line' for name, pattern in lines if not pattern.search(message)]
    if second and ADMISSION.search(message):
        absent.append('the action behind "The Second:" (a finding "not handled" is not a report)')
    return absent


def main():
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return 0  # unreadable payload: do not block
    if not isinstance(payload, dict):
        return 0
    if payload.get("stop_hook_active"):
        return 0
    message = (payload.get("last_assistant_message")
               or last_message(payload.get("transcript_path") or ""))
    absent = missing(message, second_enabled(payload))
    if absent:
        reason = ("Incomplete report: "
                  + " and ".join(absent)
                  + " missing. Complete only this point, without rewriting the report.")
        print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
