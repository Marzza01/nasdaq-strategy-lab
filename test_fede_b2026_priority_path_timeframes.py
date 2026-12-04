import unittest
from unittest.mock import patch

import pandas as pd

from fede_b2026_priority_path_timeframes import (
    build_matrix,
    count_path,
    session_at_decision,
)


def synthetic_15m_decision(tail_low=10.5, tail_close=10.8):
    start = pd.Timestamp("2026-06-02T18:00:00-04:00")
    index = pd.date_range(start, periods=46, freq="min")
    rows = []
    for minute in range(46):
        if minute < 15:
            values = (9.0, 10.0, 8.0, 9.5)
        elif minute < 30:
            values = (10.5, 12.0, 9.5, 11.0)
        elif minute < 45:
            values = (11.2, 12.5, 11.0, 11.5)
        else:
            values = (11.5, 11.8, tail_low, tail_close)
        rows.append(values)
    return pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=index)


class PriorityPathTimeframeTests(unittest.TestCase):
    def test_session_cutoff_returns_only_complete_minutes(self):
        start = pd.Timestamp("2026-06-02T18:00:00-04:00")
        index = pd.date_range(start, periods=5, freq="min")
        minute = pd.DataFrame(
            {"open": range(5), "high": range(5), "low": range(5), "close": range(5)},
            index=index,
        )
        cutoff = start + pd.Timedelta(minutes=4)
        with patch(
            "fede_b2026_priority_path_timeframes.session_open_for",
            return_value=start,
        ):
            result = session_at_decision(minute, "2026-06-03", cutoff)
        self.assertEqual(len(result), 4)
        self.assertEqual(result.index[-1] + pd.Timedelta(minutes=1), cutoff)
        self.assertNotIn(cutoff, result.index)

    def test_session_cutoff_rejects_missing_or_partial_minutes(self):
        start = pd.Timestamp("2026-06-02T18:00:00-04:00")
        index = pd.date_range(start, periods=5, freq="min").delete(2)
        minute = pd.DataFrame(
            {"open": 1.0, "high": 2.0, "low": 0.0, "close": 1.0},
            index=index,
        )
        with patch(
            "fede_b2026_priority_path_timeframes.session_open_for",
            return_value=start,
        ):
            with self.assertRaisesRegex(ValueError, "incomplete one-minute history"):
                session_at_decision(minute, "2026-06-03", start + pd.Timedelta(minutes=4))
            with self.assertRaisesRegex(ValueError, "incomplete one-minute history"):
                session_at_decision(
                    pd.DataFrame(
                        {"open": 1.0, "high": 2.0, "low": 0.0, "close": 1.0},
                        index=pd.date_range(start, periods=5, freq="min"),
                    ),
                    "2026-06-03",
                    start + pd.Timedelta(minutes=3, seconds=30),
                )

    def test_partial_higher_timeframe_tail_updates_decision_mitigation(self):
        closed = synthetic_15m_decision(tail_low=10.5, tail_close=10.8)
        result = count_path(closed, 15, 9.0)
        self.assertEqual(result["geometric"], 1)
        self.assertEqual(result["last_complete_bar_end_et"], "2026-06-02T18:45:00-04:00")
        self.assertEqual(result["decision_close_available_at_et"], "2026-06-02T18:46:00-04:00")
        self.assertEqual(result["decision_tail_minutes"], 1)
        self.assertEqual(result["untouched_at_last_bar_close"], 1)
        self.assertEqual(result["not_fully_filled_at_last_bar_close"], 1)
        self.assertEqual(result["partial_tail_touched_zone_count"], 1)
        self.assertEqual(result["partial_tail_fully_filled_zone_count"], 0)
        self.assertEqual(result["untouched_at_decision"], 0)
        self.assertEqual(result["not_fully_filled_at_decision"], 1)
        self.assertFalse(result["single_zone_untouched_at_decision"])
        self.assertTrue(result["single_zone_not_fully_filled_at_decision"])

    def test_partial_tail_full_fill_is_not_reported_as_unfilled_at_decision(self):
        closed = synthetic_15m_decision(tail_low=9.5, tail_close=9.8)
        result = count_path(closed, 15, 12.0)
        self.assertEqual(result["geometric"], 1)
        self.assertEqual(result["partial_tail_touched_zone_count"], 1)
        self.assertEqual(result["partial_tail_fully_filled_zone_count"], 1)
        self.assertEqual(result["untouched_at_decision"], 0)
        self.assertEqual(result["not_fully_filled_at_decision"], 0)
        self.assertFalse(result["single_zone_not_fully_filled_at_decision"])

    def test_count_path_rejects_invalid_timeframe_and_noncausal_input(self):
        closed = synthetic_15m_decision()
        with self.assertRaisesRegex(ValueError, "positive integer"):
            count_path(closed, 0, 9.0)
        with self.assertRaisesRegex(ValueError, "positive integer"):
            count_path(closed, True, 9.0)
        naive = closed.copy()
        naive.index = naive.index.tz_localize(None)
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            count_path(naive, 15, 9.0)
        missing = closed.drop(closed.index[10])
        with self.assertRaisesRegex(ValueError, "contiguous"):
            count_path(missing, 15, 9.0)

    def test_real_matrix_reconciles_source_timeframe_and_never_enables_trading(self):
        matrix = build_matrix()
        self.assertEqual(len(matrix), 35)
        self.assertEqual(matrix.sweep_group_id.nunique(), 6)
        self.assertEqual(int(matrix.primary_variant.sum()), 30)
        self.assertEqual(int((~matrix.primary_variant).sum()), 5)
        self.assertEqual(matrix.loc[matrix.primary_variant, "event_id"].nunique(), 6)
        self.assertTrue(matrix.manual_source_review_required.all())
        self.assertFalse(matrix.eligible_for_trade_signal.any())
        self.assertFalse(matrix.eligible_for_backtest.any())
        self.assertFalse(matrix.visual_clarity_adjudicated.any())
        self.assertTrue(
            pd.to_datetime(matrix.last_complete_bar_end_et, utc=True).le(
                pd.to_datetime(matrix.decision_et, utc=True)
            ).all()
        )
        self.assertTrue(
            matrix.untouched_at_decision.le(matrix.untouched_at_last_bar_close).all()
        )
        self.assertTrue(
            matrix.not_fully_filled_at_decision.le(
                matrix.not_fully_filled_at_last_bar_close
            ).all()
        )


if __name__ == "__main__":
    unittest.main()
