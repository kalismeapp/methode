import tempfile
import unittest
from pathlib import Path

from helpers import run

BASE = "## D-001 · Question?\n\n- **status**: open\n- **probe**: grep x\n- **my recommendation**: yes\n"


def verdict(body):
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "DECISIONS.md"
        p.write_text(body, encoding="utf-8")
        return run("decisions_lint.py", p)


class TestDecisionsLint(unittest.TestCase):
    def test_reversible_with_deadline_clean(self):
        r = verdict(BASE + "- **reversible**: yes\n- **default**: apply X before 15-01-2027\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_irreversible_without_default_clean(self):
        r = verdict(BASE + "- **reversible**: no\n- **default**: none\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_missing_field_faulty(self):
        r = verdict("## D-002 · Q?\n\n- **status**: open\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("D-002", r.stdout)
        self.assertIn("probe", r.stdout)

    def test_reversible_without_deadline_faulty(self):
        r = verdict(BASE + "- **reversible**: yes\n- **default**: apply X\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("deadline", r.stdout)

    def test_irreversible_with_default_faulty(self):
        r = verdict(BASE + "- **reversible**: no\n- **default**: apply X before 15-01-2027\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("irreversible", r.stdout)

    def test_closed_block_ignored(self):
        self.assertEqual(verdict("## D-003 · Q?\n\n- **status**: closed\n").returncode, 0)


if __name__ == "__main__":
    unittest.main()
