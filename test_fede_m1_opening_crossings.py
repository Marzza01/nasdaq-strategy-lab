import unittest
from datetime import date, timedelta

from fede_2026_source_schedule import source_session_bounds
from fede_b2026_bracket_replay import Bar
from fede_m1_opening_crossings import capture_snapshot, compare_minutes, replay
from test_fede_live_observer import make, row


class OpeningCrossingsTests(unittest.TestCase):
    def setUp(self):
        self.day = date(2026, 10, 2)
        self.opening, _ = source_session_bounds(self.day, "NY_AM")
        self.bars = [Bar(self.opening + timedelta(minutes=i-2), 100, 101, 99, 100)
                     for i in range(32)]

    def put(self, index, prices):
        self.bars[index] = Bar(self.bars[index].start, *prices)

    def test_first_gap_touch_wick_then_close(self):
        self.put(2, (104, 105, 103, 104))
        self.put(3, (104, 106, 101, 103))
        self.put(4, (103, 105, 100, 101))
        for i in range(5, 12):
            self.put(i, (103, 105, 102, 104))
        early = compare_minutes(self.bars[:4], self.opening)
        self.assertEqual(early["state"], "awaiting_cross")
        waiting = compare_minutes(self.bars[:5], self.opening)
        self.assertEqual(waiting["state"], "awaiting_close")
        self.assertIsNone(waiting["close_at"])
        final = compare_minutes(self.bars, self.opening)
        self.assertEqual(final["state"], "later_close")
        self.assertEqual(final["delay_minutes"], 8)
        self.assertEqual(final["formed_at"], early["formed_at"])
        self.assertEqual(final["wick_at"], waiting["wick_at"])

    def test_bearish_gap_and_same_minute(self):
        self.put(2, (96, 97, 95, 96))
        result = compare_minutes(self.bars, self.opening)
        self.assertEqual(result["state"], "same_minute")
        self.assertEqual(result["delay_minutes"], 0)
        self.assertFalse(result["trade_signal"] or result["execution_authorized"])

    def test_last_eligible_gap_and_final_wick(self):
        for i in range(16, 32):
            self.put(i, (104, 105, 103, 104))
        self.assertEqual(compare_minutes(self.bars, self.opening)["state"], "no_cross_at_cutoff")
        self.put(31, (104, 105, 100, 104))
        self.assertEqual(compare_minutes(self.bars, self.opening)["state"], "wick_only_at_cutoff")
        self.put(16, (100, 101, 99, 100))
        self.assertEqual(compare_minutes(self.bars, self.opening)["state"], "no_gap")

    def test_replay_weekend_dst_and_incomplete_data(self):
        rows = {b.start: dict(timestamp=b.start, open=b.open, high=b.high, low=b.low, close=b.close)
                for b in self.bars}
        friday, monday = replay(rows, self.day, self.day + timedelta(days=3))
        self.assertEqual(friday["state"], "no_gap")
        self.assertEqual(monday["state"], "incomplete")
        self.assertEqual(friday["cut"], "2026-10-02T14:00:00+00:00")
        winter = date(2026, 11, 2)
        later = {}
        for t, values in rows.items():
            shifted = t + timedelta(days=31, hours=1)
            later[shifted] = dict(values, timestamp=shifted)
        self.assertEqual(next(replay(later, winter, winter))["cut"], "2026-11-02T15:00:00+00:00")

    def test_accepted_prefix_only(self):
        observer = make()
        for i in range(240):
            observer.ingest(row(observer, i))
        for i in range(240, 244):
            prices = (416, 420, 412, 416) if i < 242 else (400, 404, 396, 400)
            observation = observer.ingest(row(observer, i, prices))
            step = dict(status="accepted", observation=observation)
            snapshot = capture_snapshot(observer, step)
            if i % 2 == 0:
                self.assertIsNone(snapshot)
            else:
                self.assertEqual(snapshot["prefix_sha256"], observation["payload"]["prefix_sha256"])
                self.assertEqual(snapshot["state"], "awaiting_cross" if i == 241 else "same_minute")
        self.assertIsNone(capture_snapshot(observer, dict(status="recovered")))
        self.assertIsNone(capture_snapshot(make("ASIA_PM"), step))
