import unittest
import random
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from fede_2026_ifvg import FVG, IFVGEvent, detect_fvgs, detect_ifvg_events, fvgs_on_path, has_single_fvg_on_path
from fede_2026_rules import (
    authorized_strategy_window,
    evaluate_trade_gate,
    select_setup,
    strategy_window,
)

NY = ZoneInfo('America/New_York')


def bar(t, o, h, l, c, timestamp=None):
    row = {'t': t, 'o': o, 'h': h, 'l': l, 'c': c}
    if timestamp is not None:
        row['timestamp'] = timestamp
    return row


class Fede2026IfvgTests(unittest.TestCase):
    def test_detects_bullish_three_candle_fvg(self):
        bars = [bar(0, 100, 101, 99, 100), bar(1, 103, 105, 102, 104), bar(2, 104, 106, 103, 105)]
        self.assertEqual(detect_fvgs(bars), [FVG(2, 1, 101, 103, None)])

    def test_detects_bearish_three_candle_fvg(self):
        bars = [bar(0, 100, 101, 99, 100), bar(1, 97, 98, 96, 97), bar(2, 96, 97, 94, 95)]
        self.assertEqual(detect_fvgs(bars), [FVG(2, -1, 97, 99, None)])

    def test_touching_edges_are_not_a_gap(self):
        bars = [bar(0, 100, 101, 99, 100), bar(1, 102, 104, 101, 103), bar(2, 103, 105, 101, 104)]
        self.assertEqual(detect_fvgs(bars), [])

    def test_detects_only_first_strict_close_inversion(self):
        bars = [bar(0, 100, 101, 99, 100), bar(1, 103, 105, 102, 104), bar(2, 104, 106, 103, 105),
                bar(3, 102, 103, 100, 102), bar(4, 100, 101, 98, 99), bar(5, 98, 100, 97, 98)]
        events = detect_ifvg_events(bars)
        self.assertEqual(len(events), 1)
        self.assertEqual((events[0].created_index, events[0].inverted_index, events[0].signal_direction), (2, 4, -1))

    def test_wick_through_without_body_close_does_not_invert(self):
        bars = [bar(0, 100, 101, 99, 100), bar(1, 103, 105, 102, 104), bar(2, 104, 106, 103, 105),
                bar(3, 102, 103, 99, 102)]
        self.assertEqual(detect_ifvg_events(bars), [])

    def test_close_exactly_on_far_edge_does_not_invert(self):
        bars = [bar(0, 100, 101, 99, 100), bar(1, 103, 105, 102, 104), bar(2, 104, 106, 103, 105),
                bar(3, 102, 103, 99, 101)]
        self.assertEqual(detect_ifvg_events(bars), [])

    def test_bearish_gap_inverts_bullish_only_after_strict_close_above(self):
        bars = [bar(0, 100, 101, 99, 100), bar(1, 97, 98, 96, 97), bar(2, 96, 97, 94, 95),
                bar(3, 98, 100, 97, 99.01)]
        events = detect_ifvg_events(bars)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].signal_direction, 1)

    def test_timeframe_continuity_rejects_missing_bar_triplet(self):
        bars = [bar(0, 100, 101, 99, 100, datetime(2026, 11, 2, 9, 30, tzinfo=NY)),
                bar(1, 103, 105, 102, 104, datetime(2026, 11, 2, 9, 32, tzinfo=NY)),
                bar(2, 104, 106, 103, 105, datetime(2026, 11, 2, 9, 33, tzinfo=NY))]
        self.assertEqual(detect_fvgs(bars, timeframe_minutes=1), [])

    def test_timeframe_continuity_rejects_naive_timestamps(self):
        bars = [
            bar(0, 100, 101, 99, 100, datetime(2026, 11, 2, 9, 30)),
            bar(1, 103, 105, 102, 104, datetime(2026, 11, 2, 9, 31)),
            bar(2, 104, 106, 103, 105, datetime(2026, 11, 2, 9, 32)),
        ]
        with self.assertRaisesRegex(ValueError, 'timezone-aware'):
            detect_fvgs(bars, timeframe_minutes=1)

    def test_timeframe_continuity_uses_elapsed_utc_time_across_spring_dst(self):
        bars = [
            bar(0, 100, 101, 99, 100, datetime(2026, 3, 8, 1, 58, tzinfo=NY)),
            bar(1, 103, 105, 102, 104, datetime(2026, 3, 8, 1, 59, tzinfo=NY)),
            bar(2, 104, 106, 103, 105, datetime(2026, 3, 8, 3, 0, tzinfo=NY)),
        ]
        self.assertEqual(detect_fvgs(bars, timeframe_minutes=1), [FVG(2, 1, 101, 103, 1)])

    def test_timeframe_continuity_uses_elapsed_utc_time_across_fall_dst(self):
        bars = [
            bar(0, 100, 101, 99, 100, datetime(2026, 11, 1, 1, 58, tzinfo=NY, fold=0)),
            bar(1, 103, 105, 102, 104, datetime(2026, 11, 1, 1, 59, tzinfo=NY, fold=0)),
            bar(2, 104, 106, 103, 105, datetime(2026, 11, 1, 1, 0, tzinfo=NY, fold=1)),
        ]
        self.assertEqual(detect_fvgs(bars, timeframe_minutes=1), [FVG(2, 1, 101, 103, 1)])

    def test_prefix_causality(self):
        bars = [bar(0, 100, 101, 99, 100), bar(1, 103, 105, 102, 104), bar(2, 104, 106, 103, 105),
                bar(3, 102, 103, 100, 102), bar(4, 100, 101, 98, 99), bar(5, 98, 100, 97, 98)]
        full = detect_ifvg_events(bars)
        for end in range(1, len(bars) + 1):
            self.assertEqual(detect_ifvg_events(bars[:end]), [event for event in full if event.inverted_index < end])

    def test_invalid_ohlc_is_rejected(self):
        with self.assertRaises(ValueError):
            detect_fvgs([bar(0, 100, 99, 98, 100), bar(1, 100, 102, 99, 101), bar(2, 101, 103, 100, 102)])

    def test_heap_detector_matches_brute_force_reference_on_seeded_series(self):
        rng = random.Random(20261128)
        bars = []
        price = 100.0
        for i in range(500):
            price += rng.uniform(-2.5, 2.5)
            open_price = price + rng.uniform(-0.7, 0.7)
            close_price = open_price + rng.uniform(-1.5, 1.5)
            high = max(open_price, close_price) + rng.uniform(0.05, 0.8)
            low = min(open_price, close_price) - rng.uniform(0.05, 0.8)
            bars.append(bar(i, open_price, high, low, close_price))
        expected = []
        for fvg in detect_fvgs(bars):
            for i in range(fvg.created_index + 1, len(bars)):
                close = bars[i]['c']
                if fvg.direction == 1 and close < fvg.lower:
                    expected.append(IFVGEvent(fvg.created_index, i, 1, -1, fvg.lower, fvg.upper))
                    break
                if fvg.direction == -1 and close > fvg.upper:
                    expected.append(IFVGEvent(fvg.created_index, i, -1, 1, fvg.lower, fvg.upper))
                    break
        expected.sort(key=lambda event: (event.inverted_index, event.created_index))
        self.assertEqual(detect_ifvg_events(bars), expected)

    def test_path_count_requires_exactly_one_intersecting_zone(self):
        gaps = [FVG(2, 1, 101, 103), FVG(5, -1, 106, 108), FVG(8, 1, 90, 92)]
        self.assertEqual(len(fvgs_on_path(gaps, 100, 105, as_of_index=4)), 1)
        self.assertTrue(has_single_fvg_on_path(gaps, 100, 105, as_of_index=4))
        self.assertFalse(has_single_fvg_on_path(gaps, 100, 110, as_of_index=8))

    def test_path_gate_excludes_fvgs_created_in_the_future(self):
        gaps = [FVG(2, 1, 101, 103), FVG(8, -1, 104, 106)]
        self.assertTrue(has_single_fvg_on_path(gaps, 100, 110, as_of_index=5))
        self.assertFalse(has_single_fvg_on_path(gaps, 100, 110, as_of_index=9))

    def test_path_gate_requires_valid_as_of_index(self):
        with self.assertRaises(ValueError):
            fvgs_on_path([FVG(1, 1, 101, 103)], 100, 105, as_of_index=-1)

    def test_path_is_direction_symmetric_and_excludes_gap_behind_price(self):
        gaps = [FVG(1, 1, 90, 92), FVG(2, -1, 104, 106)]
        self.assertEqual(fvgs_on_path(gaps, 100, 110, as_of_index=8), [gaps[1]])
        self.assertEqual(fvgs_on_path(gaps, 110, 100, as_of_index=8), [gaps[1]])


