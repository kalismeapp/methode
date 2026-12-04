import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from helpers import run


class TestCollisionProbe(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        (self.repo / "a.txt").write_text("a\n")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, session, name="a.txt"):
        payload = {"tool_name": "Edit", "session_id": session, "cwd": str(self.repo),
                   "tool_input": {"file_path": str(self.repo / name)}}
        return run("collision_probe.py", "hook", stdin=json.dumps(payload), cwd=self.repo)

    def test_first_writer_claims_the_file(self):
        r = self.write("session-one")
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        mine = run("collision_probe.py", "mine", "session-one", cwd=self.repo)
        self.assertEqual(mine.stdout.strip(), "a.txt")

    def test_second_writer_is_refused(self):
        self.write("session-one")
        r = self.write("session-two")
        decision = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual(decision["permissionDecision"], "deny")
        self.assertIn("a.txt", decision["permissionDecisionReason"])

    def test_release_frees_the_file(self):
        self.write("session-one")
        run("collision_probe.py", "release", "session-one", cwd=self.repo)
        self.assertEqual(self.write("session-two").stdout, "")

    def test_check_flags_a_file_held_by_another_session(self):
        self.write("session-one")
        r = run("collision_probe.py", "check", "session-two", cwd=self.repo)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Held by another session", r.stdout)
        self.assertEqual(run("collision_probe.py", "check", "session-one", cwd=self.repo).returncode, 0)

    def test_check_reports_unclaimed_changes(self):
        r = run("collision_probe.py", "check", cwd=self.repo)
        self.assertEqual(r.returncode, 0)
        self.assertIn("claimed by nobody", r.stdout)

    def test_other_tools_are_ignored(self):
        payload = {"tool_name": "Read", "session_id": "s", "tool_input": {"file_path": str(self.repo / "a.txt")}}
        r = run("collision_probe.py", "hook", stdin=json.dumps(payload), cwd=self.repo)
        self.assertEqual(r.stdout, "")

    def test_session_id_never_becomes_a_path(self):
        (self.repo / "package.json").write_text("{}")
        self.write("../../package")
        run("collision_probe.py", "release", "../../package", cwd=self.repo)
        self.assertEqual((self.repo / "package.json").read_text(), "{}")

    def test_committed_file_is_free_again(self):
        self.write("session-one")
        subprocess.run(["git", "-C", str(self.repo), "add", "a.txt"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@t",
                        "-c", "core.hooksPath=/dev/null", "commit", "-qm", "c"], check=True)
        self.assertEqual(self.write("session-two").stdout, "")
        mine = run("collision_probe.py", "mine", "session-two", cwd=self.repo)
        self.assertEqual(mine.stdout.strip(), "a.txt")

    def test_accented_name_is_matched(self):
        (self.repo / "café b.txt").write_text("x")
        self.write("session-one", name="café b.txt")
        r = run("collision_probe.py", "check", "session-one", cwd=self.repo)
        self.assertIn("Yours:\n  café b.txt", r.stdout)

    def test_malformed_claims_file_is_skipped(self):
        self.write("session-one")
        d = self.repo / ".git" / "claude-claims"
        (d / "broken.json").write_text("[]")
        (d / "odd.json").write_text('{"session": 3, "files": {"a.txt": "x"}}')
        self.assertEqual(run("collision_probe.py", "check", cwd=self.repo).returncode, 0)
        self.assertIn("deny", self.write("session-two").stdout)

    def test_no_session_id_claims_nothing(self):
        payload = {"tool_name": "Write", "cwd": str(self.repo),
                   "tool_input": {"file_path": str(self.repo / "a.txt")}}
        run("collision_probe.py", "hook", stdin=json.dumps(payload), cwd=self.repo)
        self.assertEqual(self.write("session-two").stdout, "")

    def test_same_name_in_two_worktrees_is_two_files(self):
        subprocess.run(["git", "-C", str(self.repo), "add", "a.txt"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@t",
                        "-c", "core.hooksPath=/dev/null", "commit", "-qm", "c"], check=True)
        other = Path(self.tmp.name + "-wt")
        subprocess.run(["git", "-C", str(self.repo), "worktree", "add", "-q", str(other)], check=True)
        self.addCleanup(subprocess.run, ["rm", "-rf", str(other)])
        (self.repo / "a.txt").write_text("changed by one\n")
        self.write("session-one")
        (other / "a.txt").write_text("changed by two\n")
        payload = {"tool_name": "Edit", "session_id": "session-two", "cwd": str(other),
                   "tool_input": {"file_path": str(other / "a.txt")}}
        self.assertEqual(run("collision_probe.py", "hook", stdin=json.dumps(payload), cwd=other).stdout, "")
        self.assertEqual(self.write("session-one").stdout, "")
        self.assertEqual(run("collision_probe.py", "mine", "session-one", cwd=self.repo).stdout.strip(), "a.txt")

    def test_other_case_is_the_same_file_where_case_is_ignored(self):
        subprocess.run(["git", "-C", str(self.repo), "config", "core.ignorecase", "true"], check=True)
        self.write("session-one")
        r = self.write("session-two", name="A.txt")
        self.assertIn("deny", r.stdout)

    def test_odd_payload_never_crashes(self):
        for payload in ({"tool_name": "Edit", "session_id": "s", "cwd": 5,
                         "tool_input": {"file_path": "/nowhere/at/all/x"}},
                        {"tool_name": "Edit", "session_id": "s", "tool_input": {"file_path": "a\u0000b"}}):
            r = run("collision_probe.py", "hook", stdin=json.dumps(payload), cwd=self.repo)
            self.assertEqual((r.returncode, r.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
