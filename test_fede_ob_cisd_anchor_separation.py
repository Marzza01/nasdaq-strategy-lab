import json
import unittest

from fede_ob_cisd_anchor_separation import OUT, build_report


class FedeObCisdAnchorSeparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_report()
        cls.saved = json.loads(OUT.read_text(encoding="utf-8"))

    def test_primary_source_versions_are_distinct(self):
        sources = self.report["source_identity"]
        self.assertEqual(sources["order_block_day18"]["video_id"], "cxOu2bcgDjo")
        self.assertEqual(sources["cisd_day34"]["video_id"], "9p50OI_ZkOQ")
        self.assertEqual(sources["live_backtest_2025"]["video_id"], "QurhLU2tpns")

    def test_ob_zone_boundary_is_not_resolved_by_cisd_reference(self):
        ob = self.report["ob_zone"]
        self.assertIn("body-only", ob["stated_practice_in_day18"].lower())
        self.assertEqual(ob["definitive_2026_status"], "unconfirmed")
        self.assertTrue(ob["zone_geometry_is_not_cisd_anchor"])
        self.assertTrue(self.report["separation_gate"]["cisd_reference_is_not_ob_zone_boundary"])

    def test_cisd_anchor_variants_remain_unresolved(self):
        cisd = self.report["cisd_reference"]
        self.assertEqual(cisd["anchor_reconciliation_status"], "unresolved")
        self.assertIn("open of the candle identified as the Order Block", cisd["order_block_relationship"])
        self.assertIn("close of the last bullish candle", cisd["alternate_description"])
        self.assertIn("body must close", cisd["body_close_requirement"])
        self.assertEqual(self.report["candidate_mapping"]["open_of_ob_candle"]["engineering_candidate"], "last_opposite_open")
        self.assertEqual(self.report["candidate_mapping"]["close_of_last_opposing_candle"]["engineering_candidate"], "last_opposite_close")

    def test_close_beyond_cisd_reference_is_not_ob_mitigation(self):
        self.assertTrue(self.report["separation_gate"]["cisd_body_close_rule_is_not_zone_mitigation_rule"])
        self.assertIn("not equivalent to an OB zone being mitigated", " ".join(self.report["interpretation_limits"]))

    def test_existing_engineering_inventory_is_not_adjudication(self):
        inventory = self.report["engineering_inventory"]
        self.assertEqual(inventory["zone_geometry_rows"], 42)
        self.assertEqual(inventory["anchor_variant_rows"], 56)
        self.assertEqual(inventory["source_ob_adjudications"], 0)
        self.assertEqual(inventory["source_cisd_anchor_adjudications"], 0)
        self.assertEqual(inventory["source_breaker_adjudications"], 0)

    def test_breaker_is_not_inferred_from_ob_cisd_overlap(self):
        self.assertFalse(self.report["separation_gate"]["breaker_lifecycle_inferred_from_ob_or_cisd"])
        self.assertFalse(self.report["implementation_gates"]["breaker_detector_enabled"])

    def test_all_detectors_and_trade_generation_remain_disabled(self):
        gates = self.report["implementation_gates"]
        self.assertFalse(gates["ob_detector_enabled"])
        self.assertFalse(gates["cisd_detector_enabled"])
        self.assertFalse(gates["breaker_detector_enabled"])
        self.assertEqual(gates["trade_signals"], 0)
        self.assertEqual(gates["backtest_trades"], 0)
        self.assertEqual(gates["live_orders"], 0)

    def test_saved_report_matches_protocol(self):
        self.assertEqual(self.saved, self.report)


if __name__ == "__main__":
    unittest.main()
