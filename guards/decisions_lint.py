#!/usr/bin/env python3
"""Form check for the decision register (DECISIONS.md by default).

A block starts with `## D-NNN · question`. When its status is "open":
  - it carries the fields probe, reversible, default, my recommendation;
  - reversible: the default carries a DD-MM-YYYY deadline;
  - irreversible: the default is "none" (never a deadline that would decide alone).
Fields are written `- **field**: value`. Exits 1 on any deviation. MIT license.
"""
import re
import sys
from pathlib import Path

TITLE = re.compile(r"^##\s+(D-\d+)\b")
FIELD = re.compile(r"^\s*[-*]\s*\**\s*([^:*\n]+?)\s*\**\s*:\s*\**\s*(.*)$")
DATE = re.compile(r"\b\d{2}-\d{2}-\d{4}\b")
REQUIRED = ("probe", "reversible", "default", "my recommendation")


def blocks(text):
    """Return {id: {field: value}}, first occurrence of each field."""
    result, current = {}, None
    for line in text.splitlines():
        t = TITLE.match(line)
        if t:
            current = result.setdefault(t.group(1), {})
        elif current is not None:
            f = FIELD.match(line)
            if f:
                current.setdefault(f.group(1).strip().lower(), f.group(2).strip())
    return result


def faults(text):
    output = []
    for ident, fields in blocks(text).items():
        if not fields.get("status", "").lower().startswith("open"):
            continue
        for name in REQUIRED:
            if not fields.get(name):
                output.append(f'{ident}: field "{name}" missing or empty')
        rev = fields.get("reversible", "").lower()
        default = fields.get("default", "")
        if rev.startswith("yes") and default and not DATE.search(default):
            output.append(f'{ident}: field "default" has no DD-MM-YYYY deadline (reversible)')
        if rev.startswith("no") and default and not default.lower().startswith("none"):
            output.append(f'{ident}: field "default" set on an irreversible decision')
    return output


def main(argv):
    path = Path(argv[1] if len(argv) > 1 else "DECISIONS.md")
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
