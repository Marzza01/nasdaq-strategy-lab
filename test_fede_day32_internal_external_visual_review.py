import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "reports" / "fede_day32_structure_external_visual_evidence_2026-12-05" / "manifest.json"
REVIEW = ROOT / "FEDE_DAY32_INTERNAL_EXTERNAL_VISUAL_CROSSCHECK_2026-12-05.md"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
QUESTIONS = ROOT / "reports" / "methodology_source_review_questions_2026-12-03.json"
TRACKER = ROOT / "reports" / "methodology_task_tracker_2026-12-03.json"


class FedeDay32InternalExternalVisualReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.review = REVIEW.read_text(encoding="utf-8")
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
        cls.tracker = json.loads(TRACKER.read_text(encoding="utf-8"))

    def test_manifest_and_all_frame_hashes_are_valid(self):
        self.assertEqual(self.manifest["source"]["video_id"], "f6s15gIdifA")
        self.assertEqual(self.manifest["source"]["source_resolution"], "1920x1080")
        self.assertEqual(self.manifest["frame_count"], 20)
        self.assertEqual(len(self.manifest["frames"]), 20)
        for frame in self.manifest["frames"]:
            path = MANIFEST.parent / frame["file"]
            self.assertTrue(path.is_file(), frame["file"])
            self.assertEqual(
                hashlib.sha256(path.read_bytes()).hexdigest(),
                frame["sha256"],
                frame["file"],
            )

    def test_manifest_covers_both_daily_panels_and_nested_timeframes(self):
        timestamps = {x["timestamp"] for x in self.manifest["frames"]}
        for timestamp in ["06:40", "06:50", "07:00", "07:20", "07:45",
                          "07:55", "08:00", "08:05", "08:10", "08:13", "08:15", "08:20", "08:25"]:
            self.assertIn(timestamp, timestamps)
        self.assertIn("MNQ Daily", self.review)
        self.assertIn("MES Daily", self.review)
        self.assertIn("MNQ panel is changed to 4H", self.review)
        self.assertIn("MNQ temporarily on Weekly", self.review)
        self.assertIn("A new frame at 08:13 was extracted", self.review)
        self.assertIn("right MES Daily panel remains visible without a matching labelled FVG box", self.review)

    def test_daily_semantics_are_not_flattened_into_generic_range(self):
        self.assertIn("three-candle Daily FVG", self.review)
        self.assertIn("relevant Daily swing high or swing low", self.review)
        self.assertIn("lower-timeframe structure", self.review)
        self.assertIn("not confirmed", self.review)
        self.assertIn("not a guaranteed", self.review)

    def test_f01_06_remains_partial_and_unselected(self):
        answer = next(x for x in self.answers["answers"] if x["id"] == "F01-06")
        question = next(x for x in self.questions["cases"] if x["id"] == "F01-06")
        self.assertEqual(answer["review_status"], "partial")
        self.assertFalse(answer["original_audio_verified"])
        self.assertIsNone(answer["exact_reference_levels"])
        self.assertFalse(answer["source_matched_replay_verified"])
        self.assertIsNone(answer["final_conclusion"])
        self.assertFalse(answer["eligible_for_trade_signal"])
        visual = answer["two_chart_visual_adjudication"]
        self.assertEqual(visual["left_panel"]["instrument"], "MNQ")
        self.assertEqual(visual["right_panel"]["instrument"], "MES")
        self.assertIn("does not establish identical internal ranges", visual["interpretation"])
        self.assertEqual(question["review_status"], "partial")
        self.assertIsNone(question["reference_levels"])

    def test_f01_remains_active_and_f02_is_not_activated(self):
        f01 = next(x for x in self.tracker["tasks"] if x["id"] == "F01")
        f02 = next(x for x in self.tracker["tasks"] if x["id"] == "F02")
        self.assertEqual(f01["status"], "in_progress")
        self.assertEqual(f02["status"], "pending")
        self.assertIn("F01-06 Day32 defines Daily internal liquidity", " ".join(f01["blockers"]))

    def test_no_signal_or_backtest_trade_is_enabled(self):
        self.assertIn("No strategy code, trade signal, backtest trade or live order is enabled", self.review)


if __name__ == "__main__":
    unittest.main()
