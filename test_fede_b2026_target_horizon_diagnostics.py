import unittest
import pandas as pd
from fede_b2026_target_horizon_diagnostics import summarize, build_diagnostics

class HorizonDiagnosticTests(unittest.TestCase):
    def test_summary_counts_candidate_levels_not_trades(self):
        frame = pd.DataFrame([
            {'event_id':'a','target_proxy_type':'pivot','target_proxy_distance_points':10,'touch_5m':True,'touch_15m':True,'touch_30m':True,'touch_window_close':True},
            {'event_id':'a','target_proxy_type':'pivot','target_proxy_distance_points':20,'touch_5m':False,'touch_15m':True,'touch_30m':True,'touch_window_close':True},
            {'event_id':'b','target_proxy_type':'PDH','target_proxy_distance_points':30,'touch_5m':False,'touch_15m':False,'touch_30m':False,'touch_window_close':False},
        ])
        result = summarize(frame).set_index('target_type')
        self.assertEqual(result.loc['pivot','candidate_levels'],2)
        self.assertEqual(result.loc['pivot','unique_events'],1)
        self.assertEqual(result.loc['pivot','touches_5m'],1)
        self.assertAlmostEqual(result.loc['pivot','event_touch_fraction_15m_not_win_rate'],1.0)


    def test_first_touch_reports_one_minute_interval(self):
        times = pd.date_range('2026-11-02 07:30', '2026-11-02 11:00', freq='min', tz='America/New_York')
        bars = pd.DataFrame({'timestamp_local': times, '_utc': times.tz_convert('UTC'),
            'trading_date': ['2026-11-02'] * len(times), 'window': ['ny_am_0930_1100'] * len(times),
            'open': [99.5] * len(times), 'high': [100.0] * len(times), 'low': [99.0] * len(times),
            'close': [99.5] * len(times), 'volume': [100] * len(times)})
        ix = bars.index[bars.timestamp_local == pd.Timestamp('2026-11-02 09:40', tz='America/New_York')][0]
        bars.loc[ix, 'high'] = 105.0
        event = pd.Series({'event_id':'touch-interval','trading_date':'2026-11-02',
            'window':'ny_am_0930_1100','ifvg_available_at':'2026-11-02T09:40:00-05:00',
            'structural_ifvg_direction':1,'inversion_close':100.0,
            'prev_day_high':105.0,'prev_day_low':95.0,'prev_day_complete':True,
            'prev_week_high':106.0,'prev_week_low':94.0,'prev_week_complete':True})
        result = build_diagnostics(pd.DataFrame([event]), bars)
        row = result[result.target_proxy_price == 105.0].iloc[0]
        self.assertTrue(bool(row['touch_5m']))
        self.assertEqual(row['minutes_to_touch_5m'], 0.0)
        self.assertEqual(row['minutes_to_touch_5m_upper_bound_exclusive'], 1.0)
        self.assertEqual(row['first_touch_bar_start_5m'], '2026-11-02T09:40:00-05:00')
        self.assertEqual(row['first_touch_bar_end_5m'], '2026-11-02T09:41:00-05:00')

    def test_empty_frame_returns_empty_summary(self):
        frame = pd.DataFrame(columns=['target_proxy_type','event_id','target_proxy_distance_points','touch_5m','touch_15m','touch_30m','touch_window_close'])
        self.assertTrue(summarize(frame).empty)

if __name__ == '__main__':
    unittest.main()
