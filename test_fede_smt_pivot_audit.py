import unittest
from datetime import datetime, timedelta, timezone

from fede_smt_pivot_audit import (
    _confirmed_pivots,
    scan_aligned_segment,
    strategy_window,
    load_aligned_timeframe,
    _split_contiguous,
)


def make_bars(lows, highs, closes=None, start=None, interval=1):
    start = start or datetime(2026, 6, 1, 13, 30, tzinfo=timezone.utc)
    closes = closes or [(lo + hi) / 2 for lo, hi in zip(lows, highs)]
    return [
        {
            "t": start + timedelta(minutes=interval * i),
            "o": closes[i],
            "h": highs[i],
            "l": lows[i],
            "c": closes[i],
        }
        for i in range(len(lows))
    ]


class FedeSmtPivotAuditTests(unittest.TestCase):
    def test_pivot_is_not_available_until_right_bars_close(self):
        bars = make_bars([12, 11, 8, 10, 11, 12], [13, 12, 9, 11, 12, 13])
        lows, _ = _confirmed_pivots(bars, 1, 2, 2)
        pivot = next(p for p in lows if p.index == 2)
        self.assertEqual(pivot.available_at, bars[4]["t"] + timedelta(minutes=1))
        self.assertGreater(pivot.available_at, bars[4]["t"])

    def test_nq_only_low_swing_break_is_neutral_event(self):
        nq = make_bars([12, 11, 8, 10, 11, 7, 8, 9], [15, 14, 16, 13, 14, 15, 14, 13])
        es = make_bars([22, 21, 18, 20, 21, 19, 20, 21], [25, 24, 26, 23, 24, 22, 23, 24])
        result = scan_aligned_segment(nq, es, 1, 2, 2, "2026-06-01")
        events = [e for e in result["events"] if e["pivot_side"] == "low"]
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["pattern"], "NQ_only_low_swing_break")
        self.assertEqual(events[0]["directional_mapping"], "unresolved_not_assigned")
        self.assertEqual(events[0]["available_at_utc"], (nq[5]["t"] + timedelta(minutes=1)).isoformat())

    def test_es_only_high_swing_break_is_detected(self):
        nq = make_bars([12, 11, 10, 11, 12, 11, 10, 11], [15, 14, 16, 13, 14, 15, 14, 13])
        es = make_bars([22, 21, 20, 21, 22, 21, 20, 21], [25, 24, 26, 23, 24, 27, 25, 24])
        result = scan_aligned_segment(nq, es, 1, 2, 2, "2026-06-01")
        events = [e for e in result["events"] if e["pivot_side"] == "high"]
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["pattern"], "ES_only_high_swing_break")

    def test_simultaneous_same_side_break_is_not_smt_divergence(self):
        nq = make_bars([12, 11, 8, 10, 11, 7, 8, 9], [14, 13, 10, 12, 13, 9, 10, 11])
        es = make_bars([22, 21, 18, 20, 21, 17, 18, 19], [24, 23, 20, 22, 23, 19, 20, 21])
        result = scan_aligned_segment(nq, es, 1, 2, 2, "2026-06-01")
        self.assertFalse(result["events"])
        self.assertEqual(result["counts"]["synchronous_low_breaks"], 1)

    def test_one_market_without_same_side_reference_cannot_create_divergence(self):
        nq = make_bars([12, 11, 8, 10, 11, 7, 8, 9], [15, 14, 16, 13, 14, 15, 14, 13])
        es = make_bars([22, 21, 20, 21, 22, 19, 20, 21], [25, 24, 26, 23, 24, 22, 23, 24])
        result = scan_aligned_segment(nq, es, 1, 2, 2, "2026-06-01")
        self.assertFalse(any(e["pivot_side"] == "low" for e in result["events"]))

    def test_tied_extremes_do_not_create_unique_pivot(self):
        bars = make_bars([10, 9, 8, 8, 9, 10], [12, 11, 10, 10, 11, 12])
        lows, highs = _confirmed_pivots(bars, 1, 2, 2)
        self.assertFalse(any(p.index in (2, 3) for p in lows))
        self.assertFalse(any(p.index in (2, 3) for p in highs))

    def test_cross_side_sweeps_are_marked_ambiguous_not_signalled(self):
        nq = make_bars([12, 11, 8, 10, 11, 7, 8, 9], [15, 14, 16, 13, 14, 15, 14, 13])
        es = make_bars([22, 21, 18, 20, 21, 19, 20, 21], [25, 24, 26, 23, 24, 27, 25, 24])
        result = scan_aligned_segment(nq, es, 1, 2, 2, "2026-06-01")
        self.assertFalse(result["events"])
        self.assertEqual(result["counts"]["ambiguous_cross_side_bars"], 1)

    def test_nonfinite_ohlc_rejected_for_both_markets(self):
        for market in ("NQ", "ES"):
            for field in ("o", "h", "l", "c"):
                for value in (float("inf"), float("-inf"), float("nan")):
                    with self.subTest(market=market, field=field, value=value):
                        nq = make_bars([98], [102], [101])
                        es = make_bars([198], [202], [201])
                        (nq if market == "NQ" else es)[0][field] = value
                        with self.assertRaisesRegex(ValueError, f"{market} non-finite OHLC"):
                            scan_aligned_segment(nq, es, 1, 2, 2, "2026-06-01")

    def test_non_aligned_timestamps_are_rejected(self):
        nq = make_bars([12, 11, 8, 10, 11, 7, 8, 9], [15, 14, 16, 13, 14, 15, 14, 13])
        es = make_bars([22, 21, 18, 20, 21, 19, 20, 21], [25, 24, 26, 23, 24, 22, 23, 24])
        es[4]["t"] += timedelta(minutes=1)
        with self.assertRaisesRegex(ValueError, "unaligned"):
            scan_aligned_segment(nq, es, 1, 2, 2, "2026-06-01")

    def test_time_gap_must_be_split_before_scanning(self):
        nq = make_bars([12, 11, 8, 10, 11, 7, 8, 9], [15, 14, 16, 13, 14, 15, 14, 13])
        es = make_bars([22, 21, 18, 20, 21, 19, 20, 21], [25, 24, 26, 23, 24, 22, 23, 24])
        nq[5]["t"] += timedelta(minutes=2)
        es[5]["t"] += timedelta(minutes=2)
        with self.assertRaisesRegex(ValueError, "non-contiguous"):
            scan_aligned_segment(nq, es, 1, 2, 2, "2026-06-01")

    def test_prefix_causality_no_future_pivot_changes_past_events(self):
        nq = make_bars([12, 11, 8, 10, 11, 7, 8, 9, 10, 11], [14, 13, 10, 12, 13, 9, 10, 11, 12, 13])
        es = make_bars([22, 21, 18, 20, 21, 19, 20, 21, 22, 23], [24, 23, 20, 22, 23, 21, 22, 23, 24, 25])
        full = scan_aligned_segment(nq, es, 1, 2, 2, "2026-06-01")["events"]
        for end in range(1, len(nq) + 1):
            prefix = scan_aligned_segment(nq[:end], es[:end], 1, 2, 2, "2026-06-01")["events"]
            cutoff = nq[end - 1]["t"] + timedelta(minutes=1)
            expected = [e for e in full if datetime.fromisoformat(e["available_at_utc"]) <= cutoff]
            self.assertEqual(prefix, expected)

    def test_strategy_window_uses_new_york_dst_and_end_exclusive(self):
        self.assertEqual(strategy_window(datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)), "asia_0800_0930")
        self.assertEqual(strategy_window(datetime(2026, 6, 1, 13, 30, tzinfo=timezone.utc)), "ny_am_0930_1100")
        self.assertIsNone(strategy_window(datetime(2026, 6, 1, 15, 0, tzinfo=timezone.utc)))

    def test_close_confirmation_is_reported_separately_from_wick_break(self):
        nq = make_bars([12, 11, 8, 10, 11, 7, 8, 9], [15, 14, 16, 13, 14, 15, 14, 13],
                       closes=[13, 12, 9, 11, 12, 7.5, 9, 10])
        es = make_bars([22, 21, 18, 20, 21, 19, 20, 21], [25, 24, 26, 23, 24, 22, 23, 24],
                       closes=[23, 22, 19, 21, 22, 20, 21, 22])
        result = scan_aligned_segment(nq, es, 1, 2, 2, "2026-06-01")
        event = next(e for e in result["events"] if e["pivot_side"] == "low")
        self.assertTrue(event["nq_close_beyond_reference"])
        self.assertFalse(event["es_close_beyond_reference"])


