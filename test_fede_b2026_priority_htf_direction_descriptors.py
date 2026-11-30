import unittest
import pandas as pd

from fede_b2026_priority_htf_direction_descriptors import (
    build_audit, direction_alignment, majority_direction
)


class HtfDescriptorUnitTests(unittest.TestCase):
    def test_majority_ignores_doji_and_returns_direction(self):
        self.assertEqual(majority_direction([1, 0, 1]), 1)
        self.assertEqual(majority_direction([-1, -1, 1]), -1)

    def test_tied_or_empty_majority_is_unknown(self):
        self.assertIsNone(majority_direction([1, -1, 0]))
        self.assertIsNone(majority_direction([0, 0, 0]))

    def test_alignment_is_only_candle_direction_wording(self):
        self.assertEqual(direction_alignment(1, 1), "aligned_candle_direction")
        self.assertEqual(direction_alignment(1, -1), "opposed_candle_direction")
        self.assertEqual(direction_alignment(0, 1), "neutral_doji")
        self.assertEqual(direction_alignment(None, 1), "unknown")


class PriorityHtfDataIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame, cls.summary = build_audit()

    def row(self, date):
        rows = self.frame[self.frame.trading_date == date]
        self.assertEqual(len(rows), 1)
        return rows.iloc[0]

    def test_three_priority_cases_have_causal_htf_snapshots(self):
        self.assertEqual(self.summary["priority_cases"], 3)
        self.assertEqual(self.summary["cases_with_three_completed_bars_each_4h_1h_15m"], 3)
        self.assertTrue(self.frame.context_timestamp_matches_ifvg.all())

    def test_june_third_intraday_majorities_oppose_short_candidate(self):
        row = self.row("2026-06-03")
        self.assertEqual(row.candidate_direction, "short")
        self.assertEqual(row.intraday_timeframe_majorities_aligned_count, 0)
        self.assertEqual(row.five_descriptor_alignment_count, 0)
        self.assertEqual(row.five_descriptor_opposition_count, 5)

    def test_october_seventh_intraday_aligns_but_day_week_conflict(self):
        row = self.row("2026-10-07")
        self.assertEqual(row.candidate_direction, "short")
        self.assertEqual(row.intraday_timeframe_majorities_aligned_count, 3)
        self.assertEqual(row.daily_weekly_ohlc_directions_aligned_count, 0)
        self.assertEqual(row.five_descriptor_alignment_count, 3)

    def test_october_fourteenth_has_four_of_five_descriptors_aligned(self):
        row = self.row("2026-10-14")
        self.assertEqual(row.candidate_direction, "long")
        self.assertEqual(row.intraday_timeframe_majorities_aligned_count, 3)
        self.assertEqual(row.daily_weekly_ohlc_directions_aligned_count, 1)
        self.assertEqual(row.five_descriptor_alignment_count, 4)

    def test_daily_bias_and_trade_fields_remain_blank_and_disabled(self):
        self.assertTrue(self.frame.daily_bias_manual.fillna("").eq("").all())
        self.assertTrue(self.frame.higher_timeframe_structure_manual.fillna("").eq("").all())
        self.assertTrue(self.frame.poi_manual.fillna("").eq("").all())
        self.assertEqual(self.summary["automatic_daily_bias_labels"], 0)
        self.assertEqual(self.summary["trade_signals"], 0)
        self.assertEqual(self.summary["backtest_trades"], 0)
        self.assertFalse(self.summary["live_trading_authorized"])


if __name__ == "__main__":
    unittest.main()
