import unittest

import pandas as pd

from fede_2026_ifvg import FVG
from fede_b2026_decision_mitigation_audit import mitigation_through_decision, compare_path


class DecisionMitigationTests(unittest.TestCase):
    def setUp(self):
        self.zone = FVG(2, 1, 100, 105, 2)
        self.bars = [
            {"open": 95, "high": 100, "low": 94, "close": 99},
            {"open": 101, "high": 108, "low": 101, "close": 107},
            {"open": 107, "high": 110, "low": 105, "close": 108},
        ]

    def test_no_tail_preserves_unmitigated(self):
        self.assertEqual(mitigation_through_decision(self.zone, self.bars, []), (False, False))

    def test_observed_tail_touches_without_full_fill(self):
        self.assertEqual(mitigation_through_decision(self.zone, self.bars,
                         [{"high": 108, "low": 103}]), (True, False))

    def test_observed_tail_full_fill(self):
        self.assertEqual(mitigation_through_decision(self.zone, self.bars,
                         [{"high": 108, "low": 100}]), (True, True))

    def test_bearish_far_edge(self):
        zone = FVG(2, -1, 100, 105, 2)
        self.assertEqual(mitigation_through_decision(zone, self.bars,
                         [{"high": 105, "low": 98}]), (True, True))

    def test_rejects_missing_minute(self):
        history = pd.DataFrame(index=pd.to_datetime(["2026-01-01 10:00", "2026-01-01 10:02"]),
                               columns=["open", "high", "low", "close"])
        with self.assertRaisesRegex(ValueError, "incomplete"):
            compare_path(history, 1, 90)

    def test_partial_bar_not_used_to_create_new_gap(self):
        values = [(95, 100, 94, 99)] * 2 + [(101, 108, 101, 107)] * 2 + [(107, 110, 105, 108)] * 2
        values += [(108, 109, 103, 108)]
        history = pd.DataFrame(values, columns=["open", "high", "low", "close"],
                               index=pd.date_range("2026-01-01", periods=7, freq="min", tz="America/New_York"))
        self.assertEqual(compare_path(history, 2, 90), (1, 1, 1, 0, 1, 1))
