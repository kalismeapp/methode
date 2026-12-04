#!/usr/bin/env python3
"""Gate self-test: a green gate proves nothing until you have seen it turn red.

For each gate in tools/gates.json (or the path given as argument):
  1. copy the repository into a temporary folder;
  2. run the command: it must exit 0 (the control run);
  3. append the defect at the end of the file and rerun: it must exit non-zero.

Verdicts: healthy, blind (green despite the defect), already red (control run
failing, missing command included: the counter-test then proves nothing), no
counter-test. Exits 1 on any verdict other than healthy, 2 when the register is
unreadable or empty: "I could not look" is never a green.

Repository root: the parent of the folder holding the register (the register
lives in tools/gates.json, commands run from the root). MIT license.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IGNORED = shutil.ignore_patterns(".git", "node_modules", "__pycache__", ".venv")
TIMEOUT = 120  # seconds per command


def run(command, cwd):
    try:
        return subprocess.run(command, cwd=cwd, capture_output=True,
                              timeout=TIMEOUT).returncode
    except (OSError, subprocess.TimeoutExpired):
        return 99  # missing or stuck command: never a green


def judge(gate, root):
    """Return (verdict, detail) for one gate."""
    if not isinstance(gate, dict) or not gate.get("command"):
        return "no counter-test", "entry without a command"
    ct = gate.get("counter_test")
    if not isinstance(ct, dict) or not ct.get("file") or not ct.get("injection"):
        return "no counter-test", "counter_test field incomplete"
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "repo"
        try:
            shutil.copytree(root, copy, ignore=IGNORED, symlinks=True)
        except (OSError, shutil.Error) as e:
            return "no counter-test", f"repository could not be copied: {e}"
        target = (copy / str(ct["file"])).resolve()
        if not target.is_relative_to(copy.resolve()):
            return "no counter-test", f"file outside the repository: {ct['file']}"
        if not target.is_file():
            return "no counter-test", f"file missing: {ct['file']}"
        if run(gate["command"], copy) != 0:
            return "already red", "the control run exits non-zero before injection"
        with open(target, "a", encoding="utf-8") as f:
            f.write(ct["injection"])
        if run(gate["command"], copy) == 0:
            return "blind", "green despite the injected defect"
    return "healthy", "red on the injected defect"


def main(argv):
    path = Path(argv[1] if len(argv) > 1 else "tools/gates.json")
    try:
        gates = json.loads(path.read_text(encoding="utf-8"))["gates"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"register unreadable ({path}): {e}")
        return 2
    if not isinstance(gates, list) or not gates:
        print(f"register empty or malformed ({path}): nothing was checked")
        return 2
    root = path.resolve().parent.parent
    failed = False
    for gate in gates:
        verdict, detail = judge(gate, root)
        name = gate.get("name", "?") if isinstance(gate, dict) else "?"
        print(f"[{verdict}] {name}: {detail}")
        if isinstance(gate, dict) and not gate.get("does_not_cover"):
            print("   warning: does_not_cover is empty")
        failed |= verdict != "healthy"
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
