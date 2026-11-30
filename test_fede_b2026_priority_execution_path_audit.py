import unittest
import pandas as pd

from fede_b2026_priority_execution_path_audit import (
    aware, excursions, first_touch, normalize_window, pair_outcome
)


def path_frame(rows):
    return pd.DataFrame([
        {"timestamp_local": pd.Timestamp(ts), "open": op, "high": hi, "low": lo, "close": cl}
        for ts, op, hi, lo, cl in rows
    ])


class ExecutionPathAuditTests(unittest.TestCase):
    def test_rejects_naive_event_timestamp(self):
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            aware("2026-10-14T08:47:00", "event")

    def test_window_normalization_preserves_cross_window_flag(self):
        self.assertEqual(normalize_window("asia_0800_0930"), "asia")
        self.assertEqual(normalize_window("ny_am_0930_1100"), "ny_am")
        self.assertIsNone(normalize_window("outside_strategy_windows"))

    def test_first_target_touch_for_long_uses_high(self):
        path = path_frame([
            ("2026-10-14T08:47:00-04:00", 30594, 30600, 30590, 30598),
            ("2026-10-14T08:48:00-04:00", 30598, 30610, 30596, 30605),
            ("2026-10-14T08:49:00-04:00", 30605, 30616, 30600, 30612),
        ])
        hit = first_touch(path, 30615, 1, "target")
        self.assertEqual(hit["bar_start"], "2026-10-14T08:49:00-04:00")
        self.assertEqual(hit["bar_end"], "2026-10-14T08:50:00-04:00")

    def test_first_stop_touch_for_short_uses_high(self):
        path = path_frame([
            ("2026-10-07T10:28:00-04:00", 31249, 31255, 31240, 31251),
            ("2026-10-07T10:29:00-04:00", 31251, 31263, 31245, 31258),
            ("2026-10-07T10:30:00-04:00", 31258, 31270, 31250, 31260),
        ])
        hit = first_touch(path, 31264.25, -1, "stop")
        self.assertEqual(hit["bar_start"], "2026-10-07T10:30:00-04:00")

    def test_pair_outcome_marks_same_minute_ambiguous(self):
        stop = {"bar_start": "2026-10-14T08:49:00-04:00"}
        target = {"bar_start": "2026-10-14T08:49:00-04:00"}
        self.assertEqual(pair_outcome(stop, target), "same_minute_intrabar_order_ambiguous")

    def test_pair_outcome_respects_target_before_stop(self):
        stop = {"bar_start": "2026-10-14T08:58:00-04:00"}
        target = {"bar_start": "2026-10-14T08:49:00-04:00"}
        self.assertEqual(pair_outcome(stop, target), "target_before_stop")

    def test_pair_outcome_respects_stop_before_target(self):
        stop = {"bar_start": "2026-10-07T10:32:00-04:00"}
        target = {"bar_start": "2026-10-07T10:53:00-04:00"}
        self.assertEqual(pair_outcome(stop, target), "stop_before_target")

    def test_excursions_are_directional(self):
        path = path_frame([
            ("2026-06-03T09:55:00-04:00", 30572.5, 30580, 30560, 30565),
            ("2026-06-03T09:56:00-04:00", 30565, 30570, 30540, 30550),
            ("2026-06-03T09:57:00-04:00", 30550, 30590, 30545, 30585),
        ])
        result = excursions(path, 30572.5, -1)
        self.assertEqual(result["mfe_points_from_ifvg_close"], 32.5)
        self.assertEqual(result["mae_points_from_ifvg_close"], 17.5)

    def test_first_touch_returns_none_when_level_not_reached(self):
        path = path_frame([
            ("2026-06-03T09:55:00-04:00", 30572.5, 30580, 30560, 30565),
        ])
        self.assertIsNone(first_touch(path, 30495.5, -1, "target"))


if __name__ == "__main__":
    unittest.main()

class PriorityDataIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from fede_b2026_priority_execution_path_audit import build_path_audit
        cls.frame, cls.summary = build_path_audit()

    def primary(self, date):
        rows = self.frame[
            (self.frame.trading_date == date) & self.frame.is_primary_review_variant
        ]
        self.assertEqual(len(rows), 1)
        return rows.iloc[0]

    def test_six_unique_events_and_seven_timeframe_variants(self):
        self.assertEqual(self.summary["unique_sweep_events"], 6)
        self.assertEqual(self.summary["ifvg_timeframe_variants"], 7)
        self.assertEqual(self.summary["alternative_timeframe_variants_in_same_sweep"], 1)

    def test_june_third_stops_before_local_targets(self):
        row = self.primary("2026-06-03")
        self.assertEqual(row.original_fvg_creation_bar_stop_touch_et, "2026-06-03T10:02:00-04:00")
        self.assertEqual(row.ifvg_inversion_bar_stop_touch_et, "2026-06-03T10:02:00-04:00")
        self.assertTrue(pd.isna(row.nearest_2x2_target_touch_et))
        self.assertEqual(
            row.original_fvg_creation_bar_extreme_proxy__nearest_2x2_pivot_proxy__outcome,
            "stop_touched_target_not_touched",
        )

    def test_october_seventh_stop_precedes_micro_target(self):
        row = self.primary("2026-10-07")
        self.assertEqual(row.ifvg_inversion_bar_stop_touch_et, "2026-10-07T10:32:00-04:00")
        self.assertEqual(row.nearest_1x1_target_touch_et, "2026-10-07T10:53:00-04:00")
        self.assertEqual(
            row.ifvg_inversion_bar_extreme_proxy__nearest_1x1_micro_pivot_proxy__outcome,
            "stop_before_target",
        )

    def test_october_fourteenth_local_target_precedes_both_stop_proxies(self):
        row = self.primary("2026-10-14")
        self.assertEqual(row.nearest_2x2_target_touch_et, "2026-10-14T08:49:00-04:00")
        self.assertEqual(row.original_fvg_creation_bar_stop_touch_et, "2026-10-14T08:58:00-04:00")
        self.assertEqual(row.ifvg_inversion_bar_stop_touch_et, "2026-10-14T08:58:00-04:00")
        self.assertEqual(
            row.original_fvg_creation_bar_extreme_proxy__nearest_2x2_pivot_proxy__outcome,
            "target_before_stop",
        )

    def test_cross_window_sweeps_remain_flagged(self):
        aug = self.primary("2026-08-07")
        sep = self.primary("2026-09-25")
        self.assertFalse(bool(aug.sweep_and_ifvg_same_window))
        self.assertFalse(bool(sep.sweep_and_ifvg_same_window))

    def test_september_alternative_timeframes_are_one_sweep(self):
        rows = self.frame[self.frame.trading_date == "2026-09-25"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows.sweep_group_id.nunique(), 1)
        late = rows[rows.ifvg_timeframe_minutes == 15].iloc[0]
        self.assertFalse(bool(late.is_primary_review_variant))
        self.assertTrue(pd.isna(late.nearest_2x2_target_price))

    def test_audit_never_creates_trades_or_authorizes_live_trading(self):
        self.assertEqual(self.summary["trade_signals"], 0)
        self.assertEqual(self.summary["backtest_trades"], 0)
        self.assertFalse(self.summary["pnl_calculated"])
        self.assertFalse(self.summary["live_trading_authorized"])


if __name__ == "__main__":
    unittest.main()
