import unittest
from fede_2026_ifvg import FVG, fvg_mitigation_status


def bar(o, h, l, c):
    return {'o': o, 'h': h, 'l': l, 'c': c}


class FvgMitigationStatusTests(unittest.TestCase):
    def test_bullish_gap_not_touched_before_cutoff(self):
        bars = [bar(100, 101, 99, 100), bar(100, 101, 99, 100),
                bar(103, 104, 103, 103), bar(104, 105, 104, 104)]
        fvg = FVG(2, 1, 101, 103, 1)
        state = fvg_mitigation_status(fvg, bars, as_of_index=3)
        self.assertTrue(state['known_at_asof'])
        self.assertFalse(state['touched'])
        self.assertFalse(state['fully_filled'])

    def test_bullish_gap_partial_touch_is_not_full_fill(self):
        bars = [bar(100, 101, 99, 100), bar(100, 101, 99, 100),
                bar(103, 104, 103, 103), bar(102, 103, 101.5, 102)]
        fvg = FVG(2, 1, 101, 103, 1)
        state = fvg_mitigation_status(fvg, bars, as_of_index=3)
        self.assertTrue(state['touched'])
        self.assertFalse(state['fully_filled'])
        self.assertEqual(state['first_touch_index'], 3)

    def test_bullish_gap_full_fill_is_detected(self):
        bars = [bar(100, 101, 99, 100), bar(100, 101, 99, 100),
                bar(103, 104, 103, 103), bar(102, 103, 100.5, 101)]
        state = fvg_mitigation_status(FVG(2, 1, 101, 103, 1), bars, as_of_index=3)
        self.assertTrue(state['fully_filled'])
        self.assertEqual(state['first_full_fill_index'], 3)

    def test_bearish_gap_full_fill_is_detected(self):
        bars = [bar(100, 102, 100, 101), bar(100, 102, 100, 101),
                bar(98, 99, 97, 98), bar(100, 102, 99, 101)]
        state = fvg_mitigation_status(FVG(2, -1, 99, 100, 1), bars, as_of_index=3)
        self.assertTrue(state['touched'])
        self.assertTrue(state['fully_filled'])

    def test_future_gap_is_not_known_at_cutoff(self):
        bars = [bar(100, 101, 99, 100), bar(100, 101, 99, 100),
                bar(103, 104, 103, 103)]
        state = fvg_mitigation_status(FVG(2, 1, 101, 103, 1), bars, as_of_index=1)
        self.assertFalse(state['known_at_asof'])

    def test_invalid_cutoff_is_rejected(self):
        bars = [bar(100, 101, 99, 100)]
        with self.assertRaises(ValueError):
            fvg_mitigation_status(FVG(0, 1, 100, 101, 1), bars, as_of_index=1)


if __name__ == '__main__':
    unittest.main()
