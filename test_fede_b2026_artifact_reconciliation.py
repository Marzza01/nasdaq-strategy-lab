import unittest

from fede_b2026_artifact_reconciliation import build_report


class ArtifactReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame, cls.summary = build_report()

    def test_six_unique_events_reconcile(self):
        self.assertEqual(self.summary["unique_events_reconciled"], 6)
        self.assertEqual(self.summary["primary_path_variants"], 6)
        self.assertEqual(self.summary["alternative_timeframe_variants_not_counted_as_new_events"], 1)

    def test_all_cross_artifact_checks_pass(self):
        self.assertTrue(self.summary["all_cross_artifact_checks_passed"])
        self.assertEqual(self.summary["total_checks_passed"], 48)

    def test_out_of_window_events_remain_flagged(self):
        aug = self.frame[self.frame.trading_date == "2026-08-07"].iloc[0]
        sep = self.frame[self.frame.trading_date == "2026-09-25"].iloc[0]
        self.assertFalse(bool(aug.sweep_and_ifvg_same_window))
        self.assertFalse(bool(sep.sweep_and_ifvg_same_window))
        self.assertEqual(self.summary["events_outside_candidate_window"], 2)

    def test_daily_bias_is_not_inferred(self):
        self.assertEqual(self.summary["daily_bias_adjudications"], 0)
        self.assertTrue((self.frame.daily_bias_status == "not_classified").all())

    def test_entry_htf_context_is_causal_but_not_adjudication(self):
        self.assertEqual(self.summary["events_with_causal_entry_htf_snapshots"], 6)
        self.assertTrue((self.frame.prewindow_context_status == "complete").all())

    def test_june_third_same_bar_and_post_reclaim_fvg_stays_manual(self):
        row = self.frame[self.frame.trading_date == "2026-06-03"].iloc[0]
        self.assertEqual(row.chronology_review_flag, "same_bar_reclaim_and_fvg_after_reclaim")
        self.assertTrue(bool(row.manual_review_required))

    def test_no_trade_or_pnl_claims(self):
        self.assertEqual(self.summary["trade_signals"], 0)
        self.assertEqual(self.summary["backtest_trades"], 0)
        self.assertFalse(self.summary["pnl_calculated"])
        self.assertFalse(self.summary["live_trading_authorized"])


if __name__ == "__main__":
    unittest.main()
