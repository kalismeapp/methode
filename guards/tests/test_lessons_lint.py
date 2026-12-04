import tempfile
import unittest
from pathlib import Path

from helpers import run


def verdict(body):
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "lessons.md"
        p.write_text(body, encoding="utf-8")
        return run("lessons_lint.py", p)


class TestLessonsLint(unittest.TestCase):
    def test_clean(self):
        r = verdict("# Lessons\n\n## Tests\n\n[2026-06-15] | a false green | run the counter-test\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_faulty_format(self):
        r = verdict("## Tests\n\n[2026-6-15] | a false green | rule\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("format", r.stdout)

    def test_missing_rule_faulty(self):
        self.assertEqual(verdict("## Tests\n\n[2026-06-15] | only the finding\n").returncode, 1)

    def test_outside_heading_faulty(self):
        r = verdict("[2026-06-15] | a finding | a rule\n\n## Tests\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("outside any heading", r.stdout)


if __name__ == "__main__":
    unittest.main()
