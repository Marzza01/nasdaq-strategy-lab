import unittest
from datetime import datetime, timedelta, timezone

import pandas as pd

from fede_sweep_ifvg_confluence_audit import match_sweeps_to_ifvg

from fede_liquidity_event_cycle_audit import (
    build_cycle_event_log, match_sweeps_to_ifvg_fast, scan_reclaim_cycles,
    select_one_per_window,
)


T0 = datetime(2026, 11, 2, 9, 30, tzinfo=timezone.utc)


def bar(minute, o, h, l, c):
    return {
        "trading_date": "2026-11-02",
        "timestamp": T0 + timedelta(minutes=minute),
        "open": float(o), "high": float(h), "low": float(l), "close": float(c),
    }


class RepeatedReclaimCycleTests(unittest.TestCase):
    def test_high_level_same_bar_wick_reclaim(self):
        rows = scan_reclaim_cycles([bar(0, 99, 101, 98, 99)], "prev_day_high", 100)
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]["same_bar_as_penetration"])
        self.assertEqual(rows[0]["bars_since_penetration"], 0)

    def test_low_level_same_bar_wick_reclaim(self):
        rows = scan_reclaim_cycles([bar(0, 101, 102, 99, 101)], "prev_day_low", 100)
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]["same_bar_as_penetration"])

    def test_delayed_reclaim_is_linked_to_first_penetration(self):
        bars = [
            bar(0, 99, 101, 98, 100.5),
            bar(1, 100.5, 102, 100.1, 101),
            bar(2, 101, 101.5, 99.5, 99.5),
        ]
        rows = scan_reclaim_cycles(bars, "prev_day_high", 100)
        self.assertEqual(len(rows), 1)
        self.assertFalse(rows[0]["same_bar_as_penetration"])
        self.assertEqual(rows[0]["bars_since_penetration"], 2)
        self.assertEqual(rows[0]["minutes_since_penetration"], 2.0)

    def test_second_cycle_after_first_reclaim_is_not_lost(self):
        bars = [
            bar(0, 99, 101, 98, 99),       # first same-bar sweep
            bar(1, 99, 101, 98, 100.5),    # penetration, closes outside
            bar(2, 100.5, 102, 100.1, 101),
            bar(3, 101, 101.5, 99.5, 99.5),# delayed reclaim
            bar(4, 99.5, 101, 99, 99.2),   # third same-bar sweep
        ]
        rows = scan_reclaim_cycles(bars, "prev_day_high", 100)
        self.assertEqual(len(rows), 3)
        self.assertEqual([x["penetration_bar_index"] for x in rows], [0, 1, 4])
        self.assertEqual([x["bars_since_penetration"] for x in rows], [0, 2, 0])

    def test_unreclaimed_breakout_does_not_emit_candidate(self):
        bars = [
            bar(0, 99, 101, 98, 100.5),
            bar(1, 100.5, 102, 100.1, 101),
            bar(2, 101, 103, 100.5, 102),
        ]
        self.assertEqual(scan_reclaim_cycles(bars, "prev_day_high", 100), [])

    def test_return_from_outside_without_known_penetration_is_not_a_cycle(self):
        bars = [
            bar(0, 101, 102, 100.5, 101),
            bar(1, 101, 101.5, 99.5, 99.5),
        ]
        self.assertEqual(scan_reclaim_cycles(bars, "prev_day_high", 100), [])

    def test_one_per_window_collapses_same_sweep_timeframe_duplicates(self):
        rows = [
            {"trading_date": "2026-11-02", "window": "ny_am", "level_name": "prev_day_high",
             "level_price": 100.0, "sweep_available_at": "2026-11-02T09:35:00-05:00",
             "ifvg_available_at": "2026-11-02T09:40:00-05:00", "ifvg_timeframe_minutes": 5},
            {"trading_date": "2026-11-02", "window": "ny_am", "level_name": "prev_day_high",
             "level_price": 100.0, "sweep_available_at": "2026-11-02T09:35:00-05:00",
             "ifvg_available_at": "2026-11-02T09:45:00-05:00", "ifvg_timeframe_minutes": 15},
        ]
        selected, ties = select_one_per_window(rows)
        self.assertEqual(len(selected), 1)
        self.assertEqual(int(selected.iloc[0]["ifvg_timeframe_minutes"]), 5)
        self.assertEqual(ties, [])

    def test_one_per_window_selects_earliest_confirmation_without_using_outcome(self):
        rows = [
            {"trading_date": "2026-11-02", "window": "ny_am", "level_name": "prev_day_high",
             "level_price": 100.0, "sweep_available_at": "2026-11-02T09:35:00-05:00",
             "ifvg_available_at": "2026-11-02T09:42:00-05:00", "ifvg_timeframe_minutes": 1},
            {"trading_date": "2026-11-02", "window": "ny_am", "level_name": "prev_day_low",
             "level_price": 90.0, "sweep_available_at": "2026-11-02T09:38:00-05:00",
             "ifvg_available_at": "2026-11-02T09:40:00-05:00", "ifvg_timeframe_minutes": 5},
            {"trading_date": "2026-11-02", "window": "asia", "level_name": "prev_day_low",
             "level_price": 90.0, "sweep_available_at": "2026-11-02T08:20:00-05:00",
             "ifvg_available_at": "2026-11-02T08:24:00-05:00", "ifvg_timeframe_minutes": 1},
        ]
        selected, ties = select_one_per_window(rows)
        self.assertEqual(len(selected), 2)
        ny = selected.loc[selected["window"] == "ny_am"].iloc[0]
        self.assertEqual(ny["level_name"], "prev_day_low")
        self.assertEqual(ties, [])

    def test_one_per_window_rejects_all_exact_time_ties(self):
        rows = [
            {"trading_date": "2026-11-02", "window": "ny_am", "level_name": "prev_day_high",
             "level_price": 100.0, "sweep_available_at": "2026-11-02T09:35:00-05:00",
             "ifvg_available_at": "2026-11-02T09:40:00-05:00", "ifvg_timeframe_minutes": 1},
            {"trading_date": "2026-11-02", "window": "ny_am", "level_name": "prev_day_low",
             "level_price": 90.0, "sweep_available_at": "2026-11-02T09:36:00-05:00",
             "ifvg_available_at": "2026-11-02T09:40:00-05:00", "ifvg_timeframe_minutes": 5},
        ]
        selected, ties = select_one_per_window(rows)
        self.assertTrue(selected.empty)
        self.assertEqual(len(ties), 1)
        self.assertEqual(ties[0]["tied_candidates"], 2)

    def test_one_per_window_empty_input_is_safe(self):
        selected, ties = select_one_per_window([])
        self.assertTrue(selected.empty)
        self.assertEqual(ties, [])

    def test_cycle_scanner_preserves_all_baseline_reclaims_on_full_source_data(self):
        import pandas as pd
        from pathlib import Path
        from fede_full_session_data import ROOT

        baseline = pd.read_parquet(
            ROOT / "data" / "derived" / "fede_full_session" / "MNQ_liquidity_level_events.parquet"
        )
        baseline = baseline.loc[
            (baseline["event_type"] == "reclaim_candidate")
            & baseline["window"].isin(["asia_0800_0930", "ny_am_0930_1100"])
        ]
        cycles = build_cycle_event_log()
        key_columns = ["trading_date", "level_name", "level_price", "available_at_et"]
        baseline_keys = {
            (str(r[0]), str(r[1]), round(float(r[2]), 6), str(r[3]))
            for r in baseline[key_columns].itertuples(index=False, name=None)
        }
        cycle_keys = {
            (str(r[0]), str(r[1]), round(float(r[2]), 6), str(r[3]))
            for r in cycles[key_columns].itertuples(index=False, name=None)
        }
        self.assertEqual(baseline_keys - cycle_keys, set())
        self.assertGreater(len(cycle_keys), len(baseline_keys))

    def test_fast_matcher_matches_reference_and_does_not_reuse_ifvg(self):
        from zoneinfo import ZoneInfo
        t0 = datetime(2026, 11, 2, 9, 30, tzinfo=ZoneInfo("America/New_York"))
        sweeps = pd.DataFrame([
            {"event_type": "reclaim_candidate", "trading_date": "2026-11-02",
             "available_at_et": t0.isoformat(), "level_side": "high",
             "level_name": "prev_day_high", "level_price": 100.0,
             "prev_day_low": 90.0, "prev_week_low": 80.0,
             "prev_day_high": 110.0, "prev_week_high": 120.0},
            {"event_type": "reclaim_candidate", "trading_date": "2026-11-02",
             "available_at_et": t0.isoformat(), "level_side": "high",
             "level_name": "prev_week_high", "level_price": 105.0,
             "prev_day_low": 90.0, "prev_week_low": 80.0,
             "prev_day_high": 110.0, "prev_week_high": 120.0},
            {"event_type": "reclaim_candidate", "trading_date": "2026-11-02",
             "available_at_et": (t0 + timedelta(minutes=2)).isoformat(), "level_side": "low",
             "level_name": "prev_day_low", "level_price": 90.0,
             "prev_day_low": 90.0, "prev_week_low": 80.0,
             "prev_day_high": 110.0, "prev_week_high": 120.0},
        ])
        ifvgs = [
            {"trading_date": "2026-11-02", "timeframe": 1,
             "created_index": 1, "inverted_index": 2,
             "window": "ny_am_0930_1100", "direction": -1,
             "available_at": t0 + timedelta(minutes=1),
             "fvg_lower": 98.0, "fvg_upper": 99.0, "inversion_close": 97.0},
            {"trading_date": "2026-11-02", "timeframe": 1,
             "created_index": 3, "inverted_index": 4,
             "window": "ny_am_0930_1100", "direction": -1,
             "available_at": t0 + timedelta(minutes=3),
             "fvg_lower": 96.0, "fvg_upper": 97.0, "inversion_close": 95.0},
            {"trading_date": "2026-11-02", "timeframe": 1,
             "created_index": 5, "inverted_index": 6,
             "window": "ny_am_0930_1100", "direction": 1,
             "available_at": t0 + timedelta(minutes=4),
             "fvg_lower": 101.0, "fvg_upper": 102.0, "inversion_close": 103.0},
        ]
        reference = match_sweeps_to_ifvg(sweeps, ifvgs)
        optimized = match_sweeps_to_ifvg_fast(sweeps, ifvgs)
        self.assertEqual(optimized, reference)
        self.assertEqual(len(optimized), 3)
        used = [(row["ifvg_created_index"], row["ifvg_inverted_index"]) for row in optimized]
        self.assertEqual(len(used), len(set(used)))

    def test_unknown_level_fails_closed(self):
        with self.assertRaises(ValueError):
            scan_reclaim_cycles([bar(0, 99, 101, 98, 99)], "mid", 100)


if __name__ == "__main__":
    unittest.main()
