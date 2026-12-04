from datetime import datetime, timedelta, timezone
import unittest

from fede_b2026_tick_chronology import review_minute


class TickChronologyTests(unittest.TestCase):
    start = datetime(2026, 10, 7, 14, 26, tzinfo=timezone.utc)

    def review(self, prices, *, side="high", expected=None, seconds=None):
        ticks = [(self.start + timedelta(seconds=s), p)
                 for s, p in zip(seconds or range(len(prices)), prices)]
        return review_minute(trades=ticks, start=self.start, level=100,
                             side=side, expected_ohlc=expected or
                             (prices[0], max(prices), min(prices), prices[-1]))

    def test_equal_timestamp_respects_source_order(self):
        result = self.review([99, 101, 100, 99], seconds=[0, 1, 1, 1])
        self.assertEqual(result["penetration"], result["first_return_inside"])
        self.assertEqual(result["close_confirmed_at"], self.start + timedelta(minutes=1))
        self.assertFalse(result["trade_signal"])

    def test_starts_outside_and_touch_alone_are_not_penetration(self):
        self.assertIsNone(self.review([101, 99])["penetration"])
        self.assertIsNone(self.review([99, 100, 99])["penetration"])

    def test_low_return_does_not_imply_inside_close(self):
        result = self.review([101, 99, 101, 100], side="low")
        self.assertIsNotNone(result["first_return_inside"])
        self.assertIsNone(result["close_confirmed_at"])

    def test_reject_mismatch_and_wrong_order(self):
        with self.assertRaisesRegex(ValueError, "does not reconcile"):
            self.review([99, 101, 99], expected=(99, 102, 99, 99))
        with self.assertRaisesRegex(ValueError, "out-of-order"):
            self.review([99, 101, 99], seconds=[2, 1, 3])
