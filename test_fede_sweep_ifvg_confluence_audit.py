import unittest
import pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo
from fede_sweep_ifvg_confluence_audit import match_sweeps_to_ifvg, same_bar_ambiguous_pairs, audit_fvg_path

NY = ZoneInfo('America/New_York')


def sweep(level_side='high', window='ny_am_0930_1100', at='2026-11-10T09:45:00-05:00'):
    return pd.DataFrame([{'event_type': 'reclaim_candidate', 'trading_date': '2026-11-10',
                          'level_side': level_side, 'level_name': 'prev_day_high' if level_side == 'high' else 'prev_day_low',
                          'level_price': 100.0, 'window': window, 'available_at_et': at,
                           'prev_day_high': 110.0, 'prev_day_low': 90.0,
                           'prev_week_high': 120.0, 'prev_week_low': 80.0}])


def ifvg(direction=-1, at='2026-11-10T09:45:00-05:00', window='ny_am_0930_1100', day='2026-11-10', tf=1):
    return {'trading_date': day, 'timeframe': tf, 'created_index': 2, 'inverted_index': 4,
            'direction': direction, 'available_at': pd.Timestamp(at).to_pydatetime(),
            'window': window, 'fvg_lower': 99.0, 'fvg_upper': 100.0,
            'inversion_close': 98.0 if direction == -1 else 102.0}


class FedeSweepIfvgMatchingTests(unittest.TestCase):
    def test_matches_same_direction_same_window_and_time(self):
        matches = match_sweeps_to_ifvg(sweep(), [ifvg()])
        self.assertEqual(len(matches), 0)
        self.assertEqual(same_bar_ambiguous_pairs(sweep(), [ifvg()]), 1)

    def test_does_not_match_ifvg_before_sweep(self):
        matches = match_sweeps_to_ifvg(sweep(at='2026-11-10T09:46:00-05:00'), [ifvg(at='2026-11-10T09:45:00-05:00')])
        self.assertEqual(matches, [])

    def test_does_not_match_opposite_direction(self):
        self.assertEqual(match_sweeps_to_ifvg(sweep(), [ifvg(direction=1)]), [])

    def test_does_not_match_different_window_or_date(self):
        self.assertEqual(match_sweeps_to_ifvg(sweep(), [ifvg(window='asia_0800_0930')]), [])
        self.assertEqual(match_sweeps_to_ifvg(sweep(), [ifvg(day='2026-11-11')]), [])

    def test_chooses_first_eligible_ifvg_after_sweep(self):
        later = ifvg(at='2026-11-10T09:50:00-05:00', tf=5)
        earlier = ifvg(at='2026-11-10T09:47:00-05:00', tf=1)
        match = match_sweeps_to_ifvg(sweep(at='2026-11-10T09:46:00-05:00'), [later, earlier])[0]
        self.assertEqual(match['ifvg_timeframe_minutes'], 1)
        self.assertEqual(match['minutes_after_sweep'], 1)
        self.assertEqual(match['candidate_target_name'], 'prev_day_low')
        self.assertEqual(match['candidate_target_price'], 90.0)

    def test_same_ifvg_cannot_be_reused_for_two_sweep_levels(self):
        two_sweeps = pd.concat([
            sweep(),
            sweep().assign(level_name='prev_week_high'),
        ], ignore_index=True)
        event = ifvg(at='2026-11-10T09:46:00-05:00')
        matches = match_sweeps_to_ifvg(two_sweeps, [event])
        self.assertEqual(len(matches), 1)

    def test_strictly_later_ifvg_is_required(self):
        self.assertEqual(
            match_sweeps_to_ifvg(sweep(), [ifvg(at='2026-11-10T09:45:00-05:00')]),
            [],
        )

    def test_long_sweep_selects_nearest_prior_high_above_inversion(self):
        low_sweep = sweep(level_side='low')
        event = ifvg(direction=1, at='2026-11-10T09:46:00-05:00')
        match = match_sweeps_to_ifvg(low_sweep, [event])[0]
        self.assertEqual(match['candidate_target_name'], 'prev_day_high')
        self.assertEqual(match['candidate_target_price'], 110.0)

    def test_path_audit_counts_only_fvgs_created_by_asof_index(self):
        match = {
            'trading_date': '2026-11-10', 'ifvg_inverted_index': 4,
            'inversion_close': 98.0, 'candidate_target_price': 105.0,
        }
        frame = pd.DataFrame([
            {'trading_date': '2026-11-10', 'timestamp': pd.Timestamp('2026-11-10T09:30:00-05:00'), 'open': 100, 'high': 101, 'low': 99, 'close': 100},
            {'trading_date': '2026-11-10', 'timestamp': pd.Timestamp('2026-11-10T09:31:00-05:00'), 'open': 100, 'high': 101, 'low': 99, 'close': 100},
            {'trading_date': '2026-11-10', 'timestamp': pd.Timestamp('2026-11-10T09:32:00-05:00'), 'open': 100, 'high': 101, 'low': 99, 'close': 100},
            {'trading_date': '2026-11-10', 'timestamp': pd.Timestamp('2026-11-10T09:33:00-05:00'), 'open': 100, 'high': 101, 'low': 99, 'close': 100},
            {'trading_date': '2026-11-10', 'timestamp': pd.Timestamp('2026-11-10T09:34:00-05:00'), 'open': 100, 'high': 101, 'low': 99, 'close': 100},
            {'trading_date': '2026-11-10', 'timestamp': pd.Timestamp('2026-11-10T09:35:00-05:00'), 'open': 103, 'high': 106, 'low': 103, 'close': 105},
        ])
        audited = audit_fvg_path([match], frame, 1, 'timestamp')[0]
        self.assertEqual(audited['fvg_path_count'], 0)
        self.assertFalse(audited['exactly_one_fvg_on_path'])
        match['ifvg_inverted_index'] = 5
        audited_later = audit_fvg_path([match], frame, 1, 'timestamp')[0]
        self.assertEqual(audited_later['fvg_path_count'], 1)
        self.assertTrue(audited_later['exactly_one_fvg_on_path'])

    def test_empty_inputs_return_no_matches(self):
        self.assertEqual(match_sweeps_to_ifvg(pd.DataFrame(), [ifvg()]), [])
        self.assertEqual(match_sweeps_to_ifvg(sweep(), []), [])


if __name__ == '__main__':
    unittest.main()
