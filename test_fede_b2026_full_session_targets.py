import unittest
import pandas as pd
from fede_b2026_full_session_targets import candidate_levels, touch_latency_interval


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


    def test_decision_only_does_not_require_future_bars(self):
        event, bars = fixture()
        cutoff = pd.Timestamp(event.ifvg_available_at).tz_convert("UTC")
        before, _, _ = candidate_levels(event, bars)
        actual, _, post = candidate_levels(event, bars[bars._utc < cutoff], decision_only=True)
        self.assertEqual(before, actual)
        self.assertTrue(post.empty)
        self.assertTrue(actual)

    def test_explicit_pivot_width_preserves_default(self):
        event, bars = fixture()
        self.assertEqual(candidate_levels(event, bars)[0],
                         candidate_levels(event, bars, pivot_width=2)[0])
        with self.assertRaises(ValueError):
            candidate_levels(event, bars, pivot_width=0)

    def test_first_touch_is_reported_as_one_minute_interval_not_exact_zero(self):
        lower, upper = touch_latency_interval('2026-11-02T09:40:00-05:00',
                                              '2026-11-02T09:40:00-05:00', bar_minutes=1)
        self.assertEqual(lower, 0.0)
        self.assertEqual(upper, 1.0)

    def test_touch_interval_reports_upper_exclusive_bound(self):
        lower, upper = touch_latency_interval('2026-11-02T09:40:00-05:00',
                                              '2026-11-02T09:42:00-05:00', bar_minutes=1)
        self.assertEqual(lower, 2.0)
        self.assertEqual(upper, 3.0)

    def test_touch_interval_rejects_bar_before_signal(self):
        with self.assertRaisesRegex(ValueError, 'before event availability'):
            touch_latency_interval('2026-11-02T09:40:00-05:00',
                                   '2026-11-02T09:39:00-05:00', bar_minutes=1)

    def test_naive_timestamp_rejected(self):
        event, bars = fixture()
        event['ifvg_available_at'] = '2026-11-02 09:10:00'
        with self.assertRaises(ValueError):
            candidate_levels(event, bars)


if __name__ == '__main__':
    unittest.main()
