import subprocess
import sys
import unittest
from pathlib import Path

GUARD = Path(__file__).resolve().parent.parent / "push_queue.py"


class TestPushQueue(unittest.TestCase):
    def test_self_test(self):
        # Disjoint files, overlapping files and a red preflight, on throwaway repositories.
        r = subprocess.run([sys.executable, str(GUARD), "--self-test"], capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
