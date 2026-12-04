"""Shared test helpers: run a guard on fictitious data."""
import subprocess
import sys
from pathlib import Path

GUARDS = Path(__file__).resolve().parent.parent


def run(script, *args, stdin=None, cwd=None):
    return subprocess.run([sys.executable, str(GUARDS / script), *map(str, args)],
                          input=stdin, capture_output=True, text=True, cwd=cwd)
