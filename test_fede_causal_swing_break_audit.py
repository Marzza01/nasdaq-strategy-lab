import json
import unittest
import pandas as pd

from fede_causal_swing_break_audit import OUT, audit_swing_break


def swing(price=100.0, available="2026-10-07T09:45:00-04:00"):
    return {
        "price": price,
        "pivot_et": "2026-10-07T09:30:00-04:00",
        "available_et": available,
    }


def bars(high, low, close, start="2026-10-07T09:45:00-04:00"):
    ix = pd.date_range(start, periods=len(high), freq="15min")
    return pd.DataFrame({
        "open": [99.0] * len(high),
        "high": high, "low": low, "close": close,
    }, index=ix)


class FedeCausalSwingBreakAuditTests(unittest.TestCase):
    def audit(self, frame, as_of="2026-10-07T10:30:00-04:00", side="high"):
        return audit_swing_break(frame, swing(), side, 15, as_of)

    def test_wick_only_is_distinct_from_close_beyond(self):
        result = self.audit(bars([101.0, 100.5], [98, 98], [99.5, 99.75]))
        self.assertEqual(result["wick_vs_close_observation"], "wick_only_by_cutoff")
        self.assertIsNotNone(result["first_strict_wick_breach"])
        self.assertIsNone(result["first_strict_close_beyond"])

    def test_wick_and_close_beyond_same_bar(self):
        result = self.audit(bars([101.0], [98], [100.25]), "2026-10-07T10:00:00-04:00")
        self.assertEqual(result["wick_vs_close_observation"], "wick_and_close_beyond_same_bar")
        self.assertEqual(result["first_strict_close_beyond"]["available_at_bar_close_et"], "2026-10-07T10:00:00-04:00")

    def test_wick_then_close_on_later_bar(self):
        result = self.audit(bars([101.0, 101.5], [98, 98], [99.5, 100.25]))
        self.assertEqual(result["wick_vs_close_observation"], "wick_then_close_beyond_later_bar")
        self.assertLess(
            pd.Timestamp(result["first_strict_wick_breach"]["available_at_bar_close_et"]),
            pd.Timestamp(result["first_strict_close_beyond"]["available_at_bar_close_et"]),
        )

    def test_no_strict_wick_breach_at_equal_level(self):
        result = self.audit(bars([100.0, 99.75], [98, 98], [99.5, 99.5]))
        self.assertEqual(result["wick_vs_close_observation"], "no_strict_wick_breach")

    def test_low_swing_uses_strict_downside_wick_and_close(self):
        result = self.audit(
            bars([101, 101], [99, 98], [99.5, 98.5]),
            "2026-10-07T10:30:00-04:00",
            side="low",
        )
        self.assertEqual(result["break_direction"], "down")
        self.assertEqual(result["wick_vs_close_observation"], "wick_and_close_beyond_same_bar")

    def test_future_bars_do_not_change_decision_result(self):
        base = bars([101.0, 99.5], [98, 98], [99.5, 99.5])
        extended = pd.concat([base, bars([102.0], [98], [101.0], "2026-10-07T10:30:00-04:00")])
        self.assertEqual(self.audit(base), self.audit(extended))

    def test_unavailable_swing_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "confirmed and available"):
            self.audit(bars([101], [98], [100]), "2026-10-07T09:30:00-04:00")

    def test_naive_as_of_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            self.audit(bars([101], [98], [100]), "2026-10-07T10:00:00")

    def test_unordered_or_duplicate_bars_are_rejected(self):
        frame = bars([101, 102], [98, 98], [100, 101])
        frame = frame.iloc[::-1]
        with self.assertRaisesRegex(ValueError, "ordered with unique"):
            self.audit(frame)

    def test_overlapping_native_bars_rejected(self):
        for tf in (15, 60, 240):
            for side in ("high", "low"):
                for delta in (1, tf - 1):
                    with self.subTest(timeframe=tf, side=side, delta=delta):
                        frame = bars([102, 102], [98, 98], [99, 101] if side == "high" else [101, 99])
                        start = frame.index[0]
                        frame.index = pd.DatetimeIndex([start, start + pd.Timedelta(minutes=delta)])
                        cutoff = (start + pd.Timedelta(minutes=2 * tf)).isoformat()
                        with self.assertRaisesRegex(ValueError, "bars must not overlap"):
                            audit_swing_break(frame, swing(), side, tf, cutoff)

    def test_adjacent_bars_and_gaps_remain_supported(self):
        for tf in (15, 60, 240):
            for distance in (tf, 2 * tf):
                with self.subTest(timeframe=tf, distance=distance):
                    frame = bars([102, 102], [98, 98], [99, 101])
                    start = frame.index[0]
                    frame.index = pd.DatetimeIndex([start, start + pd.Timedelta(minutes=distance)])
                    cutoff = (frame.index[-1] + pd.Timedelta(minutes=tf)).isoformat()
                    result = audit_swing_break(frame, swing(), "high", tf, cutoff)
                    self.assertEqual(result["completed_bars_observed_after_swing_available"], 2)
                    self.assertEqual(result["wick_vs_close_observation"], "wick_then_close_beyond_later_bar")
                    self.assertFalse(result["eligible_for_trade_signal"])

    def test_invalid_ohlc_is_rejected(self):
        frame = bars([101], [98], [102])
        with self.assertRaisesRegex(ValueError, "invalid OHLC"):
            self.audit(frame, "2026-10-07T10:00:00-04:00")

    def test_only_completed_bars_are_included(self):
        frame = bars([101, 102], [98, 98], [99.5, 101.0])
        result = self.audit(frame, "2026-10-07T10:00:00-04:00")
        self.assertEqual(result["completed_bars_observed_after_swing_available"], 1)
        self.assertEqual(result["wick_vs_close_observation"], "wick_only_by_cutoff")

    def test_no_structure_scope_or_trade_label_is_generated(self):
        result = self.audit(bars([101], [98], [100]), "2026-10-07T10:00:00-04:00")
        self.assertEqual(result["scope"], "unassigned")
        self.assertFalse(result["swing_selection_source_adjudicated"])
        self.assertIsNone(result["bos_choch_mss_label"])
        self.assertIsNone(result["internal_to_external_promotion"])
        self.assertFalse(result["eligible_for_trade_signal"])

    def test_archive_has_no_manual_selections_or_structure_labels(self):
        report = json.loads(OUT.read_text(encoding="utf-8"))
        self.assertEqual(report["unique_sweep_groups"], 6)
        self.assertGreater(report["candidate_rows"], 0)
        self.assertEqual(report["manual_swing_selections"], 0)
        self.assertEqual(report["overall_wick_vs_close_observations"], {
            "wick_only_by_cutoff": 17,
            "wick_and_close_beyond_same_bar": 58,
            "no_strict_wick_breach": 58,
            "wick_then_close_beyond_later_bar": 18,
        })
        self.assertEqual(report["structure_labels"], 0)
        self.assertEqual(report["trade_signals"], 0)
        for row in report["rows"]:
            self.assertEqual(row["candidate_scope"], "unassigned")
            self.assertIsNone(row["structure_label"])
            self.assertFalse(row["eligible_for_trade_signal"])


if __name__ == "__main__":
    unittest.main()
