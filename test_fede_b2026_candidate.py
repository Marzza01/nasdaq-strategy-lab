import unittest
from unittest.mock import patch
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

from fede_b2026_candidate import (
    B2026Evidence, attach_event_time_htf_context, build_candidate_review_manifest, build_event_review_manifest,
    add_post_event_path_metrics, evaluate_b2026_candidate,
    summarize_candidate_manifest, summarize_event_manifest, summarize_post_event_paths,
)

NY = ZoneInfo('America/New_York')


def base(**updates):
    values = dict(
        timestamp=datetime(2026, 11, 2, 9, 45, tzinfo=NY),
        daily_bias_direction=1, trade_direction=1,
        day_conditions_good=True, higher_timeframe_clear=True,
        liquidity_context_confirmed=True, ifvg_confirmed=True,
        clear_liquidity_target=True, single_clear_fvg_on_path=True,
        manipulation_opportunity_present=True,
        manipulation_sweep_confirmed=True,
        manipulation_poi_reaction_confirmed=True,
        continuation_opportunity_present=False,
        opening_expansion_confirmed=None,
        continuation_pullback_to_poi_confirmed=None,
        pullback_opportunity_present=False,
        pullback_meaningful_zone_confirmed=None,
        pullback_model_confirmation=None,
        trades_taken_this_window=0, risk_percent=0.5,
    )
    values.update(updates)
    return B2026Evidence(**values)


