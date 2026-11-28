import unittest
from datetime import date, datetime
import pandas as pd
from zoneinfo import ZoneInfo
from fede_context_features import build_daily_context, build_htf_snapshots, session_window_name

NY = ZoneInfo('America/New_York')


class FedeContextFeatureTests(unittest.TestCase):
    def daily(self):
        return pd.DataFrame([
            {'trading_date': '2026-11-02', 'open': 100, 'high': 110, 'low': 90, 'close': 105, 'volume': 10, 'complete': True},
            {'trading_date': '2026-11-03', 'open': 105, 'high': 115, 'low': 100, 'close': 110, 'volume': 11, 'complete': True},
            {'trading_date': '2026-11-09', 'open': 110, 'high': 120, 'low': 105, 'close': 115, 'volume': 12, 'complete': True},
        ])

    def test_window_boundaries_match_2026_source(self):
        self.assertEqual(session_window_name(8*60), 'asia_0800_0930')
        self.assertEqual(session_window_name(9*60+29), 'asia_0800_0930')
        self.assertEqual(session_window_name(9*60+30), 'ny_am_0930_1100')
        self.assertEqual(session_window_name(10*60+59), 'ny_am_0930_1100')
        self.assertIsNone(session_window_name(11*60))

    def test_previous_day_levels_are_lagged(self):
        out = build_daily_context(self.daily())
        self.assertTrue(pd.isna(out.iloc[0]['prev_day_close']))
        self.assertEqual(out.iloc[1]['prev_day_high'], 110)
        self.assertEqual(out.iloc[1]['prev_day_low'], 90)
        self.assertEqual(out.iloc[1]['prev_day_close'], 105)

    def test_previous_day_features_do_not_use_current_day_values(self):
        a = self.daily()
        out_a = build_daily_context(a)
        a.loc[2, ['high', 'low', 'close']] = [999, 1, 500]
        out_b = build_daily_context(a)
        self.assertEqual(out_a.loc[2, 'prev_day_high'], out_b.loc[2, 'prev_day_high'])
        self.assertEqual(out_a.loc[2, 'prev_day_close'], out_b.loc[2, 'prev_day_close'])

    def test_previous_week_levels_only_use_completed_prior_week(self):
        out = build_daily_context(self.daily())
        self.assertTrue(pd.isna(out.iloc[0]['prev_week_close']))
        self.assertEqual(out.iloc[2]['prev_week_high'], 115)
        self.assertEqual(out.iloc[2]['prev_week_low'], 90)
        self.assertEqual(out.iloc[2]['prev_week_close'], 110)

    def test_htf_snapshot_uses_only_completed_bars_before_cutoff(self):
        daily = build_daily_context(self.daily().iloc[:1])
        bars = pd.DataFrame([
            {'trading_date': '2026-11-02', 'timestamp': '2026-11-01T22:00:00-04:00', 'bucket_end': '2026-11-02T02:00:00-04:00', 'open': 100, 'high': 105, 'low': 95, 'close': 104, 'volume': 10, 'complete': True},
            {'trading_date': '2026-11-02', 'timestamp': '2026-11-02T02:00:00-04:00', 'bucket_end': '2026-11-02T06:00:00-04:00', 'open': 104, 'high': 110, 'low': 100, 'close': 109, 'volume': 20, 'complete': True},
            {'trading_date': '2026-11-02', 'timestamp': '2026-11-02T06:00:00-04:00', 'bucket_end': '2026-11-02T10:00:00-04:00', 'open': 109, 'high': 115, 'low': 108, 'close': 114, 'volume': 30, 'complete': True},
        ])
        snap = build_htf_snapshots(daily, {240: bars})
        asia = snap[snap['window'] == 'asia_0800_0930'].iloc[0]
        self.assertEqual(asia['last_240m_close'], 109)
        self.assertEqual(asia['last_240m_bucket_end'], '2026-11-02T06:00:00-04:00')

    def test_htf_snapshot_skips_incomplete_latest_bar(self):
        daily = build_daily_context(self.daily().iloc[:1])
        bars = pd.DataFrame([
            {'trading_date': '2026-11-02', 'timestamp': '2026-11-02T02:00:00-04:00', 'bucket_end': '2026-11-02T06:00:00-04:00', 'open': 104, 'high': 110, 'low': 100, 'close': 109, 'volume': 20, 'complete': True},
            {'trading_date': '2026-11-02', 'timestamp': '2026-11-02T06:00:00-04:00', 'bucket_end': '2026-11-02T10:00:00-04:00', 'open': 109, 'high': 115, 'low': 108, 'close': 114, 'volume': 30, 'complete': False},
        ])
        snap = build_htf_snapshots(daily, {240: bars})
        ny = snap[snap['window'] == 'ny_am_0930_1100'].iloc[0]
        self.assertEqual(ny['last_240m_close'], 109)


if __name__ == '__main__':
    unittest.main()
