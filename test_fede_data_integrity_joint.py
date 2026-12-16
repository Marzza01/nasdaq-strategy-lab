"""Synthetic boundary checks across liquidity, POI aggregation and swing audit."""
import unittest

import pandas as pd

from fede_liquidity_events import build_event_log
from fede_b2026_poi_evidence import completed_candles
from fede_causal_swing_break_audit import audit_swing_break


class JointDataIntegrityTests(unittest.TestCase):
    def sample(self, tf):
        start = pd.Timestamp("2026-08-17 09:30", tz="America/New_York")
        ix = pd.date_range(start, periods=2 * tf + 1, freq="min")
        frame = pd.DataFrame({"open": 99., "high": 101., "low": 98., "close": 99.,
                              "trading_date": "2026-08-17"}, index=ix)
        frame.loc[ix[2 * tf - 1], "close"] = 100.5
        frame.loc[ix[-1], "high"] = 120.
        context = pd.DataFrame([{"trading_date": "2026-08-17", "prev_day_high": 100.,
                                 "prev_day_low": 90., "prev_week_high": 110., "prev_week_low": 80.}])
        swing = {"price": 100., "pivot_et": (start - pd.Timedelta(minutes=tf)).isoformat(),
                 "available_et": start.isoformat()}
        return frame, context, swing

    def test_complete_prefix_keeps_event_clocks_and_partial_tail_separate(self):
        for tf in (15, 60, 240):
            with self.subTest(tf=tf):
                frame, context, swing = self.sample(tf)
                cutoff = frame.index[-1]
                log = build_event_log(frame.iloc[:-1].rename_axis("timestamp_local").reset_index(), context)
                self.assertFalse(log.empty)
                self.assertTrue((pd.to_datetime(log.available_at_et, utc=True) <= cutoff).all())
                candles = completed_candles(frame, tf)
                self.assertEqual(len(candles), 2)
                pd.testing.assert_frame_equal(candles, completed_candles(frame.iloc[:-1], tf))
                self.assertEqual(candles.high.max(), 101.)
                result = audit_swing_break(candles, swing, "high", tf, cutoff.isoformat())
                self.assertEqual(result["wick_vs_close_observation"], "wick_then_close_beyond_later_bar")
                self.assertEqual(result["first_strict_close_beyond"]["available_at_bar_close_et"], cutoff.isoformat())
                self.assertFalse(result["eligible_for_trade_signal"])

    def test_invalid_time_inputs_rejected_at_the_respective_boundaries(self):
        for tf in (15, 60, 240):
            with self.subTest(tf=tf):
                frame, context, swing = self.sample(tf)
                duplicate = pd.concat([frame.iloc[:1], frame])
                with self.assertRaisesRegex(ValueError, "duplicate bar starts"):
                    build_event_log(duplicate.rename_axis("timestamp_local").reset_index(), context)
                with self.assertRaisesRegex(ValueError, "observed minute sequence"):
                    completed_candles(duplicate, tf)
                with self.assertRaisesRegex(ValueError, "observed minute sequence"):
                    completed_candles(frame.drop(frame.index[1]), tf)
                candles = completed_candles(frame, tf)
                candles.index = pd.DatetimeIndex([candles.index[0], candles.index[0] + pd.Timedelta(minutes=tf-1)])
                with self.assertRaisesRegex(ValueError, "bars must not overlap"):
                    audit_swing_break(candles, swing, "high", tf, frame.index[-1].isoformat())


if __name__ == "__main__":
    unittest.main()
