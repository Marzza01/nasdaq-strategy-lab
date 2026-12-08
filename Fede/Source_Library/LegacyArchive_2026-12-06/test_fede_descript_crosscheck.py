import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "FEDE_DEFINITIVE_2026_DESCRIPT_CROSSCHECK_2026-12-05.md"
TRANSCRIPT = ROOT / "FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md"
TRACKER = ROOT / "reports" / "methodology_task_tracker_2026-12-03.json"

class FedeDescriptCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = REPORT.read_text(encoding="utf-8")
        cls.transcript = TRANSCRIPT.read_text(encoding="utf-8")
        cls.tracker = json.loads(TRACKER.read_text(encoding="utf-8"))

    def test_transcript_saved_with_source_and_timecodes(self):
        self.assertIn("22:25.94", self.transcript)
        self.assertIn("[00:10:02]", self.transcript)
        self.assertIn("[00:20:05]", self.transcript)
        self.assertGreater(len(self.transcript), 20000)

    def test_asr_term_confusions_are_documented(self):
        self.assertIn("IFBG", self.report)
        self.assertIn("IFVG", self.report)
        self.assertIn("fair value up", self.report)
        self.assertIn("fair value gap", self.report)

    def test_2026_risk_and_session_rules_preserved(self):
        for phrase in ("0.5 %–0.7 %", "08:00–09:30", "09:30–11:00", "un trade por sesión"):
            self.assertIn(phrase, self.report)

    def test_daily_bias_not_invented_and_f01_stays_open(self):
        self.assertIn("no define una fórmula autónoma de Daily Bias", self.report)
        f01 = next(t for t in self.tracker["tasks"] if t["id"] == "F01")
        f02 = next(t for t in self.tracker["tasks"] if t["id"] == "F02")
        self.assertEqual(f01["status"], "in_progress")
        self.assertEqual(f02["status"], "pending")
        self.assertEqual(self.tracker["execution_plan"]["active_task_ids"], ["F01"])

if __name__ == "__main__":
    unittest.main()