class FedeSmtPivotDatasetIntegrationTests(unittest.TestCase):
    def test_1m_common_dataset_has_expected_coverage_and_gap_splits(self):
        frame, audit = load_aligned_timeframe(1)
        self.assertEqual(len(frame), 181432)
        self.assertEqual(frame["trading_date"].nunique(), 132)
        self.assertEqual(audit["incomplete_rows_excluded"], 0)
        self.assertEqual(len(_split_contiguous(frame, 1)), 140)

    def test_5m_dataset_excludes_incomplete_and_unmatched_bars(self):
        frame, audit = load_aligned_timeframe(5)
        self.assertEqual(len(frame), 36280)
        self.assertEqual(audit["nq_incomplete_rows_excluded"], 1)
        self.assertEqual(audit["es_incomplete_rows_excluded"], 7)
        self.assertEqual(audit["complete_timestamp_mismatches_dropped"], 1)
        self.assertEqual(len(_split_contiguous(frame, 5)), 140)

    def test_15m_dataset_excludes_incomplete_and_unmatched_bars(self):
        frame, audit = load_aligned_timeframe(15)
        self.assertEqual(len(frame), 12088)
        self.assertEqual(audit["nq_incomplete_rows_excluded"], 1)
        self.assertEqual(audit["es_incomplete_rows_excluded"], 7)
        self.assertEqual(audit["complete_timestamp_mismatches_dropped"], 1)
        self.assertEqual(len(_split_contiguous(frame, 15)), 140)


if __name__ == "__main__":
    unittest.main()
