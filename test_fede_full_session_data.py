import unittest
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo
from fede_full_session_data import aggregate_session, expected_session_minutes, session_open_for, session_offset, trading_date_for

NY = ZoneInfo('America/New_York')


def bar(ts, o, h, l, c, v=1, day=date(2026, 11, 10)):
    return {'timestamp': ts, 'trading_date': day, 'open': o, 'high': h, 'low': l, 'close': c, 'volume': v}


class FullSessionDataTests(unittest.TestCase):
    def test_1800_et_belongs_to_next_trading_date(self):
        ts = datetime(2026, 11, 9, 18, 0, tzinfo=NY)
        self.assertEqual(trading_date_for(ts), date(2026, 11, 10))

    def test_1659_et_belongs_to_current_trading_date(self):
        ts = datetime(2026, 11, 10, 16, 59, tzinfo=NY)
        self.assertEqual(trading_date_for(ts), date(2026, 11, 10))

    def test_maintenance_window_is_excluded(self):
        self.assertIsNone(trading_date_for(datetime(2026, 11, 10, 17, 0, tzinfo=NY)))
        self.assertIsNone(trading_date_for(datetime(2026, 11, 10, 17, 59, tzinfo=NY)))

    def test_naive_timestamp_is_rejected(self):
        with self.assertRaises(ValueError):
            trading_date_for(datetime(2026, 11, 10, 18, 0))

    def test_session_open_is_previous_calendar_day_1800(self):
        self.assertEqual(session_open_for(date(2026, 11, 10)), datetime(2026, 11, 9, 18, 0, tzinfo=NY))

    def test_session_offset_first_and_last_minutes(self):
        day = date(2026, 11, 10)
        self.assertEqual(session_offset(datetime(2026, 11, 9, 18, 0, tzinfo=NY), day), 0)
        self.assertEqual(session_offset(datetime(2026, 11, 10, 16, 59, tzinfo=NY), day), 1379)

    def test_cross_symbol_median_identifies_short_session_with_one_missing_bar(self):
        self.assertEqual(expected_session_minutes([1140, 1139, 1140]), 1140)

    def test_cross_symbol_median_keeps_one_missing_bar_as_full_session(self):
        self.assertEqual(expected_session_minutes([1379, 1380, 1380]), 1380)

    def test_4h_buckets_have_3h_final_bar_in_23h_session(self):
        day = date(2026, 11, 10)
        start = session_open_for(day)
        bars = [bar(start.replace() + __import__('datetime').timedelta(minutes=i), 100+i, 101+i, 99+i, 100.5+i, day=day) for i in range(1380)]
        result = aggregate_session(bars, 240, 1380)
        self.assertEqual(len(result), 6)
        self.assertEqual([x['expected_bar_count'] for x in result], [240, 240, 240, 240, 240, 180])
        self.assertTrue(all(x['complete'] for x in result))

    def test_missing_minute_marks_aggregate_incomplete(self):
        day = date(2026, 11, 10)
        start = session_open_for(day)
        bars = [bar(start + __import__('datetime').timedelta(minutes=i), 100, 101, 99, 100, day=day) for i in range(60) if i != 17]
        result = aggregate_session(bars, 60, 1380)
        self.assertFalse(result[0]['complete'])
        self.assertEqual(result[0]['bar_count'], 59)
        self.assertEqual(result[0]['expected_bar_count'], 60)

    def test_ohlcv_aggregation_preserves_volume_and_extremes(self):
        day = date(2026, 11, 10)
        start = session_open_for(day)
        bars = [bar(start + __import__('datetime').timedelta(minutes=i), 100+i, 105+i, 95+i, 101+i, v=i+1, day=day) for i in range(5)]
        result = aggregate_session(bars, 5, 5)[0]
        self.assertEqual(result['open'], 100)
        self.assertEqual(result['close'], 105)
        self.assertEqual(result['high'], 109)
        self.assertEqual(result['low'], 95)
        self.assertEqual(result['volume'], 15)


if __name__ == '__main__':
    unittest.main()
