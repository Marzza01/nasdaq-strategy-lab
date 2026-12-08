import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_daily_bias_htf_context_review_2026-12-04.json"
DOC = ROOT / "FEDE_DAILY_BIAS_HTF_CONTEXT_REVIEW_2026-12-04.md"

class FedeDailyBiasHtfTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_all_four_source_versions_are_registered(self):
        sources = {x["role"]: x for x in self.data["sources"]}
        self.assertEqual(sources["historical_2024"]["video_id"], "rg6Pk9doyAU")
        self.assertEqual(sources["historical_2025_explicit_rule"]["video_id"], "1lyqcNHUeo8")
        self.assertEqual(sources["historical_2025_simplified_workflow"]["video_id"], "RkV4Op4S3CA")
        self.assertEqual(sources["definitive_2026"]["video_id"], "IzV6U0RjU7k")

    def test_2025_daily_close_rule_is_historical(self):
        rule = self.data["historical_2025_checklist"]
        self.assertIn("previous day's high", rule["bullish"])
        self.assertIn("previous day's low", rule["bearish"])
        self.assertIn("not a universal restriction", rule["session_boundary"])

    def test_day35_names_daily_bias_but_does_not_calculate_it(self):
        day35 = self.data["day35_simplified_workflow"]
        self.assertIn("no calculation", day35["finding"])
        self.assertIn("4H, 1H and 15m", day35["hierarchy"])
        self.assertIn("POI reaction", day35["confluence"])

    def test_2026_explicitly_uses_one_hour_four_hour_fifteen_minute_trend(self):
        current = self.data["definitive_2026"]
        self.assertIn("1H, 4H and 15m", current["explicit_trend_hierarchy"])
        self.assertEqual(current["caption_term_counts"]["Daily Bias"], 0)
        self.assertEqual(current["caption_term_counts"]["PDH"], 0)
        self.assertIn("does not authorize importing", current["interpretation"])

    def test_session_windows_are_not_daily_bias_calculation(self):
        self.assertEqual(self.data["definitive_2026"]["session_windows"], ["08:00-09:30 ET","09:30-11:00 ET"])
        self.assertIn("not a Daily Bias calculation", self.doc)

    def test_version_boundary_remains_open(self):
        unresolved = " ".join(self.data["unresolved"])
        self.assertIn("Whether Daily Bias is a separate required variable", unresolved)
        self.assertIn("whether 2026 still uses", unresolved.lower())
        self.assertIn("do not hard-code PDH/PDL", self.data["implementation_decision"])

    def test_no_trades_or_bias_detector_enabled(self):
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)
        self.assertIn("do not hard-code PDH/PDL", self.data["implementation_decision"])

if __name__ == "__main__":
    unittest.main()
