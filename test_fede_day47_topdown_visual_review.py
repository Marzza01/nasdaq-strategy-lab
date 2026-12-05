import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "reports" / "fede_day47_topdown_visual_evidence_2026-12-05" / "manifest.json"
REVIEW = ROOT / "FEDE_STRUCTURE_EXTERNAL_INTERNAL_PRIMARY_REVIEW_2026-12-04.md"
REVIEW_JSON = ROOT / "reports" / "fede_structure_external_internal_primary_review_2026-12-04.json"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
TRACKER = ROOT / "reports" / "methodology_task_tracker_2026-12-03.json"


class FedeDay47TopdownVisualReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.review = REVIEW.read_text(encoding="utf-8")
        cls.review_json = json.loads(REVIEW_JSON.read_text(encoding="utf-8"))
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.tracker = json.loads(TRACKER.read_text(encoding="utf-8"))

    def test_all_day47_frame_hashes_match(self):
        frames = self.manifest["frame_extraction"]["frames"]
        self.assertEqual(self.manifest["frame_extraction"]["frame_count"], 18)
        self.assertEqual(len(frames), 18)
        for frame in frames:
            path = MANIFEST.parent / frame["file"]
            self.assertTrue(path.is_file(), frame["file"])
            self.assertEqual(
                hashlib.sha256(path.read_bytes()).hexdigest(),
                frame["sha256"],
                frame["file"],
            )

    def test_added_frames_cover_daily_4h_and_1h_examples(self):
        frames = self.manifest["frame_extraction"]["frames"]
        by_time = {x["timestamp"]: x for x in frames}
        for timestamp in ["02:02", "09:21", "19:31", "22:16"]:
            self.assertIn(timestamp, by_time)
        self.assertEqual(self.review_json["visual_evidence"]["frame_count"], 18)

    def test_timeframe_hierarchy_and_causal_swing_are_not_generalized(self):
        self.assertIn("Daily structure and bias", self.review)
        self.assertIn("very relevant 4H swing high", self.review)
        self.assertIn("causal high", self.review)
        self.assertIn("1H break", self.review)
        self.assertIn("not a confirmed universal selector", self.review)
        self.assertIn("not a human-verified transcript", self.review)

    def test_f01_answer_remains_partial(self):
        answer = next(x for x in self.answers["answers"] if x["id"] == "F01-01")
        self.assertEqual(answer["review_status"], "partial")
        self.assertIn("exact external-swing selector remains manual", answer["provisional_answer"])
        f01 = next(x for x in self.tracker["tasks"] if x["id"] == "F01")
        f02 = next(x for x in self.tracker["tasks"] if x["id"] == "F02")
        self.assertEqual(f01["status"], "in_progress")
        self.assertEqual(f02["status"], "pending")

    def test_no_trade_or_signal_is_created(self):
        self.assertEqual(self.review_json["trade_signals"], 0)
        self.assertEqual(self.review_json["backtest_trades"], 0)
        self.assertEqual(self.review_json["live_orders"], 0)


if __name__ == "__main__":
    unittest.main()
