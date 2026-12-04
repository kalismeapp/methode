import json
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import run

# Fictitious gate: exits 1 if the file contains DEFECT. The blind one looks at nothing.
HEALTHY = ["python3", "-c", "import sys; sys.exit('DEFECT' in open('a.txt').read())"]
BLIND = ["python3", "-c", "pass"]
RED = ["python3", "-c", "import sys; sys.exit(1)"]
CT = {"file": "a.txt", "injection": "DEFECT\n"}


def verdict(*gates):
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        (root / "tools").mkdir()
        (root / "a.txt").write_text("clean\n", encoding="utf-8")
        reg = root / "tools" / "gates.json"
        reg.write_text(json.dumps({"gates": list(gates)}), encoding="utf-8")
        return run("gate_selftest.py", reg)


def gate(name, cmd, ct=CT):
    g = {"name": name, "command": cmd, "covers": "x", "does_not_cover": "y"}
    if ct:
        g["counter_test"] = ct
    return g


class TestSelftest(unittest.TestCase):
    def test_healthy_gate_clean(self):
        r = verdict(gate("healthy", HEALTHY))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("[healthy]", r.stdout)

    def test_blind_gate_faulty(self):
        r = verdict(gate("blind", BLIND))
        self.assertEqual(r.returncode, 1)
        self.assertIn("[blind]", r.stdout)

    def test_no_counter_test_faulty(self):
        r = verdict(gate("bare", HEALTHY, ct=None))
        self.assertEqual(r.returncode, 1)
        self.assertIn("[no counter-test]", r.stdout)

    def test_already_red_faulty(self):
        r = verdict(gate("red", RED))
        self.assertEqual(r.returncode, 1)
        self.assertIn("[already red]", r.stdout)

    def test_missing_command_faulty(self):
        r = verdict(gate("absent", ["command-that-does-not-exist"]))
        self.assertEqual(r.returncode, 1)
        self.assertIn("[already red]", r.stdout)

    def test_shipped_example_on_fictitious_repo(self):
        """Both gates of gates.example.json are healthy on a clean repository."""
        guards = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "tools").mkdir()
            (root / "tasks").mkdir()
            (root / "guards").mkdir()
            for name in ("decisions_lint.py", "lessons_lint.py"):
                (root / "guards" / name).write_text((guards / name).read_text(encoding="utf-8"), encoding="utf-8")
            (root / "DECISIONS.md").write_text("# Register\n", encoding="utf-8")
            (root / "tasks" / "lessons.md").write_text("## Tests\n\n[2026-06-15] | a | b\n", encoding="utf-8")
            (root / "tools" / "gates.json").write_text((guards / "gates.example.json").read_text(encoding="utf-8"), encoding="utf-8")
            r = run("gate_selftest.py", root / "tools" / "gates.json")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(r.stdout.count("[healthy]"), 2)

    def test_empty_register_is_not_a_green(self):
        self.assertEqual(verdict().returncode, 2)

    def test_malformed_entries_get_a_verdict(self):
        r = verdict(5, {"name": "nocmd", "counter_test": CT},
                    gate("oddct", HEALTHY, ct=None) | {"counter_test": "a.txt"})
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(r.stdout.count("[no counter-test]"), 3)

    def test_injection_never_leaves_the_copy(self):
        with tempfile.TemporaryDirectory() as outside:
            victim = Path(outside) / "victim.txt"
            victim.write_text("clean\n", encoding="utf-8")
            r = verdict(gate("escape", HEALTHY, ct={"file": str(victim), "injection": "DEFECT\n"}))
            self.assertIn("[no counter-test] escape: file outside", r.stdout)
            self.assertEqual(victim.read_text(encoding="utf-8"), "clean\n")

if __name__ == "__main__":
    unittest.main()
