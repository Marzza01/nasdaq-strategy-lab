import json
import unittest
from fede_protected_swing_source_protocol import OUT, build_protocol


class FedeProtectedSwingSourceProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_protocol()
        cls.saved = json.loads(OUT.read_text(encoding="utf-8"))

    def test_protocol_preserves_source_version_separation(self):
        self.assertEqual(self.report["status"], "source_separated_manual_protected_swing_review_pending")
        self.assertEqual(self.report["protected_high"]["version"], "Bootcamp Day 26 historical example")
        self.assertEqual(self.report["protected_low"]["version"], "2025 four-step checklist historical example")
        self.assertFalse(self.report["protected_high"]["symmetric_rule_confirmed"])
        self.assertFalse(self.report["protected_low"]["symmetric_rule_confirmed"])

    def test_day26_smt_expiry_is_objective_based(self):
        smt = self.report["smt_confluence"]
        self.assertEqual(smt["expiry_timestamps"], ["00:17:15.470-00:18:04.110"])
        self.assertIn("intended move/objective", smt["expiry_rule"])
        self.assertIn("becomes liquidity", smt["after_objective"])
        self.assertTrue(smt["does_not_define_protected_swing_expiry"])

    def test_protected_swing_expiry_remains_unresolved(self):
        lifecycle = self.report["protected_swing_lifecycle"]
        self.assertEqual(lifecycle["status"], "unresolved")
        self.assertIn("universal invalidation or expiry lifecycle", lifecycle["high"])
        self.assertIn("universal invalidation or expiry lifecycle", lifecycle["low"])

    def test_six_event_worksheet_stays_manual_and_blank(self):
        manual = self.report["manual_review"]
        self.assertEqual(manual["event_rows"], 6)
        self.assertEqual(manual["decision_fields_per_event"], 8)
        self.assertEqual(manual["reviewer_evidence_fields_per_event"], 3)
        self.assertEqual(manual["populated_manual_fields"], 0)
        self.assertEqual(manual["pending_rows"], 6)
        self.assertTrue(manual["manual_adjudication_required"])

    def test_other_mentor_failed_bos_rule_is_excluded(self):
        self.assertIn("other mentor's failed-BOS", " ".join(self.report["interpretation_limits"]))
        self.assertFalse(self.report["implementation_gates"]["failed_bos_other_mentor_rule_enabled"])

    def test_no_detector_or_trade_generation(self):
        gates = self.report["implementation_gates"]
        self.assertFalse(gates["protected_swing_detector_enabled"])
        self.assertFalse(gates["smt_as_standalone_entry_enabled"])
        self.assertEqual(gates["trade_signals"], 0)
        self.assertEqual(gates["backtest_trades"], 0)
        self.assertEqual(gates["live_orders"], 0)

    def test_saved_report_matches_protocol(self):
        self.assertEqual(self.saved, self.report)


if __name__ == "__main__":
    unittest.main()
