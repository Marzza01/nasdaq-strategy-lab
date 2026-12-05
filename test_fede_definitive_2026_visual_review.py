import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"reports"/"fede_definitive_2026_visual_review_2026-12-03.json"
DOC=ROOT/"FEDE_DEFINITIVE_2026_VISUAL_REVIEW_2026-12-03.md"

class TestFedeDefinitive2026VisualReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc=DOC.read_text(encoding="utf-8")

    def test_source_video_and_frame_hashes_are_recorded(self):
        self.assertEqual(len(self.data["source"]["video_file_sha256"]),64)
        self.assertGreaterEqual(len(self.data["frame_evidence"]),4)
        self.assertTrue(all(len(x["sha256"].split(';')[0].strip())==64 for x in self.data["frame_evidence"]))

    def test_model3_definition_is_specific_and_qualified(self):
        seq=" ".join(self.data["confirmed_model3_sequence"])
        self.assertIn("fails to close below",seq)
        self.assertIn("three-candle gap",seq)
        self.assertIn("IFVG",seq)
        self.assertIn("does not establish a universal countertrend rule", " ".join(self.data["limitations"]))

    def test_visual_plan_and_risk_reward_discrepancy_are_preserved(self):
        findings=" ".join(x["finding"] for x in self.data["verified_visual_findings"])
        self.assertIn("0.5%-0.7%",findings)
        self.assertIn("short-position tool",findings)
        self.assertIn("2.55",findings)
        self.assertIn("closed P&L -37.00",findings)
        self.assertIn("1:1.3", " ".join(self.data["caption_and_visual_reconciliation"]))
        self.assertIn("no legible numeric labels", " ".join(self.data["caption_and_visual_reconciliation"]))
        self.assertIn("15:28", " ".join(self.data["caption_and_visual_reconciliation"]))

    def test_six_event_gallery_remains_pending(self):
        self.assertIn("six-event manual review gallery remains pending", " ".join(self.data["limitations"]))
        self.assertTrue(self.data["no_signals"] and self.data["no_backtest_trades"] and self.data["no_live_orders"])
        self.assertIn("six-event manual chart adjudication",self.doc)

if __name__=="__main__":
    unittest.main()