class B2026CandidateGateTests(unittest.TestCase):
    def setUp(self):
        self.ifvg_patch = patch(
            'fede_b2026_candidate.IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026', True
        )
        self.ifvg_patch.start()
        self.addCleanup(self.ifvg_patch.stop)

    def test_unresolved_ifvg_body_vs_wick_rule_blocks_candidate(self):
        with patch('fede_b2026_candidate.IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026', False):
            decision = evaluate_b2026_candidate(base())
        self.assertEqual(decision.status, 'blocked')
        self.assertEqual(decision.reason, 'ifvg_definition_unresolved_for_2026')
        self.assertFalse(decision.eligible_for_backtest)

    def test_manipulation_model_passes_only_for_backtest(self):
        decision = evaluate_b2026_candidate(base())
        self.assertTrue(decision.eligible_for_backtest)
        self.assertEqual(decision.setup, 'manipulation')
        self.assertEqual(decision.reason, 'manipulation_candidate_complete')

    def test_manipulation_has_priority_over_continuation(self):
        decision = evaluate_b2026_candidate(base(
            continuation_opportunity_present=True,
            opening_expansion_confirmed=True,
            continuation_pullback_to_poi_confirmed=True,
        ))
        self.assertEqual(decision.setup, 'manipulation')

    def test_manipulation_cannot_fall_through_when_sweep_is_missing(self):
        decision = evaluate_b2026_candidate(base(manipulation_sweep_confirmed=False))
        self.assertFalse(decision.eligible_for_backtest)
        self.assertEqual(decision.reason, 'manipulation_sequence_not_confirmed')

    def test_unknown_manipulation_is_not_treated_as_absent(self):
        decision = evaluate_b2026_candidate(base(
            manipulation_opportunity_present=None,
            continuation_opportunity_present=True,
            opening_expansion_confirmed=True,
            continuation_pullback_to_poi_confirmed=True,
        ))
        self.assertEqual(decision.status, 'needs_manual_evidence')
        self.assertEqual(decision.blockers, ('manipulation_opportunity_present',))

    def test_continuation_passes_after_manipulation_explicitly_absent(self):
        decision = evaluate_b2026_candidate(base(
            manipulation_opportunity_present=False,
            continuation_opportunity_present=True,
            opening_expansion_confirmed=True,
            continuation_pullback_to_poi_confirmed=True,
        ))
        self.assertTrue(decision.eligible_for_backtest)
        self.assertEqual(decision.setup, 'continuation')

    def test_continuation_requires_opening_expansion_and_poi_pullback(self):
        decision = evaluate_b2026_candidate(base(
            manipulation_opportunity_present=False,
            continuation_opportunity_present=True,
            opening_expansion_confirmed=False,
            continuation_pullback_to_poi_confirmed=True,
        ))
        self.assertEqual(decision.reason, 'continuation_sequence_not_confirmed')
        self.assertIn('opening_expansion_confirmed', decision.blockers)

    def test_unknown_continuation_is_not_treated_as_absent(self):
        decision = evaluate_b2026_candidate(base(manipulation_opportunity_present=False,
                                                  continuation_opportunity_present=None))
        self.assertEqual(decision.status, 'needs_manual_evidence')

    def test_third_model_is_never_auto_promoted_to_backtest(self):
        decision = evaluate_b2026_candidate(base(
            manipulation_opportunity_present=False,
            continuation_opportunity_present=False,
            pullback_opportunity_present=True,
            pullback_meaningful_zone_confirmed=True,
            pullback_model_confirmation=True,
        ))
        self.assertEqual(decision.status, 'manual_review_required')
        self.assertFalse(decision.eligible_for_backtest)
        self.assertEqual(decision.setup, 'pullback')

    def test_third_model_requires_both_meaningful_zone_and_model_confirmation(self):
        decision = evaluate_b2026_candidate(base(
            manipulation_opportunity_present=False,
            continuation_opportunity_present=False,
            pullback_opportunity_present=True,
            pullback_meaningful_zone_confirmed=True,
            pullback_model_confirmation=False,
        ))
        self.assertEqual(decision.reason, 'pullback_sequence_not_confirmed')

    def test_unknown_third_model_evidence_requires_manual_annotation(self):
        decision = evaluate_b2026_candidate(base(
            manipulation_opportunity_present=False,
            continuation_opportunity_present=False,
            pullback_opportunity_present=True,
            pullback_meaningful_zone_confirmed=None,
            pullback_model_confirmation=True,
        ))
        self.assertEqual(decision.status, 'needs_manual_evidence')

    def test_daily_bias_and_trade_direction_must_be_clear_and_aligned(self):
        self.assertEqual(evaluate_b2026_candidate(base(daily_bias_direction=0)).reason,
                         'daily_bias_unclear')
        self.assertEqual(evaluate_b2026_candidate(base(trade_direction=-1)).reason,
                         'candidate_countertrend_to_daily_bias')

    def test_pullback_direction_mismatch_stays_manual_not_automatically_blocked(self):
        decision = evaluate_b2026_candidate(base(
            trade_direction=-1,
            manipulation_opportunity_present=False,
            manipulation_sweep_confirmed=None,
            manipulation_poi_reaction_confirmed=None,
            continuation_opportunity_present=False,
            opening_expansion_confirmed=None,
            continuation_pullback_to_poi_confirmed=None,
            pullback_opportunity_present=True,
            pullback_meaningful_zone_confirmed=True,
            pullback_model_confirmation=True,
        ))
        self.assertEqual(decision.status, 'manual_review_required')
        self.assertIn('pullback_directional_alignment_not_defined_by_source', decision.blockers)

    def test_common_context_is_fail_closed(self):
        decision = evaluate_b2026_candidate(base(single_clear_fvg_on_path=None))
        self.assertEqual(decision.status, 'needs_manual_evidence')
        self.assertIn('single_clear_fvg_on_path', decision.blockers)
        decision = evaluate_b2026_candidate(base(clear_liquidity_target=False))
        self.assertEqual(decision.status, 'blocked')

    def test_no_trade_when_day_or_higher_timeframe_is_unsuitable(self):
        self.assertIn('day_conditions_good', evaluate_b2026_candidate(base(day_conditions_good=False)).blockers)
        self.assertIn('higher_timeframe_clear', evaluate_b2026_candidate(base(higher_timeframe_clear=False)).blockers)

    def test_one_trade_per_window_and_source_risk_range(self):
        self.assertEqual(evaluate_b2026_candidate(base(trades_taken_this_window=1)).reason,
                         'one_trade_per_window_limit')
        for risk in (0.5, 0.7):
            self.assertTrue(evaluate_b2026_candidate(base(risk_percent=risk)).eligible_for_backtest)
        self.assertEqual(evaluate_b2026_candidate(base(risk_percent=0.8)).reason,
                         'risk_outside_source_range')

    def test_asia_window_is_research_only_and_ny_uses_new_york_dst(self):
        asia = evaluate_b2026_candidate(base(timestamp=datetime(2026, 7, 1, 8, 30, tzinfo=NY)))
        ny = evaluate_b2026_candidate(base(timestamp=datetime(2026, 11, 2, 10, 0, tzinfo=NY)))
        self.assertEqual(asia.window, 'asia')
        self.assertEqual(asia.status, 'blocked')
        self.assertEqual(asia.reason, 'asia_window_unresolved')
        self.assertFalse(asia.eligible_for_backtest)
        self.assertEqual(ny.window, 'ny_am')
        self.assertTrue(ny.eligible_for_backtest)

    def test_outside_windows_are_blocked(self):
        decision = evaluate_b2026_candidate(base(timestamp=datetime(2026, 11, 2, 11, 0, tzinfo=NY)))
        self.assertEqual(decision.reason, 'outside_strategy_window')

    def test_invalid_evidence_types_are_rejected(self):
        with self.assertRaises(TypeError):
            evaluate_b2026_candidate(base(day_conditions_good=1))
        with self.assertRaises(ValueError):
            evaluate_b2026_candidate(base(daily_bias_direction=2))
        with self.assertRaises(ValueError):
            evaluate_b2026_candidate(base(trades_taken_this_window=-1))
        with self.assertRaises(ValueError):
            evaluate_b2026_candidate(base(trades_taken_this_window='1'))


