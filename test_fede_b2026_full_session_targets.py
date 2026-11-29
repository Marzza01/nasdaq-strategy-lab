import unittest
import pandas as pd
from fede_b2026_full_session_targets import candidate_levels


def fixture():
    times = pd.date_range('2026-11-02 07:30', '2026-11-02 11:00', freq='min', tz='America/New_York')
    bars = pd.DataFrame({'timestamp_local': times, '_utc': times.tz_convert('UTC'),
        'trading_date': ['2026-11-02'] * len(times), 'open': [99.5] * len(times),
        'high': [100.0] * len(times), 'low': [99.0] * len(times),
        'close': [99.5] * len(times), 'volume': [100] * len(times)})
    event = pd.Series({'event_id':'fixture','trading_date':'2026-11-02',
        'window':'ny_am_0930_1100','ifvg_available_at':'2026-11-02T09:40:00-05:00',
        'structural_ifvg_direction':1,'inversion_close':100.0,
        'prev_day_high':105.0,'prev_day_low':95.0,'prev_day_complete':True,
        'prev_week_high':106.0,'prev_week_low':94.0,'prev_week_complete':True})
    return event, bars


class FullSessionTargetTests(unittest.TestCase):
    def test_unswept_prior_day_and_week_highs_are_eligible(self):
        event, bars = fixture()
        levels, pre, post = candidate_levels(event, bars)
        kinds = {x['target_proxy_type'] for x in levels}
        self.assertIn('prev_day_high', kinds)
        self.assertIn('prev_week_high', kinds)
        self.assertGreater(len(pre), 0)
        self.assertGreater(len(post), 0)

    def test_prior_high_swept_before_ifvg_is_excluded(self):
        event, bars = fixture()
        ix = bars.index[bars.timestamp_local == pd.Timestamp('2026-11-02 09:35', tz='America/New_York')][0]
        bars.loc[ix, 'high'] = 105.0
        levels, _, _ = candidate_levels(event, bars)
        kinds = {x['target_proxy_type'] for x in levels}
        self.assertNotIn('prev_day_high', kinds)

    def test_future_bars_do_not_change_pre_event_target_candidates(self):
        event, bars = fixture()
        before, _, _ = candidate_levels(event, bars)
        changed = bars.copy()
        changed.loc[changed._utc >= pd.Timestamp(event.ifvg_available_at).tz_convert('UTC'), 'high'] = 50000
        after, _, _ = candidate_levels(event, changed)
        self.assertEqual(before, after)

    def test_naive_timestamp_rejected(self):
        event, bars = fixture()
        event['ifvg_available_at'] = '2026-11-02 09:10:00'
        with self.assertRaises(ValueError):
            candidate_levels(event, bars)


if __name__ == '__main__':
    unittest.main()
