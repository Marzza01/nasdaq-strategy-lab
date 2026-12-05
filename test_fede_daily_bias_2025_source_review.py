import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JULY = ROOT / "reports" / "fede_2025_checklist_july_visual_evidence_2026-12-05" / "manifest.json"
JUNE = ROOT / "reports" / "fede_2025_entry_methods_june_visual_evidence_2026-12-05" / "manifest.json"
REPORT = ROOT / "FEDE_DAILY_BIAS_2025_CHECKLIST_AND_ENTRY_METHODS_REVIEW_2026-12-05.md"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
TRACKER = ROOT / "reports" / "methodology_task_tracker_2026-12-03.json"

class FedeDailyBias2025SourceReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.july = json.loads(JULY.read_text(encoding="utf-8"))
        cls.june = json.loads(JUNE.read_text(encoding="utf-8"))
        cls.report = REPORT.read_text(encoding="utf-8")
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.tracker = json.loads(TRACKER.read_text(encoding="utf-8"))

    def test_july_video_metadata_and_frame_hashes(self):
        v = self.july["source_video"]
        self.assertEqual(v["video_id"], "1lyqcNHUeo8")
        self.assertEqual(v["upload_date"], "2025-07-12")
        self.assertEqual((v["width"], v["height"]), (1920, 1080))
        frames = self.july["frame_extraction"]["frames"]
        self.assertEqual(len(frames), 10)
        for x in frames:
            p = JULY.parent / x["file"]
            b = p.read_bytes()
            self.assertEqual(len(b), x["bytes"])
            self.assertEqual(hashlib.sha256(b).hexdigest(), x["sha256"])

    def test_june_video_metadata_and_4k_frame_hashes(self):
        v = self.june["source_video"]
        self.assertEqual(v["video_id"], "b3J2WrpJVa8")
        self.assertEqual(v["upload_date"], "2025-06-12")
        self.assertEqual((v["width"], v["height"]), (3840, 2160))
        frames = self.june["frame_extraction"]["frames"]
        self.assertEqual(len(frames), 10)
        for x in frames:
            p = JUNE.parent / x["file"]
            b = p.read_bytes()
            self.assertEqual(len(b), x["bytes"])
            self.assertEqual(hashlib.sha256(b).hexdigest(), x["sha256"])

    def test_descript_limit_and_caption_provenance_are_explicit(self):
        for m in [self.july, self.june]:
            self.assertFalse(m["transcription"]["descript_transcribed"])
            self.assertTrue(m["transcription"]["audio_acquired"])
            self.assertFalse(m["source_caption_track"]["human_verified"])
            self.assertIn("allowance was exhausted", m["transcription"]["reason"])

    def test_two_daily_bias_methods_and_weekly_liquidity_are_distinguished(self):
        self.assertIn("PDCC", self.report)
        self.assertIn("4H trend and liquidity zones", self.report)
        self.assertIn("PWH/PWL", self.report)
        self.assertIn("can act in conjunction", self.report)
        self.assertIn("low that caused the previous higher high", self.report)
        self.assertIn("does not erase or authenticate", self.report)
        self.assertIn("does not establish a mandatory PDCC-based Daily Bias formula", self.report)

    def test_context_specific_pdl_sequence_is_not_promoted_to_rule(self):
        self.assertIn("context-specific, not a universal target reversal", self.report)
        self.assertIn("Do not encode a universal target reversal", self.report)

    def test_sweep_definition_does_not_add_an_unstated_close_requirement(self):
        self.assertIn("does not state a mandatory candle-close condition", self.report)
        self.assertNotIn("failing to displace/close below it", self.report)

    def test_day47_cross_check_prevents_pdcc_only_bias_claim(self):
        self.assertIn("prior Daily candle had closed above a reference high", self.report)
        self.assertIn("describes Daily structure as bearish", self.report)
        self.assertIn("not, by itself, the complete Daily Bias decision", self.report)

    def test_f01_answers_remain_partial_and_not_signal_eligible(self):
        for aid in ["F01-01", "F01-02", "F01-03", "F01-04"]:
            x = next(a for a in self.answers["answers"] if a["id"] == aid)
            self.assertEqual(x["review_status"], "partial")
            self.assertFalse(x["eligible_for_trade_signal"])
            self.assertIsNone(x["final_conclusion"])
            self.assertFalse(x["audio_human_verified"])

    def test_f01_active_and_f02_pending(self):
        f01 = next(x for x in self.tracker["tasks"] if x["id"] == "F01")
        f02 = next(x for x in self.tracker["tasks"] if x["id"] == "F02")
        self.assertEqual(f01["status"], "in_progress")
        self.assertEqual(f02["status"], "pending")
        self.assertEqual(self.tracker["execution_plan"]["active_task_ids"], ["F01"])

if __name__ == "__main__":
    unittest.main()
