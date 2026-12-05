import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
E26 = ROOT / "reports" / "fede_definitive_2026_primary_visual_evidence_2026-12-05"
E47 = ROOT / "reports" / "fede_day47_topdown_visual_evidence_2026-12-05"
M26 = E26 / "manifest.json"
M47 = E47 / "manifest.json"
REPORT = ROOT / "FEDE_DEFINITIVE_2026_MODEL3_PRIMARY_VISUAL_REVIEW_2026-12-05.md"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
QUESTIONS = ROOT / "reports" / "methodology_source_review_questions_2026-12-03.json"
TRACKER = ROOT / "reports" / "methodology_task_tracker_2026-12-03.json"

class FedeModel3PrimaryVisualReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m26 = json.loads(M26.read_text(encoding="utf-8"))
        cls.m47 = json.loads(M47.read_text(encoding="utf-8"))
        cls.report = REPORT.read_text(encoding="utf-8")
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
        cls.tracker = json.loads(TRACKER.read_text(encoding="utf-8"))

    def test_4k_source_is_primary_and_hash_matches(self):
        v = self.m26["source_video"]
        self.assertEqual(v["video_id"], "IzV6U0RjU7k")
        self.assertEqual(v["format_id"], "625")
        self.assertEqual((v["width"], v["height"], v["fps"]), (3840, 2160, 30))
        self.assertEqual(v["sha256"], "b16fefc9f525226a69a704919d6a0597c549a195d334bcba02d2abe866ca02f3")
        self.assertEqual(v["bytes"], 1231282568)
        self.assertEqual(self.m26["frame_extraction"]["resolution"], "3840x2160")

    def test_all_4k_and_1080p_frame_hashes_match(self):
        primary = self.m26["frame_extraction"]["frames"]
        secondary = self.m26["frame_extraction_1080p"]["frames"]
        self.assertEqual(len(primary), 32)
        self.assertEqual(len(secondary), 27)
        for group, folder in [(primary, "frames_4k"), (secondary, "frames")]:
            for item in group:
                p = E26 / item["file"]
                self.assertTrue(p.exists(), item["file"])
                b = p.read_bytes()
                self.assertEqual(len(b), item["bytes"], item["file"])
                self.assertEqual(hashlib.sha256(b).hexdigest(), item["sha256"], item["file"])

    def test_day47_source_and_frame_hashes_match(self):
        self.assertEqual(self.m47["source_video"]["video_id"], "IBQs-wdBQ6g")
        self.assertEqual(self.m47["frame_extraction"]["frame_count"], 18)
        for item in self.m47["frame_extraction"]["frames"]:
            p = E47 / item["file"]
            self.assertTrue(p.exists(), item["file"])
            b = p.read_bytes()
            self.assertEqual(len(b), item["bytes"], item["file"])
            self.assertEqual(hashlib.sha256(b).hexdigest(), item["sha256"], item["file"])

    def test_model3_visual_direction_and_loss_are_correctly_scoped(self):
        self.assertIn("20-Aug-2026 30s Model 3 illustration as a long", self.report)
        self.assertIn("closed P&L: +35.00 points", self.report)
        self.assertIn("one counter-directional long retracement example", self.report)
        self.assertIn("different 1m chart dated 19-Aug-2026", self.report)
        self.assertIn("not the 20-Aug M3 long", self.report)
        self.assertIn("stop above entry: 37.00 points", self.report)
        self.assertIn("closed P&L: -37.00", self.report)
        self.assertIn("Separate 1m chart dated 17-Aug-2026", self.report)
        self.assertIn("numeric labels not legible", self.report)
        self.assertIn("20:31", self.report)

    def test_risk_reward_mismatch_is_not_encoded_as_rule(self):
        self.assertIn("At 15:28 the spoken audio says approximately 1:1", self.report)
        self.assertIn("visual R:R: 0.60, then 0.84", self.report)
        self.assertIn("visual R:R: 2.55", self.report)
        self.assertIn("not the 20-Aug M3 long", self.report)
        self.assertIn("neither is a universal risk/reward rule", self.report)

    def test_2026_and_2025_version_boundary_is_preserved(self):
        self.assertIn("does **not** define a separate Daily Bias formula", self.report)
        self.assertIn("does not make PDCC a mandatory filter in the definitive 2026 strategy", self.report)
        self.assertIn("Day47 journal example is a historical trade record", self.report)

    def test_answer_remains_partial_and_not_signal_eligible(self):
        a = next(x for x in self.answers["answers"] if x["id"] == "F01-07")
        self.assertEqual(a["review_status"], "partial")
        self.assertTrue(a["original_audio_acquired"])
        self.assertTrue(a["full_resolution_visual_reviewed"])
        self.assertFalse(a["audio_human_verified"])
        self.assertFalse(a["source_matched_replay_verified"])
        self.assertIsNone(a["exact_reference_levels"])
        self.assertIsNone(a["final_conclusion"])
        self.assertFalse(a["eligible_for_trade_signal"])
        q = next(x for x in self.questions["cases"] if x["id"] == "F01-07")
        self.assertEqual(q["review_status"], "partial")
        self.assertIsNotNone(q["source_frame_reference"])

    def test_serial_execution_remains_f01_only(self):
        f01 = next(x for x in self.tracker["tasks"] if x["id"] == "F01")
        f02 = next(x for x in self.tracker["tasks"] if x["id"] == "F02")
        self.assertEqual(f01["status"], "in_progress")
        self.assertEqual(f02["status"], "pending")
        self.assertEqual(self.tracker["execution_plan"]["active_task_ids"], ["F01"])

if __name__ == "__main__":
    unittest.main()
