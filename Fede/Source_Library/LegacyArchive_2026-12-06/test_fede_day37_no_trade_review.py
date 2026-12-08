import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "reports" / "fede_day37_primary_visual_evidence_2026-12-05"
MANIFEST = EVIDENCE / "manifest.json"
REPORT = ROOT / "FEDE_BOOTCAMP_DAY37_PRIMARY_AUDIO_VISUAL_REVIEW_2026-12-05.md"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
QUESTIONS = ROOT / "reports" / "methodology_source_review_questions_2026-12-03.json"
TRACKER = ROOT / "reports" / "methodology_task_tracker_2026-12-03.json"

class FedeDay37NoTradeReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.report = REPORT.read_text(encoding="utf-8")
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
        cls.tracker = json.loads(TRACKER.read_text(encoding="utf-8"))

    def test_primary_source_metadata_and_hashes(self):
        v = self.manifest["source_video"]
        a = self.manifest["source_audio"]
        self.assertEqual(v["video_id"], "nc1xNRpbQqk")
        self.assertEqual(v["upload_date"], "20250325")
        self.assertEqual((v["width"], v["height"], v["fps"]), (1920, 1080, 30))
        self.assertEqual(v["sha256"], "dc18059432e2e91b069521420e810b134b2da587b86990dfe8f0ba95a42672fd")
        self.assertEqual(a["sha256"], "8b724d22d42fc539ef19980f0e414a0cc39c32df4fa255e0265fe520e33692f7")

    def test_all_visual_frame_hashes_match(self):
        frames = self.manifest["frame_extraction"]["frames"]
        self.assertEqual(len(frames), 21)
        for item in frames:
            p = EVIDENCE / item["file"]
            self.assertTrue(p.exists(), item["file"])
            b = p.read_bytes()
            self.assertEqual(len(b), item["bytes"], item["file"])
            self.assertEqual(hashlib.sha256(b).hexdigest(), item["sha256"], item["file"])

    def test_descript_language_limitation_is_explicit(self):
        self.assertIn("English text even though Spanish (es) was requested", self.report)
        self.assertIn("automatic and not human-verified", self.report)
        self.assertIn("human-verbatim audio check has not been completed", self.report)

    def test_no_trade_and_split_bias_are_not_overgeneralized(self):
        self.assertIn("11:00 reference belongs to this narrated day", self.report)
        self.assertIn("not be generalized into “never trade retracements”", self.report)
        self.assertIn("not automatically a reversal signal", self.report)
        self.assertIn("not automatically an absolute no-trade condition", self.report)
        self.assertIn("not a fully defined universal news filter", self.report)

    def test_answer_remains_partial_and_not_signal_eligible(self):
        a = next(x for x in self.answers["answers"] if x["id"] == "F01-05")
        self.assertEqual(a["review_status"], "partial")
        self.assertTrue(a["original_audio_acquired"])
        self.assertTrue(a["full_resolution_visual_reviewed"])
        self.assertFalse(a["audio_human_verified"])
        self.assertFalse(a["source_matched_replay_verified"])
        self.assertIsNone(a["exact_reference_levels"])
        self.assertIsNone(a["final_conclusion"])
        self.assertFalse(a["eligible_for_trade_signal"])
        q = next(x for x in self.questions["cases"] if x["id"] == "F01-05")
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
