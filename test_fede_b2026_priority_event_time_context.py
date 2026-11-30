import unittest
import pandas as pd

from fede_b2026_priority_event_time_context import (
    as_utc, numeric_match, select_latest_completed_bar
)


def bar(start, end, last, complete=True, close=100):
    return {
        "timestamp": start,
        "bucket_end": end,
        "actual_last_timestamp": last,
        "open": 99,
        "high": 101,
        "low": 98,
        "close": close,
        "volume": 1000,
        "bar_count": 15,
        "expected_bar_count": 15,
        "complete": complete,
    }


class EventTimeContextTests(unittest.TestCase):
    def test_selects_last_fully_completed_bar_before_event(self):
        frame = pd.DataFrame([
            bar("2026-09-25T01:00:00-04:00", "2026-09-25T01:15:00-04:00",
                "2026-09-25T01:14:00-04:00"),
            bar("2026-09-25T01:15:00-04:00", "2026-09-25T01:30:00-04:00",
                "2026-09-25T01:29:00-04:00", close=105),
            bar("2026-09-25T01:30:00-04:00", "2026-09-25T01:45:00-04:00",
                "2026-09-25T01:44:00-04:00", close=110),
        ])
        result = select_latest_completed_bar(frame, "2026-09-25T01:32:00-04:00")
        self.assertEqual(result["close"], 105)
        self.assertEqual(result["bucket_end"], "2026-09-25T01:30:00-04:00")
        self.assertEqual(result["age_minutes_at_event"], 2.0)

    def test_excludes_incomplete_bar_even_if_bucket_end_is_before_event(self):
        frame = pd.DataFrame([
            bar("2026-09-25T01:00:00-04:00", "2026-09-25T01:15:00-04:00",
                "2026-09-25T01:14:00-04:00", complete=True, close=101),
            bar("2026-09-25T01:15:00-04:00", "2026-09-25T01:30:00-04:00",
                "2026-09-25T01:29:00-04:00", complete=False, close=110),
        ])
        result = select_latest_completed_bar(frame, "2026-09-25T01:32:00-04:00")
        self.assertEqual(result["close"], 101)

    def test_excludes_bar_ending_after_event(self):
        frame = pd.DataFrame([
            bar("2026-09-25T01:00:00-04:00", "2026-09-25T02:00:00-04:00",
                "2026-09-25T01:59:00-04:00", close=111),
        ])
        self.assertIsNone(select_latest_completed_bar(frame, "2026-09-25T01:32:00-04:00"))

    def test_excludes_bar_with_constituent_timestamp_at_event(self):
        frame = pd.DataFrame([
            bar("2026-09-25T01:00:00-04:00", "2026-09-25T01:32:00-04:00",
                "2026-09-25T01:32:00-04:00", close=111),
        ])
        self.assertIsNone(select_latest_completed_bar(frame, "2026-09-25T01:32:00-04:00"))

    def test_can_use_prior_trading_date_bar_for_overnight_event(self):
        frame = pd.DataFrame([
            bar("2026-09-24T18:00:00-04:00", "2026-09-24T22:00:00-04:00",
                "2026-09-24T21:59:00-04:00", close=30790.75),
            bar("2026-09-25T00:00:00-04:00", "2026-09-25T04:00:00-04:00",
                "2026-09-25T03:59:00-04:00", close=30850.5),
        ])
        result = select_latest_completed_bar(frame, "2026-09-25T01:32:00-04:00")
        self.assertEqual(result["close"], 30790.75)
        self.assertEqual(result["bucket_end"], "2026-09-24T22:00:00-04:00")

    def test_rejects_timezone_naive_event(self):
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            as_utc("2026-09-25T01:32:00")

    def test_level_mapping_uses_exact_price_tolerance(self):
        self.assertTrue(numeric_match(30827.5, 30827.5))
        self.assertFalse(numeric_match(30827.5, 30827.75))
        self.assertIsNone(numeric_match(None, 30827.5))


if __name__ == "__main__":
    unittest.main()
