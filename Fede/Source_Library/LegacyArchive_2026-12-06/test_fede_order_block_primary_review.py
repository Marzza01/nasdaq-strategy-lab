import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_order_block_primary_review_2026-12-04.json"
DOC = ROOT / "FEDE_ORDER_BLOCK_PRIMARY_REVIEW_2026-12-04.md"

class FedeOrderBlockPrimaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_primary_sources_and_provenance(self):
        sources = {x["lesson_day"]: x for x in self.data["sources"]}
        self.assertEqual(sources[18]["video_id"], "cxOu2bcgDjo")
        self.assertEqual(sources[18]["caption_cues"], 2100)
        self.assertEqual(sources[31]["video_id"], "8-gG13AyuSA")
        self.assertEqual(sources[38]["video_id"], "VYPi2B-B7aw")

    def test_basic_identification_is_last_opposing_candle_before_structure_shift(self):
        rule = self.data["basic_identification"]["rule"]
        self.assertIn("Last candle opposing", rule)
        self.assertIn("MSS/CHoCH", rule)
        self.assertIn("not every last opposing candle", self.data["basic_identification"]["boundary"])

    def test_high_quality_filter_requires_fvg_bos_mss_liquidity_and_no_mitigation(self):
        rules = " ".join(x["rule"] for x in self.data["high_quality_criteria"])
        self.assertIn("FVG", rules)
        self.assertIn("BOS", rules)
        self.assertIn("MSS", rules)
        self.assertIn("Liquidity", rules)
        self.assertIn("unmitigated", rules)

    def test_zone_boundary_versions_are_not_collapsed(self):
        boundary = self.data["zone_boundary_variants"]
        self.assertIn("body-only", boundary["early_lesson"])
        self.assertEqual(boundary["stated_current_practice_in_lesson"], "Body-only marking.")
        self.assertEqual(boundary["definitive_2026_status"], "unconfirmed")

    def test_decisional_and_extreme_blocks_are_separate(self):
        types = self.data["block_types"]
        self.assertIn("before BOS", types["decisional"])
        self.assertIn("larger trend change", types["extreme"])
        self.assertIn("separate candidate levels", types["relationship"])

    def test_poi_role_is_confirmed_but_not_a_deterministic_detector(self):
        day38 = self.data["cross_source_poi_role"]["day38"]["finding"]
        self.assertIn("FVG, OB and Breaker", day38)
        self.assertIn("countertrend OBs", self.data["cross_source_poi_role"]["trend_filter"])

    def test_reject_block_and_breaker_remain_separate(self):
        related = self.data["related_concepts"]
        self.assertIn("not interchangeable", related["reject_block"])
        self.assertIn("separate lifecycle", related["breaker"])

    def test_2026_boundary_and_no_trade_generation(self):
        self.assertIn("Automated OB detector remains disabled", self.data["implementation_decision"])
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)
        self.assertIn("definitive 2026 candle boundary", self.doc)

if __name__ == "__main__":
    unittest.main()
