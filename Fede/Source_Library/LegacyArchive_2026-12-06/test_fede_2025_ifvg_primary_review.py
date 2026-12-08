import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_2025_ifvg_primary_review_2026-12-04.json"
DOC = ROOT / "FEDE_2025_IFVG_PRIMARY_REVIEW_2026-12-04.md"


class Fede2025IfvgPrimaryReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_primary_source_identity(self):
        sources = {item["video_id"]: item for item in self.data["sources"]}
        self.assertEqual(sources["VKhWcTvovCc"]["caption_cues"], 1457)
        self.assertEqual(sources["4pTAGalGa9U"]["upload_date"], "2025-08-28")
        self.assertEqual(sources["1lyqcNHUeo8"]["caption_cues"], 1414)
        self.assertEqual(sources["4pTAGalGa9U"]["caption_cues"], 1035)

    def test_ifvg_body_close_and_single_gap_filter(self):
        rules = " ".join(self.data["confirmed_ifvg_rules"])
        self.assertIn("candle body closes through", rules)
        self.assertIn("One unique FVG", rules)
        self.assertIn("wick-only penetration is insufficient", rules)

    def test_market_entry_and_stop_reference(self):
        rules = " ".join(self.data["confirmed_ifvg_rules"])
        self.assertIn("close of the IFVG invalidation candle", rules)
        self.assertIn("last swing low", rules)

    def test_continuation_model_has_minimum_htf_fvg_and_target(self):
        sequence = " ".join(self.data["continuation_model"]["sequence"])
        self.assertIn("at least 5 minutes", sequence)
        self.assertIn("Dragon Liquidity", sequence)
        self.assertIn("without intervening obstacles", sequence)

    def test_rebalance_is_separate_and_not_a_fallback(self):
        sequence = " ".join(self.data["rebalance_model"]["sequence"])
        cautions = " ".join(self.data["rebalance_model"]["cautions"])
        self.assertIn("after Dragon Liquidity has been reached", sequence)
        self.assertIn("Do not use rebalance as a fallback just because no continuation trade appeared", cautions)
        self.assertIn("30-second charts", cautions)

    def test_daily_bias_and_cisd_remain_unresolved(self):
        unresolved = " ".join(self.data["unresolved"])
        self.assertIn("Daily Bias", unresolved)
        self.assertIn("definitive 2026 calculation remains to be confirmed", unresolved)
        self.assertIn("CISD is mentioned but not defined", unresolved)

    def test_no_trade_generation_and_version_boundary(self):
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)
        self.assertIn("Do not copy into the definitive 2026 detector", self.data["implementation_decision"])
        self.assertIn("versioned 2025 IFVG model", self.doc)


if __name__ == "__main__":
    unittest.main()
