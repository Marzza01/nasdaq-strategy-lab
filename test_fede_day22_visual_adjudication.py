import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "reports" / "fede_day22_primary_visual_evidence_2026-12-04"
MANIFEST = EVIDENCE / "manifest.json"
REPORT = ROOT / "FEDE_BOOTCAMP_DAY22_PRIMARY_VISUAL_ADJUDICATION_2026-12-04.md"
TRACKER = ROOT / "reports" / "methodology_task_tracker_2026-12-03.json"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"

class FedeDay22VisualAdjudicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.report = REPORT.read_text(encoding="utf-8")
        cls.tracker = json.loads(TRACKER.read_text(encoding="utf-8"))
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))

    def test_original_source_metadata_and_hashes_are_preserved(self):
        v = self.manifest["source_video"]
        a = self.manifest["source_audio"]
        self.assertEqual(v["video_id"], "pF3-VLd0Tgg")
        self.assertEqual(v["upload_date"], "2025-03-10")
        self.assertEqual((v["width"], v["height"], v["fps"]), (1920, 1080, 30))
        self.assertEqual(v["sha256"], "b62b0d9fdfc4085fda59934d61820db06fc45ff3619fdaf1644949f7a465fe10")
        self.assertEqual(a["sha256"], "21c4d63aa0c5584519ceae615f5f0eaf4099dd5b3fa70fb930b1e25f379b9d52")

    def test_all_full_resolution_frame_hashes_match(self):
        frames = self.manifest["frame_extraction"]["frames"]
        self.assertEqual(len(frames), 26)
        for item in frames:
            p = EVIDENCE / item["file"]
            self.assertTrue(p.exists(), item["file"])
            b = p.read_bytes()
            self.assertEqual(len(b), item["bytes"], item["file"])
            self.assertEqual(hashlib.sha256(b).hexdigest(), item["sha256"], item["file"])

    def test_weekly_daily_conflict_is_explicit_and_unresolved(self):
        self.assertIn("internal inconsistency", self.report)
        self.assertIn("Do not silently reconcile", self.report)
        self.assertIn("F01-01 remains partial", self.report)

    def test_pdcc_naming_and_fvg_scope_are_source_bounded(self):
        self.assertIn("he chose the name PDCC himself", self.report)
        self.assertIn("three-candle pattern", self.report)
        self.assertIn("does not fully specify all executable geometric details", self.report)

    def test_student_q_and_a_is_not_promoted_to_universal_rule(self):
        self.assertIn("case-specific Q&A example", self.report)
        self.assertIn("not be converted into a universal PDCC/PDH/PDL algorithm", self.report)

    def test_2026_boundary_and_serial_task_state_remain_preserved(self):
        self.assertIn("does not establish that the historical PDH/PDL/PDCC calculation is a mandatory 2026", self.report)
        f01 = next(t for t in self.tracker["tasks"] if t["id"] == "F01")
        f02 = next(t for t in self.tracker["tasks"] if t["id"] == "F02")
        self.assertEqual(f01["status"], "in_progress")
        self.assertEqual(f02["status"], "pending")
        self.assertEqual(self.tracker["execution_plan"]["active_task_ids"], ["F01"])

    def test_f01_answers_remain_partial_and_not_signal_eligible(self):
        for aid in ["F01-01", "F01-02", "F01-03", "F01-04"]:
            a = next(x for x in self.answers["answers"] if x["id"] == aid)
            self.assertEqual(a["review_status"], "partial")
            self.assertFalse(a["eligible_for_trade_signal"])
            self.assertIsNone(a["final_conclusion"])
        f01_01 = next(x for x in self.answers["answers"] if x["id"] == "F01-01")
        f01_03 = next(x for x in self.answers["answers"] if x["id"] == "F01-03")
        self.assertEqual(f01_01["source_url"], "https://www.youtube.com/watch?v=1lyqcNHUeo8&t=160s")
        self.assertEqual(f01_03["source_url"], "https://www.youtube.com/watch?v=pF3-VLd0Tgg&t=1140s")
        self.assertTrue(f01_01["original_audio_acquired"])
        self.assertFalse(f01_01["audio_human_verified"])

if __name__ == "__main__":
    unittest.main()
