import unittest
import pandas as pd
from fede_liquidity_events import scan_level_events, build_event_log


def bars(rows):
    return pd.DataFrame([
        {'trading_date': '2026-11-10', 'timestamp_local': pd.Timestamp(ts),
         'open': o, 'high': h, 'low': l, 'close': c}
        for ts, o, h, l, c in rows
    ])


class FedeLiquidityEventTests(unittest.TestCase):
    def test_high_level_sweep_candidate_reclaims_same_bar(self):
        frame = bars([('2026-11-10T09:30:00-05:00', 99, 102, 98, 99)])
        events = scan_level_events(frame, 'prev_day_high', 100)
        self.assertEqual([x['event_type'] for x in events], ['touch', 'penetration', 'reclaim_candidate'])
        self.assertTrue(events[-1]['same_bar_as_penetration'])

    def test_high_level_breakout_close_is_not_reclaim(self):
        frame = bars([('2026-11-10T09:30:00-05:00', 99, 102, 98, 101)])
        events = scan_level_events(frame, 'prev_day_high', 100)
        self.assertEqual([x['event_type'] for x in events], ['touch', 'penetration', 'close_outside_level'])

    def test_low_level_sweep_candidate_reclaims_same_bar(self):
        frame = bars([('2026-11-10T09:30:00-05:00', 101, 102, 98, 101)])
        events = scan_level_events(frame, 'prev_day_low', 100)
        self.assertEqual([x['event_type'] for x in events], ['touch', 'penetration', 'reclaim_candidate'])

    def test_touch_without_penetration_is_not_a_sweep_candidate(self):
        frame = bars([('2026-11-10T09:30:00-05:00', 99, 100, 98, 99.5)])
        events = scan_level_events(frame, 'prev_day_high', 100)
        self.assertEqual([x['event_type'] for x in events], ['touch'])

    def test_bar_staying_beyond_level_without_crossing_is_not_new_penetration(self):
        frame = bars([('2026-11-10T09:30:00-05:00', 101, 103, 101, 102)])
        events = scan_level_events(frame, 'prev_day_high', 100)
        self.assertEqual(events, [])

    def test_reclaim_after_later_bar_is_causal(self):
        frame = bars([
            ('2026-11-10T09:30:00-05:00', 99, 102, 98, 101),
            ('2026-11-10T09:31:00-05:00', 101, 102, 99, 99),
        ])
        events = scan_level_events(frame, 'prev_day_high', 100)
        self.assertEqual(events[-1]['event_type'], 'reclaim_candidate')
        self.assertEqual(events[-1]['bar_index'], 1)
        self.assertEqual(events[-1]['bars_since_penetration'], 1)

    def test_duplicate_bar_starts_rejected(self):
        timestamp = '2026-11-10T09:30:00-05:00'
        for side, rows in (
            ('high', [(99, 102, 98, 101), (101, 102, 98, 99)]),
            ('low', [(101, 102, 98, 99), (99, 102, 98, 101)]),
        ):
            frame = bars([(timestamp, *row) for row in rows])
            for candidate in (frame, frame.iloc[::-1], pd.concat([frame.iloc[:1], frame.iloc[:1]])):
                with self.subTest(side=side):
                    with self.assertRaisesRegex(ValueError, 'duplicate bar starts'):
                        scan_level_events(candidate, 'prev_day_' + side, 100)

    def test_future_bar_does_not_change_prefix_events(self):
        frame = bars([
            ('2026-11-10T09:30:00-05:00', 99, 102, 98, 101),
            ('2026-11-10T09:31:00-05:00', 101, 102, 99, 99),
            ('2026-11-10T09:32:00-05:00', 99, 100, 98, 99),
        ])
        full = scan_level_events(frame, 'prev_day_high', 100)
        prefix = scan_level_events(frame.iloc[:2], 'prev_day_high', 100)
        self.assertEqual(prefix, [x for x in full if x['bar_index'] < 2])

    def test_event_log_uses_available_at_and_keeps_causal_window(self):
        mnq = bars([('2026-11-10T09:29:00-05:00', 99, 102, 98, 99)])
        mnq['trading_date'] = '2026-11-10'
        context = pd.DataFrame([{
            'trading_date': '2026-11-10', 'prev_day_high': 100.0,
            'prev_day_low': 90.0, 'prev_week_high': 110.0, 'prev_week_low': 80.0,
        }])
        events = build_event_log(mnq, context)
        self.assertFalse(events.empty)
        self.assertTrue((events['available_at_et'] == '2026-11-10T09:30:00-05:00').all())
        self.assertTrue((events['window'] == 'ny_am_0930_1100').all())

    def test_event_log_preserves_prior_day_and_week_reference_levels(self):
        mnq = bars([('2026-11-10T09:30:00-05:00', 99, 102, 98, 99)])
        mnq['trading_date'] = '2026-11-10'
        context = pd.DataFrame([{
            'trading_date': '2026-11-10', 'prev_day_high': 100.0,
            'prev_day_low': 90.0, 'prev_week_high': 110.0, 'prev_week_low': 80.0,
        }])
        events = build_event_log(mnq, context)
        reclaim = events.loc[events['event_type'] == 'reclaim_candidate'].iloc[0]
        self.assertEqual(reclaim['prev_day_low'], 90.0)
        self.assertEqual(reclaim['prev_week_low'], 80.0)
        self.assertEqual(reclaim['prev_day_high'], 100.0)
        self.assertEqual(reclaim['prev_week_high'], 110.0)

    def test_level_price_none_is_ignored(self):
        frame = bars([('2026-11-10T09:30:00-05:00', 99, 102, 98, 99)])
        self.assertEqual(scan_level_events(frame, 'prev_day_high', None), [])

    def test_unknown_level_name_is_rejected(self):
        frame = bars([('2026-11-10T09:30:00-05:00', 99, 102, 98, 99)])
        with self.assertRaises(ValueError):
            scan_level_events(frame, 'unknown', 100)


if __name__ == '__main__':
    unittest.main()
