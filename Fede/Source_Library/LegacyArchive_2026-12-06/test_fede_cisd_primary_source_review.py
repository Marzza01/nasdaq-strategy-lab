import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_cisd_primary_source_review_2026-12-04.json"
DOC = ROOT / "FEDE_CISD_PRIMARY_SOURCE_REVIEW_2026-12-04.md"

class FedeCisdPrimarySourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_primary_sources_and_provenance(self):
        sources = {x["role"]: x for x in self.data["sources"]}
        self.assertEqual(sources["primary_definition"]["video_id"], "9p50OI_ZkOQ")
        self.assertEqual(sources["primary_definition"]["caption_cues"], 1270)
        self.assertEqual(sources["primary_live_backtest"]["video_id"], "QurhLU2tpns")
        self.assertEqual(sources["primary_live_backtest"]["caption_cue_timestamps"], 2956)
        self.assertEqual(sources["primary_live_backtest"]["caption_track"], "es-orig")

    def test_cisd_is_an_order_flow_shift_and_uses_ob_reference(self):
        definition = self.data["primary_definition"]
        self.assertIn("change in price delivery/order flow", definition["meaning"])
        self.assertIn("open of the candle", definition["order_block_relationship"])
        self.assertIn("body must close above", definition["close_requirement"])

    def test_anchor_variants_remain_explicitly_unresolved(self):
        anchors = self.data["anchor_reconciliation"]
        self.assertEqual(anchors["status"], "unresolved")
        self.assertEqual(len(anchors["variants"]), 3)
        self.assertIn("Multi-candle opposing-series selection remains open", anchors["note"])

    def test_cisd_is_not_the_same_as_choch(self):
        self.assertIn("without CHoCH", self.data["primary_definition"]["cisd_vs_choch"])
        self.assertIn("faster/earlier", self.data["primary_definition"]["cisd_vs_choch"])

    def test_liquidity_htf_poi_and_ifvg_are_confluence(self):
        c = self.data["confluence_and_execution"]
        self.assertIn("liquidity take", c["liquidity"])
        self.assertIn("HTF POI", c["htf_poi"])
        self.assertIn("IFVG", c["ifvg"])
        self.assertIn("waiting for CISD alone", c["not_standalone"])

    def test_simplified_checklist_does_not_require_cisd(self):
        self.assertIn("not one of the four mandatory steps", self.data["simplified_2025_checklist_boundary"])

    def test_implementation_stays_blocked_and_no_trades_created(self):
        self.assertIn("Keep automation disabled", self.data["implementation_decision"])
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)
        self.assertIn("exact anchor/candle-selection convention remains unresolved", self.doc)

if __name__ == "__main__":
    unittest.main()
