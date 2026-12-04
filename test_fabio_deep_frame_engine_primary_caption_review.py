import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"reports"/"fabio_deep_frame_engine_primary_caption_review_2026-12-04.json"
DOC=ROOT/"FABIO_DEEP_FRAME_ENGINE_PRIMARY_CAPTION_REVIEW_2026-12-04.md"

class TestFabioDeepFrameEnginePrimaryCaptionReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc=DOC.read_text(encoding="utf-8")
        cls.findings={x["timestamp"]:x["finding"] for x in cls.data["verified_findings"]}
        cls.all_findings=" ".join(cls.findings.values())

    def test_primary_english_caption_provenance_is_complete(self):
        source=self.data["source"]
        self.assertEqual(source["url"],"https://www.youtube.com/watch?v=rqNVsUcgroU")
        self.assertEqual(source["upload_date"],"2026-11-13")
        self.assertEqual(source["duration_seconds"],3558)
        self.assertEqual(source["caption_cue_count"],2943)
        self.assertEqual(source["caption_sha256"],"9f79eb989fa0f1c1b907a71f849b0eea5e6d22ab81f5a3fce7ba22cf69a452fb")
        self.assertIn("English original automatic captions",source["caption_track"])

    def test_dfe_probability_and_no_edge_filter_are_not_mislabeled_as_win_rate(self):
        self.assertIn("59%",self.all_findings)
        self.assertIn("less than random",self.all_findings)
        self.assertIn("50%",self.all_findings)
        self.assertIn("not trade win rates",self.doc)

    def test_session_scope_and_range_chart_separation_are_documented(self):
        self.assertIn("RTH",self.all_findings)
        self.assertIn("ETH",self.all_findings)
        self.assertIn("DAX/London",self.all_findings)
        self.assertIn("range charts",self.all_findings)
        self.assertIn("five-minute chart paired with the range chart",self.doc)

    def test_scoring_formula_and_five_candle_rule_remain_unknown(self):
        self.assertIn("seven internal scoring systems",self.all_findings)
        self.assertIn("Five Candle Rule",self.doc)
        self.assertTrue(any("weights" in x or "Five Candle Rule" in x for x in self.data["unresolved"]))

    def test_distinct_method_families_and_safety_flags_are_preserved(self):
        self.assertIn("Nasdaq_Effort",self.data["source_separation"])
        self.assertIn("Weekly_Gap_Model",self.data["source_separation"])
        self.assertTrue(self.data["no_signals"])
        self.assertTrue(self.data["no_backtest_trades"])
        self.assertTrue(self.data["no_live_orders"])

if __name__=="__main__":
    unittest.main()