class Fede2026SessionRuleTests(unittest.TestCase):
    def test_asia_and_ny_windows_use_new_york_clock(self):
        self.assertEqual(strategy_window(datetime(2026, 11, 2, 8, 0, tzinfo=NY)), 'asia')
        self.assertEqual(strategy_window(datetime(2026, 11, 2, 9, 29, tzinfo=NY)), 'asia')
        self.assertEqual(strategy_window(datetime(2026, 11, 2, 9, 30, tzinfo=NY)), 'ny_am')
        self.assertEqual(strategy_window(datetime(2026, 11, 2, 10, 59, tzinfo=NY)), 'ny_am')
        self.assertIsNone(strategy_window(datetime(2026, 11, 2, 11, 0, tzinfo=NY)))

    def test_utc_timestamps_respect_new_york_dst(self):
        summer = datetime(2026, 7, 1, 12, 0, tzinfo=timezone.utc)
        winter = datetime(2026, 11, 2, 13, 0, tzinfo=timezone.utc)
        self.assertEqual(strategy_window(summer), 'asia')
        self.assertEqual(strategy_window(winter), 'asia')

    def test_legacy_asia_classification_is_not_an_authorized_window(self):
        for hour, minute in ((8, 0), (9, 29)):
            timestamp = datetime(2026, 11, 2, hour, minute, tzinfo=NY)
            self.assertEqual(strategy_window(timestamp), 'asia')
            self.assertIsNone(authorized_strategy_window(timestamp))

    def test_only_source_resolved_ny_am_is_authorized(self):
        self.assertEqual(
            authorized_strategy_window(datetime(2026, 11, 2, 9, 30, tzinfo=NY)),
            'ny_am',
        )
        self.assertEqual(
            authorized_strategy_window(datetime(2026, 11, 2, 10, 59, tzinfo=NY)),
            'ny_am',
        )
        self.assertIsNone(
            authorized_strategy_window(datetime(2026, 11, 2, 20, 15, tzinfo=NY))
        )

    def test_trade_gate_fails_closed_for_unresolved_asia_candidate_window(self):
        args = self.valid_kwargs()
        args['timestamp'] = datetime(2026, 11, 2, 8, 30, tzinfo=NY)
        result = evaluate_trade_gate(**args)
        self.assertFalse(result.allowed)
        self.assertEqual(result.reason, 'asia_window_unresolved')
        self.assertEqual(result.window, 'asia')

    def test_naive_timestamp_is_rejected(self):
        with self.assertRaises(ValueError):
            strategy_window(datetime(2026, 11, 2, 9, 30))

    def test_model_sequence_prefers_manipulation_then_continuation_then_pullback(self):
        self.assertEqual(select_setup(True, True, True), 'manipulation')
        self.assertEqual(select_setup(False, True, True), 'continuation')
        self.assertEqual(select_setup(False, False, True), 'pullback')
        self.assertIsNone(select_setup(False, False, False))

    def valid_kwargs(self):
        return dict(timestamp=datetime(2026, 11, 2, 9, 45, tzinfo=NY),
                    manipulation_ready=False, continuation_ready=True, pullback_ready=False,
                    liquidity_sweep_confirmed=True, ifvg_confirmed=True, clear_liquidity_target=True,
                    higher_timeframe_clear=True, day_conditions_good=True,
                    trades_taken_this_window=0, risk_percent=0.5)

    def test_valid_setup_passes_without_mandatory_smt_or_cisd_arguments(self):
        result = evaluate_trade_gate(**self.valid_kwargs())
        self.assertTrue(result.allowed)
        self.assertEqual(result.setup, 'continuation')
        self.assertEqual(result.reason, 'eligible_for_backtest_only')

    def test_missing_primary_component_blocks_setup(self):
        args = self.valid_kwargs(); args['ifvg_confirmed'] = False
        self.assertEqual(evaluate_trade_gate(**args).reason, 'ifvg_missing')

    def test_no_extra_trade_after_one_trade_in_same_window(self):
        args = self.valid_kwargs(); args['trades_taken_this_window'] = 1
        self.assertEqual(evaluate_trade_gate(**args).reason, 'one_trade_per_window_limit')

    def test_outside_window_is_not_eligible(self):
        args = self.valid_kwargs(); args['timestamp'] = datetime(2026, 11, 2, 12, 0, tzinfo=NY)
        self.assertEqual(evaluate_trade_gate(**args).reason, 'outside_strategy_window')

    def test_unfavorable_day_and_unclear_htf_block(self):
        args = self.valid_kwargs(); args['day_conditions_good'] = False
        self.assertEqual(evaluate_trade_gate(**args).reason, 'day_conditions_not_suitable')
        args = self.valid_kwargs(); args['higher_timeframe_clear'] = False
        self.assertEqual(evaluate_trade_gate(**args).reason, 'higher_timeframe_context_unclear')

    def test_both_source_risk_boundaries_are_accepted(self):
        for risk in (0.5, 0.7):
            args = self.valid_kwargs(); args['risk_percent'] = risk
            self.assertTrue(evaluate_trade_gate(**args).allowed)

    def test_no_trade_if_no_model_is_ready(self):
        args = self.valid_kwargs()
        args.update(manipulation_ready=False, continuation_ready=False, pullback_ready=False)
        self.assertEqual(evaluate_trade_gate(**args).reason, 'no_valid_setup_model')

    def test_risk_outside_source_range_blocks(self):
        args = self.valid_kwargs(); args['risk_percent'] = 0.8
        self.assertEqual(evaluate_trade_gate(**args).reason, 'risk_outside_source_range')


if __name__ == '__main__':
    unittest.main()
