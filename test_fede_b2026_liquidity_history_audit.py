import unittest
import pandas as pd
from fede_b2026_liquidity_history_audit import describe


class LiquidityHistoryTests(unittest.TestCase):
    def setUp(self):
        self.bars = pd.DataFrame(
            [(105, 107, 104, 106), (99, 101, 98, 99), (99, 100, 95, 96),
             (96, 99, 94, 98), (98, 103, 97, 102), (102, 120, 80, 100)],
            columns=["open", "high", "low", "close"],
            index=pd.date_range("2026-06-02 18:00", periods=6, freq="min", tz="America/New_York"))
        self.row = dict(event_id="e", sweep_group_id="s", trading_date="2026-06-03",
                        ifvg_timeframe_minutes=1, level_name="prev_week_high", level_price=100,
                        candidate_target_name_proxy="prev_day_low", candidate_target_price_proxy=94,
                        penetration_available_at_et="2026-06-02T18:02:00-04:00",
                        reclaim_available_at_et="2026-06-02T18:02:00-04:00",
                        ifvg_available_at_et="2026-06-02T18:05:00-04:00")

    def test_causal_history(self):
        r = describe(self.bars, self.bars, self.row)
        self.assertEqual(r["prior_strict_beyond_minutes"], 1)
        self.assertEqual(r["prior_close_beyond_minutes"], 1)
        self.assertEqual(r["post_reclaim_close_beyond_minutes"], 1)
        self.assertTrue(r["decision_close_beyond_swept_level"])
        self.assertEqual(r["target_reached_minutes_through_decision"], 1)
        self.assertEqual(r["first_target_reached_available_et"], "2026-06-02T18:04:00-04:00")
        self.assertFalse(r["eligible_for_trade_signal"])
        self.assertFalse(r["eligible_for_backtest"])

    def test_future_bar_cannot_change_result(self):
        self.assertEqual(describe(self.bars, self.bars, self.row),
                         describe(self.bars.iloc[:-1], self.bars, self.row))

    def test_missing_minute_fails(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            describe(self.bars.drop(self.bars.index[2]), self.bars, self.row)

    def test_earlier_week_observed_not_future(self):
        older = self.bars.iloc[:1].copy()
        older.index = pd.DatetimeIndex(["2026-06-01 18:00"], tz="America/New_York")
        r = describe(self.bars, pd.concat([older, self.bars]), self.row)
        self.assertEqual(r["earlier_week_strict_beyond_minutes"], 1)

    def test_invalid_level_fails(self):
        with self.assertRaisesRegex(ValueError, "unknown"):
            describe(self.bars, self.bars, dict(self.row, level_name="unknown"))
