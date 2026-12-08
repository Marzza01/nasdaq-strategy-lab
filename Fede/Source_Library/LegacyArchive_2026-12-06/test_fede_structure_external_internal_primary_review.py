import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_structure_external_internal_primary_review_2026-12-04.json"
DOC = ROOT / "FEDE_STRUCTURE_EXTERNAL_INTERNAL_PRIMARY_REVIEW_2026-12-04.md"

class FedeStructureExternalInternalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_primary_sources_and_provenance(self):
        sources = {x["role"]: x for x in self.data["sources"]}
        self.assertEqual(sources["primary_top_down"]["video_id"], "IBQs-wdBQ6g")
        self.assertEqual(sources["primary_top_down"]["caption_cues"], 1630)
        self.assertEqual(sources["historical_swing_definition"]["video_id"], "bCt1oslhvY4")

    def test_daily_four_hour_one_hour_fifteen_minute_hierarchy(self):
        item = next(x for x in self.data["confirmed"] if x["topic"] == "Top-down hierarchy")
        self.assertIn("Daily", item["finding"])
        self.assertIn("4H", item["finding"])
        self.assertIn("1H", item["finding"])
        self.assertIn("15m", item["finding"])

    def test_internal_break_does_not_automatically_reverse_htf(self):
        item = next(x for x in self.data["confirmed"] if x["topic"] == "Internal vs external structure")
        self.assertIn("internal", item["finding"])
        self.assertIn("do not automatically reverse", item["finding"])

    def test_causal_swing_is_a_structure_reference(self):
        item = next(x for x in self.data["confirmed"] if x["topic"] == "Causal swing")
        self.assertIn("caused the relevant lower low", item["finding"])

    def test_external_internal_liquidity_hierarchy(self):
        item = next(x for x in self.data["confirmed"] if x["topic"] == "External vs internal liquidity")
        self.assertIn("external liquidity", item["finding"])
        self.assertIn("internal swings", item["finding"])

    def test_liquidity_sweep_alone_is_not_enough_without_poi(self):
        item = next(x for x in self.data["confirmed"] if x["topic"] == "Liquidity + POI confluence")
        self.assertIn("internal sweep alone", item["finding"])
        self.assertIn("POI reaction", item["finding"])

    def test_2024_adjacent_candle_rule_is_historical_not_universal(self):
        details = " ".join(self.data["historical_2024_swing_example"]["details"])
        self.assertIn("below adjacent candles", details)
        self.assertIn("above adjacent candles", details)
        self.assertIn("not proof", self.data["historical_2024_swing_example"]["scope"])

    def test_2026_swing_detector_stays_gated(self):
        self.assertIn("Keep structure/liquidity selection manual", self.data["implementation_decision"])
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)
        self.assertIn("Exact swing selection", self.doc)

if __name__ == "__main__":
    unittest.main()
