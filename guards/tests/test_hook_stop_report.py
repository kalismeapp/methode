import json
import tempfile
import unittest
from pathlib import Path

from helpers import run

REPORT = "What I did\n- one point\n\nWhat remains\n- nothing\n"
LINES = "Capitalization: nothing\nThe Second: nothing\n"


def hook(payload):
    return run("hook_stop_report.py", stdin=json.dumps(payload))


class TestHook(unittest.TestCase):
    def test_complete_report_passes(self):
        r = hook({"last_assistant_message": REPORT + LINES})
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_report_without_lines_blocks(self):
        r = hook({"last_assistant_message": REPORT})
        self.assertEqual(r.returncode, 0)
        output = json.loads(r.stdout)
        self.assertEqual(output["decision"], "block")
        self.assertIn("Capitalization", output["reason"])
        self.assertIn("The Second", output["reason"])

    def test_one_line_blocks_the_other(self):
        output = json.loads(hook({"last_assistant_message": REPORT + "Capitalization: nothing\n"}).stdout)
        self.assertIn("The Second", output["reason"])
        self.assertNotIn("Capitalization", output["reason"])

    def test_ordinary_message_passes(self):
        self.assertEqual(hook({"last_assistant_message": "Hello"}).stdout, "")

    def test_phrase_inside_paragraph_passes(self):
        msg = "I am looking at what remains in the cache, then at what I did yesterday."
        self.assertEqual(hook({"last_assistant_message": msg}).stdout, "")

    def test_markdown_headings_arm(self):
        msg = "## 1. What I did\n- x\n\n**What remains**\n- nothing\n"
        self.assertEqual(json.loads(hook({"last_assistant_message": msg}).stdout)["decision"], "block")

    def test_second_not_handled_blocks(self):
        msg = REPORT + "Capitalization: nothing\nThe Second: saw a defect, not handled\n"
        output = json.loads(hook({"last_assistant_message": msg}).stdout)
        self.assertIn("not handled", output["reason"])

    def test_anti_loop(self):
        r = hook({"last_assistant_message": REPORT, "stop_hook_active": True})
        self.assertEqual(r.stdout, "")

    def test_transcript_reading(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "s.jsonl"
            lines = [
                {"type": "user", "message": {"role": "user", "content": "go"}},
                {"type": "assistant", "message": {"role": "assistant",
                 "content": [{"type": "text", "text": REPORT}]}},
            ]
            p.write_text("\n".join(json.dumps(x) for x in lines), encoding="utf-8")
            r = hook({"transcript_path": str(p)})
        self.assertEqual(json.loads(r.stdout)["decision"], "block")

    def test_unreadable_payload_does_not_block(self):
        r = run("hook_stop_report.py", stdin="not json")
        self.assertEqual((r.returncode, r.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
