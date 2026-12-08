import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRANSCRIPT = ROOT / "FEDE_BOOTCAMP_DAY22_DESCRIPT_PRIMARY_TRANSCRIPT_2026-12-05.md"
REPORT = ROOT / "FEDE_BOOTCAMP_DAY22_DAILY_BIAS_PRIMARY_AUDIO_REVIEW_2026-12-05.md"
TRACKER = ROOT / "reports" / "methodology_task_tracker_2026-12-03.json"

class FedeDay22AudioReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.transcript = TRANSCRIPT.read_text(encoding="utf-8")
        cls.report = REPORT.read_text(encoding="utf-8")
        cls.tracker = json.loads(TRACKER.read_text(encoding="utf-8"))

    def test_full_audio_transcript_is_preserved(self):
        self.assertIn("[00:00:00]", self.transcript)
        self.assertIn("[00:35:00]", self.transcript)
        self.assertGreater(len(self.transcript), 35000)
        self.assertIn("21C4D63AA0C5584519CEAE615F5F0EAF4099DD5B3FA70FB930B1E25F379B9D52", self.transcript)

    def test_day22_historical_daily_bias_components_are_separated(self):
        for term in ("PDH", "PDL", "PDCC", "Daily internal liquidity", "Daily external liquidity", "Weekly"):
            self.assertIn(term, self.report)

    def test_definitive_2026_version_boundary_is_preserved(self):
        self.assertIn("same PDH/PDL/PDCC calculation remains a mandatory component", self.report)
        self.assertIn("1H/4H/15m alignment gate", self.report)

    def test_f01_remains_open_and_f02_queued(self):
        f01 = next(t for t in self.tracker["tasks"] if t["id"] == "F01")
        f02 = next(t for t in self.tracker["tasks"] if t["id"] == "F02")
        self.assertEqual(f01["status"], "in_progress")
        self.assertEqual(f02["status"], "pending")
        self.assertEqual(self.tracker["execution_plan"]["active_task_ids"], ["F01"])

if __name__ == "__main__":
    unittest.main()

