import unittest
import pandas as pd
from fede_b2026_target_horizon_diagnostics import summarize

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

    def test_empty_frame_returns_empty_summary(self):
        frame = pd.DataFrame(columns=['target_proxy_type','event_id','target_proxy_distance_points','touch_5m','touch_15m','touch_30m','touch_window_close'])
        self.assertTrue(summarize(frame).empty)

if __name__ == '__main__':
    unittest.main()
