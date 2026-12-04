#!/usr/bin/env python3
"""Check tasks/lessons.md: format of each lesson and filing under a heading.

A lesson fits on one line: `[YYYY-MM-DD] | what went wrong | rule`.
It must sit under a `## ` heading. Any line starting with `[` followed by a
digit is judged a lesson. Exits 1 on any deviation. MIT license.
"""
import re
import sys
from pathlib import Path

LESSON = re.compile(r"^\[\d{4}-\d{2}-\d{2}\] \| [^|]+ \| .+")
ATTEMPT = re.compile(r"^\[\d")


def faults(text):
    output, heading = [], False
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            heading = True
        elif ATTEMPT.match(line):
            if not LESSON.match(line):
                output.append(f"line {n}: invalid format: {line[:60]}")
            if not heading:
                output.append(f"line {n}: lesson outside any heading: {line[:60]}")
    return output


def main(argv):
    path = Path(argv[1] if len(argv) > 1 else "tasks/lessons.md")
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        print(f"unreadable: {e}")
        return 2
    found = faults(text)
    for f in found:
        print(f)
    print(f"{len(found)} fault(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
