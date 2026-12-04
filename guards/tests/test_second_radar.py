import json
import os
import tempfile
import unittest
from pathlib import Path

from helpers import run


class TestRadar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log = Path(self.tmp.name) / "signals.jsonl"
        os.environ["SECOND_RADAR_LOG"] = str(self.log)

    def tearDown(self):
        os.environ.pop("SECOND_RADAR_LOG", None)
        self.tmp.cleanup()

    def message(self, prompt):
        return run("second_radar.py", "message", stdin=json.dumps({"prompt": prompt, "cwd": "/x/app"}))

    def test_plain_request_stays_silent(self):
        r = self.message("rename this variable")
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        self.assertFalse(self.log.exists())

    def test_money_and_deadline_are_heard(self):
        r = self.message("the invoice is due by friday")
        self.assertEqual(r.returncode, 0)
        context = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("Money is involved", context)
        self.assertIn("A date was mentioned", context)
        self.assertEqual(len(self.log.read_text().splitlines()), 2)

    def test_session_replays_what_was_said_elsewhere(self):
        self.message("I'm thinking about a free tier")
        r = run("second_radar.py", "session", stdin=json.dumps({"cwd": "/x/app"}))
        context = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("budding_idea", context)
        self.assertIn("free tier", context)

    def test_session_does_not_replay_another_project(self):
        self.message("I'm thinking about a free tier")
        r = run("second_radar.py", "session", stdin=json.dumps({"cwd": "/y/other"}))
        self.assertEqual(r.stdout, "")

    def test_log_is_private(self):
        self.message("the invoice is due by friday")
        self.assertEqual(self.log.stat().st_mode & 0o777, 0o600)

    def test_ordinary_code_words_stay_silent(self):
        r = self.message("fix the bug due to the payment contract test")
        self.assertEqual(r.stdout, "")

    def test_corrupt_log_does_not_crash(self):
        self.log.write_bytes(b'\xff\xfe\n{"t": "x"}\n[1]\n{"t": 1e20}\n{"t": NaN}\n')
        r = run("second_radar.py", "session", stdin=json.dumps({"cwd": "/x/app"}))
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_session_without_log_stays_silent(self):
        r = run("second_radar.py", "session", stdin="{}")
        self.assertEqual((r.returncode, r.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
