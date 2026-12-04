import json
import unittest
from fede_breaker_source_gate import OUT, build_gate


class FedeBreakerSourceGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_gate()
        cls.saved = json.loads(OUT.read_text(encoding="utf-8"))

    def test_primary_source_and_partial_definition(self):
        self.assertEqual(self.report["source"]["video_id"], "o--7Hb4dloA")
        self.assertEqual(self.report["source"]["caption_cues"], 500)
        self.assertIn("previously broke structure", self.report["primary_supported"]["structure_area"])
        self.assertIn("not be a very relevant Breaker", self.report["primary_supported"]["relevance_filter"])

    def test_unicorn_confluence_is_not_a_breaker_detector_rule(self):
        sequence = self.report["primary_supported"]["unicorn_sequence"]
        self.assertIn("IFVG", sequence)
        self.assertIn("single gap", sequence)
        self.assertIn("liquidity", sequence)

    def test_day31_day38_day44_are_context_not_lifecycle(self):
        cross = self.report["cross_source"]
        self.assertIn("possible higher-timeframe POIs", cross["day31"])
        self.assertIn("distinct POI options", cross["day38"])
        self.assertIn("does not define", cross["day44"])

    def test_secondary_opposite_side_retest_stays_secondary(self):
        secondary = self.report["secondary_only"]
        self.assertFalse(secondary["primary_confirmation"])
        self.assertIn("opposite-side-retest", secondary["broken_order_block_opposite_side_retest"])

    def test_geometry_is_not_breaker_adjudication(self):
        inventory = self.report["engineering_inventory"]
        self.assertEqual(inventory["geometry_rows"], 42)
        self.assertEqual(inventory["anchor_variant_rows"], 56)
        self.assertEqual(inventory["close_then_overlap_geometry_cases"], 24)
        self.assertEqual(inventory["source_breaker_adjudications"], 0)
        self.assertFalse(inventory["geometry_cases_are_breakers"])

    def test_lifecycle_remains_open(self):
        unresolved = self.report["unresolved_lifecycle"]
        self.assertGreaterEqual(len(unresolved), 8)
        self.assertTrue(any("qualifies" in x for x in unresolved))
        self.assertTrue(any("expiry" in x.lower() for x in unresolved))

    def test_no_breaker_ob_or_cisd_detector_or_trade_generation(self):
        gates = self.report["implementation_gates"]
        self.assertFalse(gates["breaker_detector_enabled"])
        self.assertFalse(gates["ob_detector_enabled"])
        self.assertFalse(gates["cisd_detector_enabled"])
        self.assertFalse(gates["fvg_overlap_alone_qualifies"])
        self.assertEqual(gates["trade_signals"], 0)
        self.assertEqual(gates["backtest_trades"], 0)
        self.assertEqual(gates["live_orders"], 0)

    def test_saved_report_matches_gate(self):
        self.assertEqual(self.saved, self.report)


if __name__ == "__main__":
    unittest.main()
