import unittest

from fede_b2026_priority_reclaim_latency_audit import (
    _inside_close, _penetrates, audit_priority_candidates,
)


class PriorityReclaimLatencyAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit_priority_candidates(write_outputs=False)

    def test_high_level_sweep_requires_high_above_and_close_below(self):
        self.assertTrue(_penetrates("high", 101.0, 99.0, 100.0))
        self.assertTrue(_inside_close("high", 99.75, 100.0))
        self.assertFalse(_inside_close("high", 100.25, 100.0))

    def test_low_level_sweep_requires_low_below_and_close_above(self):
        self.assertTrue(_penetrates("low", 101.0, 99.0, 100.0))
        self.assertTrue(_inside_close("low", 100.25, 100.0))
        self.assertFalse(_inside_close("low", 99.75, 100.0))

    def test_unknown_level_side_fails_closed(self):
        with self.assertRaises(ValueError):
            _penetrates("middle", 101, 99, 100)
        with self.assertRaises(ValueError):
            _inside_close("middle", 100, 100)

    def test_seven_priority_rows_reconcile_to_six_unique_sweep_events(self):
        report = self.report
        self.assertEqual(report["priority_candidates"], 7)
        self.assertEqual(report["unique_penetration_reclaim_events"], 6)
        self.assertEqual(report["same_bar_penetration_reclaims"], 3)
        self.assertEqual(report["delayed_reclaims"], 4)
        self.assertEqual(report["ifvg_body_close_verified"], 7)

    def test_september_25_candidates_are_one_sweep_two_timeframes(self):
        report = self.report
        self.assertEqual(len(report["duplicate_sweep_groups_across_timeframes"]), 1)
        group = report["duplicate_sweep_groups_across_timeframes"][0]
        self.assertEqual(group["trading_date"], "2026-09-25")
        self.assertEqual(group["ifvg_timeframes_minutes"], [5, 15])
        self.assertTrue(group["one_trade_per_window_means_one_opportunity"])

    def test_delayed_reclaims_are_flagged_not_rejected(self):
        report = self.report
        delays = sorted(row["penetration_to_reclaim_minutes"] for row in report["candidate_rows"])
        self.assertEqual(delays, [0.0, 0.0, 0.0, 14.0, 87.0, 478.0, 478.0])
        self.assertTrue(all(row["candidate_adjudication"] == "pending_manual_visual_and_source_review"
                            for row in report["candidate_rows"]))

    def test_fvg_age_does_not_apply_an_unsupported_maximum(self):
        report = self.report
        ages = sorted(row["fvg_age_minutes_at_reclaim"] for row in report["candidate_rows"])
        self.assertEqual(ages, [-7.0, -4.0, 3.0, 6.0, 78.0, 450.0, 470.0])
        visual_start_ages = sorted(row["fvg_age_minutes_from_bar_start"] for row in report["candidate_rows"])
        self.assertEqual(visual_start_ages, [-6.0, -3.0, 4.0, 11.0, 83.0, 465.0, 475.0])
        self.assertEqual(report["fvg_created_more_than_60_minutes_before_reclaim"], 3)
        self.assertEqual(report["fvg_created_after_reclaim"], 2)

    def test_all_reclaim_bars_reenter_level_and_all_ifvgs_are_causal(self):
        report = self.report
        self.assertTrue(all(row["reclaim_close_back_inside"] for row in report["candidate_rows"]))
        self.assertTrue(all(row["ifvg_body_close_confirmed"] for row in report["candidate_rows"]))
        self.assertTrue(all(row["ifvg_available_at_et"] > row["reclaim_available_at_et"]
                            for row in report["candidate_rows"]))


if __name__ == "__main__":
    unittest.main()
