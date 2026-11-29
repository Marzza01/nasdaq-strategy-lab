import unittest
import pandas as pd

from fabio_cross_market_study import (
    build_cross_market_study,
    cross_market_delta_group,
    cross_market_rejection_group,
    summarize_cross_market,
)


class FabioCrossMarketStudyTests(unittest.TestCase):
    def candles(self):
        return pd.DataFrame([
            {
                "bucket_end_et": "2026-11-09T09:33:00-05:00",
                "timeframe_minutes": 3, "complete_minute_coverage": True, "close": 100.0,
                "delta": 10, "delta_direction": 1, "price_direction": -1,
                "aggression_progress_alignment": -1, "aggression_rejected": True,
                "aggression_without_progress": False,
            },
            {
                "bucket_end_et": "2026-11-09T09:36:00-05:00",
                "timeframe_minutes": 3, "complete_minute_coverage": True, "close": 101.0,
                "delta": -10, "delta_direction": -1, "price_direction": -1,
                "aggression_progress_alignment": 1, "aggression_rejected": False,
                "aggression_without_progress": False,
            },
        ])

    def minutes(self, start="2026-11-09T14:33:00Z", closes=(101, 102, 103, 104, 105, 106, 107)):
        ts = pd.date_range(start, periods=len(closes), freq="min")
        return pd.DataFrame({"ts": ts, "close": list(closes)})

    def test_delta_alignment_classifies_same_opposed_and_neutral(self):
        self.assertEqual(cross_market_delta_group(1, 1), "same_direction")
        self.assertEqual(cross_market_delta_group(-1, 1), "opposed")
        self.assertEqual(cross_market_delta_group(0, 1), "neutral")

    def test_invalid_direction_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "direction"):
            cross_market_delta_group(2, 1)

    def test_rejection_confluence_classifies_four_states(self):
        self.assertEqual(cross_market_rejection_group(True, True), "both_rejected")
        self.assertEqual(cross_market_rejection_group(True, False), "nq_only_rejected")
        self.assertEqual(cross_market_rejection_group(False, True), "es_only_rejected")
        self.assertEqual(cross_market_rejection_group(False, False), "neither_rejected")

    def test_study_aligns_events_and_uses_future_bar_after_availability(self):
        nq = self.candles()
        es = self.candles()
        es.loc[0, "delta_direction"] = 1
        es.loc[0, "aggression_rejected"] = True
        es.loc[1, "delta_direction"] = 1
        es.loc[1, "aggression_rejected"] = False
        nq_minutes = self.minutes()
        es_minutes = self.minutes(closes=(201, 202, 203, 204, 205, 206, 207))
        result = build_cross_market_study(nq, es, nq_minutes, es_minutes, horizons=(1, 3))
        self.assertEqual(len(result), 4)
        first = result.iloc[0]
        self.assertEqual(first.delta_alignment, "same_direction")
        self.assertEqual(first.rejection_confluence, "both_rejected")
        self.assertEqual(first.future_bar_start_et, "2026-11-09T09:33:00-05:00")
        self.assertEqual(first.nq_forward_points, 1.0)
        second_event = result[result.event_id.str.endswith("|2")].iloc[0]
        self.assertEqual(second_event.delta_alignment, "opposed")

    def test_final_rth_candle_is_retained_but_forward_horizon_is_outside_rth(self):
        nq = self.candles().iloc[:1].copy()
        es = self.candles().iloc[:1].copy()
        nq.loc[0, "bucket_end_et"] = "2026-11-09T16:00:00-05:00"
        es.loc[0, "bucket_end_et"] = "2026-11-09T16:00:00-05:00"
        result = build_cross_market_study(nq, es, self.minutes(), self.minutes(closes=(201,202,203,204,205,206,207)), horizons=(1,))
        self.assertEqual(len(result), 1)
        self.assertFalse(bool(result.iloc[0].future_bars_available))
        self.assertEqual(result.iloc[0].missing_reason, "outside_rth")

    def test_incomplete_candles_are_excluded(self):
        nq = self.candles()
        es = self.candles()
        nq.loc[1, "complete_minute_coverage"] = False
        result = build_cross_market_study(nq, es, self.minutes(), self.minutes(closes=(201,202,203,204,205,206,207)), horizons=(1,))
        self.assertEqual(result.event_id.nunique(), 1)

    def test_missing_future_bar_is_explicit(self):
        result = build_cross_market_study(
            self.candles().iloc[:1], self.candles().iloc[:1],
            self.minutes(closes=(101,)), self.minutes(closes=(201,)), horizons=(3,),
        )
        self.assertFalse(bool(result.iloc[0].future_bars_available))
        self.assertEqual(result.iloc[0].missing_reason, "missing_future_minute")

    def test_partial_future_market_data_is_not_marked_available(self):
        result = build_cross_market_study(
            self.candles().iloc[:1], self.candles().iloc[:1],
            self.minutes(), self.minutes().iloc[1:], horizons=(1,),
        )
        self.assertFalse(bool(result.iloc[0].future_bars_available))
        self.assertEqual(result.iloc[0].missing_reason, "missing_future_minute")
        self.assertIsNone(result.iloc[0].nq_future_close)
        self.assertIsNone(result.iloc[0].es_future_close)

    def test_duplicate_bucket_end_is_rejected(self):
        nq = pd.concat([self.candles(), self.candles().iloc[[0]]], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "duplicate bucket end"):
            build_cross_market_study(nq, self.candles(), self.minutes(), self.minutes(closes=(201,202,203,204,205,206,207)), horizons=(1,))

    def test_duplicate_minute_timestamps_are_rejected(self):
        mins = pd.concat([self.minutes(), self.minutes().iloc[[0]]], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "duplicate timestamps"):
            build_cross_market_study(self.candles(), self.candles(), mins, self.minutes(closes=(201,202,203,204,205,206,207)), horizons=(1,))

    def test_summary_counts_unique_events_not_horizon_rows(self):
        result = build_cross_market_study(
            self.candles(), self.candles(),
            self.minutes(), self.minutes(closes=(201,202,203,204,205,206,207)), horizons=(1,3),
        )
        summary = summarize_cross_market(result, "delta_alignment")
        self.assertEqual(summary.groupby("horizon_minutes").events.sum().to_dict(), {1: 2, 3: 2})
        self.assertIn("mean_nq_return_in_delta_direction_points", summary.columns)


if __name__ == "__main__":
    unittest.main()