class B2026ReviewManifestTests(unittest.TestCase):
    def snapshots(self):
        return pd.DataFrame([{
            'trading_date': '2026-11-02', 'window': 'ny_am_0930_1100',
            'context_available_at': '2026-11-02T09:30:00-05:00',
            'prev_day_high': 101.0, 'prev_day_low': 90.0, 'prev_day_close': 99.0,
            'prev_day_complete': True, 'prev_week_high': 105.0, 'prev_week_low': 88.0,
            'prev_week_close': 100.0, 'prev_week_complete': True,
            'last_15m_bucket_end': '2026-11-02T09:30:00-05:00',
            'last_15m_open': 99.0, 'last_15m_high': 101.0, 'last_15m_low': 98.0, 'last_15m_close': 100.0,
            'last_60m_bucket_end': '2026-11-02T09:00:00-05:00',
            'last_60m_open': 98.0, 'last_60m_high': 102.0, 'last_60m_low': 97.0, 'last_60m_close': 99.0,
            'last_240m_bucket_end': '2026-11-02T06:00:00-05:00',
            'last_240m_open': 97.0, 'last_240m_high': 103.0, 'last_240m_low': 96.0, 'last_240m_close': 99.0,
        }])

    def test_manifest_keeps_all_strategy_labels_unknown(self):
        manifest = build_candidate_review_manifest(self.snapshots())
        self.assertEqual(len(manifest), 1)
        self.assertEqual(manifest.iloc[0]['prewindow_context_status'], 'complete')
        self.assertEqual(manifest.iloc[0]['review_status'], 'awaiting_manual_annotation')
        self.assertTrue(pd.isna(manifest.iloc[0]['daily_bias_direction']))
        self.assertTrue(pd.isna(manifest.iloc[0]['single_clear_fvg_on_path']))

    def test_manifest_flags_missing_prior_context_without_backfill(self):
        rows = self.snapshots()
        rows['prev_week_complete'] = rows['prev_week_complete'].astype('boolean')
        rows.loc[0, 'prev_week_complete'] = pd.NA
        manifest = build_candidate_review_manifest(rows)
        self.assertEqual(manifest.iloc[0]['prewindow_context_status'], 'incomplete')
        self.assertIn('previous_week_context', manifest.iloc[0]['prewindow_context_missing_fields'])

    def test_manifest_rejects_naive_context_timestamp(self):
        rows = self.snapshots()
        rows.loc[0, 'context_available_at'] = '2026-11-02 09:30:00'
        with self.assertRaises(ValueError):
            build_candidate_review_manifest(rows)

    def test_manifest_rejects_naive_htf_timestamp(self):
        rows = self.snapshots()
        rows.loc[0, 'last_15m_bucket_end'] = '2026-11-02 09:30:00'
        with self.assertRaises(ValueError):
            build_candidate_review_manifest(rows)

    def test_manifest_rejects_future_htf_snapshot(self):
        rows = self.snapshots()
        rows.loc[0, 'last_60m_bucket_end'] = '2026-11-02T09:31:00-05:00'
        with self.assertRaises(ValueError):
            build_candidate_review_manifest(rows)

    def test_manifest_rejects_duplicate_window_rows(self):
        rows = pd.concat([self.snapshots(), self.snapshots()], ignore_index=True)
        with self.assertRaises(ValueError):
            build_candidate_review_manifest(rows)

    def event_matches(self):
        return pd.DataFrame([{
            'trading_date': '2026-11-02', 'level_name': 'prev_day_low',
            'level_price': 90.0, 'sweep_direction': 1,
            'window': 'ny_am_0930_1100',
            'sweep_available_at': '2026-11-02T09:31:00-05:00',
            'ifvg_available_at': '2026-11-02T09:35:00-05:00',
            'ifvg_timeframe_minutes': 1, 'ifvg_created_index': 3,
            'ifvg_inverted_index': 5, 'same_bar_close': False,
            'minutes_after_sweep': 4.0, 'fvg_lower': 95.0, 'fvg_upper': 97.0,
            'inversion_close': 98.0, 'candidate_target_name': 'prev_day_high',
            'candidate_target_price': 105.0, 'candidate_target_distance_points': 7.0,
            'fvg_path_count': 2, 'fvg_path_count_untouched': 1,
            'fvg_path_count_not_fully_filled': 1,
            'exactly_one_untouched_fvg_on_path': True,
            'exactly_one_not_fully_filled_fvg_on_path': True,
        }])

    def test_event_manifest_attaches_context_but_keeps_discretionary_labels_null(self):
        manifest = build_event_review_manifest({1: self.event_matches()}, self.snapshots())
        self.assertEqual(len(manifest), 1)
        row = manifest.iloc[0]
        self.assertTrue(row['structural_sweep_candidate'])
        self.assertTrue(row['strictly_later_ifvg_detected'])
        self.assertTrue(row['candidate_target_is_proxy'])
        self.assertEqual(row['structural_ifvg_direction'], 1)
        self.assertEqual(row['visual_review_priority'], 'priority_1_single_untouched_geometric_zone')
        self.assertTrue(pd.isna(row['daily_bias_direction']))
        self.assertTrue(pd.isna(row['single_clear_fvg_on_path']))
        self.assertEqual(row['prewindow_context_status'], 'complete')

    def htf_frames(self):
        def frame(ends):
            return pd.DataFrame([{
                'trading_date': '2026-11-02',
                'bucket_end': end,
                'timestamp': end,
                'complete': True,
                'open': 100.0, 'high': 102.0, 'low': 99.0, 'close': 101.0,
                'volume': 1000,
            } for end in ends])
        return {
            15: frame(['2026-11-02T09:30:00-05:00', '2026-11-02T09:45:00-05:00']),
            60: frame(['2026-11-02T09:00:00-05:00', '2026-11-02T10:00:00-05:00']),
            240: frame(['2026-11-02T06:00:00-05:00', '2026-11-02T10:00:00-05:00']),
        }

    def test_event_time_htf_context_uses_only_last_completed_bars(self):
        events = pd.DataFrame([{
            'trading_date': '2026-11-02', 'ifvg_available_at': '2026-11-02T09:35:00-05:00'
        }])
        attached = attach_event_time_htf_context(events, self.htf_frames())
        row = attached.iloc[0]
        self.assertEqual(row['event_last_15m_bucket_end'], '2026-11-02T09:30:00-05:00')
        self.assertEqual(row['event_last_60m_bucket_end'], '2026-11-02T09:00:00-05:00')
        self.assertEqual(row['event_last_240m_bucket_end'], '2026-11-02T06:00:00-05:00')
        self.assertEqual(row['event_time_context_status'], 'complete')

    def test_event_time_htf_context_never_uses_future_only_bar(self):
        events = pd.DataFrame([{
            'trading_date': '2026-11-02', 'ifvg_available_at': '2026-11-02T09:35:00-05:00'
        }])
        frames = self.htf_frames()
        frames[15] = frames[15].iloc[[1]].copy()
        attached = attach_event_time_htf_context(events, frames)
        self.assertTrue(pd.isna(attached.iloc[0]['event_last_15m_bucket_end']))
        self.assertEqual(attached.iloc[0]['event_time_context_status'], 'incomplete')

    def test_event_time_htf_context_rejects_naive_bar_timestamp(self):
        events = pd.DataFrame([{
            'trading_date': '2026-11-02', 'ifvg_available_at': '2026-11-02T09:35:00-05:00'
        }])
        frames = self.htf_frames()
        frames[15].loc[0, 'bucket_end'] = '2026-11-02 09:30:00'
        with self.assertRaises(ValueError):
            attach_event_time_htf_context(events, frames)

    def test_event_manifest_attaches_event_time_htf_context(self):
        manifest = build_event_review_manifest(
            {1: self.event_matches()}, self.snapshots(), self.htf_frames())
        row = manifest.iloc[0]
        self.assertEqual(row['event_time_context_status'], 'complete')
        self.assertEqual(row['event_last_15m_bucket_end'], '2026-11-02T09:30:00-05:00')
        self.assertTrue(pd.isna(row['daily_bias_direction']))

    def test_event_manifest_rejects_same_bar_ambiguity(self):
        matches = self.event_matches()
        matches.loc[0, 'same_bar_close'] = True
        with self.assertRaises(ValueError):
            build_event_review_manifest({1: matches}, self.snapshots())

    def test_event_manifest_rejects_ifvg_not_strictly_after_sweep(self):
        matches = self.event_matches()
        matches.loc[0, 'ifvg_available_at'] = matches.loc[0, 'sweep_available_at']
        with self.assertRaises(ValueError):
            build_event_review_manifest({1: matches}, self.snapshots())

    def test_event_manifest_rejects_inconsistent_elapsed_minutes(self):
        matches = self.event_matches()
        matches.loc[0, 'minutes_after_sweep'] = 3.0
        with self.assertRaises(ValueError):
            build_event_review_manifest({1: matches}, self.snapshots())

    def test_event_manifest_rejects_target_on_wrong_side(self):
        matches = self.event_matches()
        matches.loc[0, 'candidate_target_price'] = 97.0
        with self.assertRaises(ValueError):
            build_event_review_manifest({1: matches}, self.snapshots())

    def test_event_manifest_rejects_sweep_before_context_snapshot(self):
        matches = self.event_matches()
        matches.loc[0, 'sweep_available_at'] = '2026-11-02T09:29:00-05:00'
        matches.loc[0, 'ifvg_available_at'] = '2026-11-02T09:35:00-05:00'
        matches.loc[0, 'minutes_after_sweep'] = 6.0
        with self.assertRaises(ValueError):
            build_event_review_manifest({1: matches}, self.snapshots())

    def test_post_event_path_metrics_start_after_ifvg_availability(self):
        events = pd.DataFrame([{
            'event_id': 'e1', 'trading_date': '2026-11-02',
            'window': 'ny_am_0930_1100',
            'ifvg_available_at': '2026-11-02T09:35:00-05:00',
            'structural_ifvg_direction': 1, 'inversion_close': 100.0,
            'candidate_target_price': 105.0,
        }])
        bars = pd.DataFrame([
            {'trading_date': '2026-11-02', 'timestamp_local': '2026-11-02T09:34:00-05:00',
             'window': 'ny_am_0930_1100', 'high': 120.0, 'low': 80.0, 'close': 99.0},
            {'trading_date': '2026-11-02', 'timestamp_local': '2026-11-02T09:35:00-05:00',
             'window': 'ny_am_0930_1100', 'high': 103.0, 'low': 98.0, 'close': 102.0},
            {'trading_date': '2026-11-02', 'timestamp_local': '2026-11-02T09:36:00-05:00',
             'window': 'ny_am_0930_1100', 'high': 106.0, 'low': 97.0, 'close': 104.0},
        ])
        result = add_post_event_path_metrics(events, bars).iloc[0]
        self.assertEqual(result['post_event_bar_count'], 2)
        self.assertEqual(result['max_favorable_excursion_points'], 6.0)
        self.assertEqual(result['max_adverse_excursion_points'], 3.0)
        self.assertTrue(result['target_proxy_touched'])
        self.assertEqual(result['path_metric_caveat'], 'not_a_trade_no_stop_no_fills_no_costs')

    def test_post_event_path_metrics_support_short_direction(self):
        events = pd.DataFrame([{
            'event_id': 'e2', 'trading_date': '2026-11-02',
            'window': 'ny_am_0930_1100',
            'ifvg_available_at': '2026-11-02T09:35:00-05:00',
            'structural_ifvg_direction': -1, 'inversion_close': 100.0,
            'candidate_target_price': 95.0,
        }])
        bars = pd.DataFrame([
            {'trading_date': '2026-11-02', 'timestamp_local': '2026-11-02T09:35:00-05:00',
             'window': 'ny_am_0930_1100', 'high': 102.0, 'low': 97.0, 'close': 98.0},
            {'trading_date': '2026-11-02', 'timestamp_local': '2026-11-02T09:36:00-05:00',
             'window': 'ny_am_0930_1100', 'high': 103.0, 'low': 94.0, 'close': 96.0},
        ])
        result = add_post_event_path_metrics(events, bars).iloc[0]
        self.assertEqual(result['max_favorable_excursion_points'], 6.0)
        self.assertEqual(result['max_adverse_excursion_points'], 3.0)
        self.assertTrue(result['target_proxy_touched'])

    def test_post_event_path_summary_is_not_win_rate_or_pnl(self):
        events = pd.DataFrame([{
            'post_event_path_status': 'measured_to_window_close',
            'target_proxy_touched': True,
            'max_favorable_excursion_points': 5.0,
            'max_adverse_excursion_points': 2.0,
        }])
        summary = summarize_post_event_paths(events)
        self.assertEqual(summary['status'], 'descriptive_price_path_only_not_backtest')
        self.assertIn('target_proxy_touch_fraction_not_win_rate', summary)
        self.assertNotIn('win_rate', summary)
        self.assertNotIn('pnl', summary)

    def test_post_event_path_metrics_reject_naive_timestamps(self):
        events = pd.DataFrame([{
            'event_id': 'e3', 'trading_date': '2026-11-02',
            'window': 'ny_am_0930_1100', 'ifvg_available_at': '2026-11-02 09:35:00',
            'structural_ifvg_direction': 1, 'inversion_close': 100.0,
            'candidate_target_price': 105.0,
        }])
        bars = pd.DataFrame([{
            'trading_date': '2026-11-02', 'timestamp_local': '2026-11-02T09:35:00-05:00',
            'window': 'ny_am_0930_1100', 'high': 101.0, 'low': 99.0, 'close': 100.0,
        }])
        with self.assertRaises(ValueError):
            add_post_event_path_metrics(events, bars)

    def test_event_manifest_summary_never_counts_trades(self):
        manifest = build_event_review_manifest({1: self.event_matches()}, self.snapshots())
        summary = summarize_event_manifest(manifest)
        self.assertEqual(summary['rows'], 1)
        self.assertEqual(summary['automated_trade_signals'], 0)

    def test_manifest_summary_is_not_a_backtest(self):
        summary = summarize_candidate_manifest(build_candidate_review_manifest(self.snapshots()))
        self.assertEqual(summary['status'], 'review_manifest_only_no_signals_or_backtest')
        self.assertEqual(summary['automated_trade_signals'], 0)


if __name__ == '__main__':
    unittest.main()
