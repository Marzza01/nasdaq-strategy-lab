"""Regression tests for the Fede Day-28 IFVG body-close rule.
These tests validate one component only, not the complete strategy."""
import unittest
from test_backtest import bar
from backtest import signals


class FedeDay28IfvgTests(unittest.TestCase):
    def bullish_fvg(self):
        # Candle 1 high = 101; candle 3 low = 103 => bullish FVG [101, 103].
        return [
            bar(0, o=100, h=101, l=99, c=100),
            bar(1, o=103, h=105, l=102, c=104),
            bar(2, o=104, h=106, l=103, c=105),
        ]

    def bearish_fvg(self):
        # Candle 1 low = 99; candle 3 high = 97 => bearish FVG [97, 99].
        return [
            bar(0, o=100, h=101, l=99, c=100),
            bar(1, o=97, h=98, l=96, c=97),
            bar(2, o=96, h=97, l=94, c=95),
        ]

    def test_bullish_fvg_wick_below_gap_without_body_close_does_not_invert(self):
        bars = self.bullish_fvg() + [bar(3, o=102, h=103, l=100, c=102)]
        self.assertEqual(signals(bars)[3][1], 0)

    def test_bullish_fvg_close_exactly_on_far_edge_does_not_invert(self):
        bars = self.bullish_fvg() + [bar(3, o=102, h=103, l=100, c=101)]
        self.assertEqual(signals(bars)[3][1], 0)

    def test_bullish_fvg_body_close_beyond_gap_inverts_short(self):
        bars = self.bullish_fvg() + [bar(3, o=102, h=103, l=99, c=100.5)]
        self.assertEqual(signals(bars)[3][1], -1)

    def test_bearish_fvg_wick_above_gap_without_body_close_does_not_invert(self):
        bars = self.bearish_fvg() + [bar(3, o=98, h=100, l=97, c=98)]
        self.assertEqual(signals(bars)[3][1], 0)

    def test_bearish_fvg_close_exactly_on_far_edge_does_not_invert(self):
        bars = self.bearish_fvg() + [bar(3, o=98, h=100, l=97, c=99)]
        self.assertEqual(signals(bars)[3][1], 0)

    def test_bearish_fvg_body_close_beyond_gap_inverts_long(self):
        bars = self.bearish_fvg() + [bar(3, o=98, h=101, l=97, c=99.5)]
        self.assertEqual(signals(bars)[3][1], 1)

    def test_ifvg_signal_is_prefix_causal(self):
        bars = self.bullish_fvg() + [bar(3, o=102, h=103, l=99, c=100.5), bar(4)]
        full = signals(bars)
        for end in range(1, len(bars)+1):
            self.assertEqual(signals(bars[:end]), full[:end])

if __name__ == '__main__':
    unittest.main()


class SharedCrossingRegressionTests(unittest.TestCase):
    def test_selected_crossing_parity(self):
        from random import Random
        from fede_2026_ifvg import detect_fvgs,detect_ifvg_events,selected_crossing_indices
        rng=Random(513)
        count=0
        for _ in range(40):
            rows=[]
            for j in range(35):
                o=rng.randrange(100,200);c=o+rng.randrange(-10,11)
                rows.append(dict(open=o,close=c,high=max(o,c)+rng.randrange(6),low=min(o,c)-rng.randrange(6)))
            expected={e.created_index:e.inverted_index for e in detect_ifvg_events(rows)}
            for g in detect_fvgs(rows):
                first=selected_crossing_indices(rows,g)
                self.assertEqual(first["far_close"],expected.get(g.created_index))
                if first["far_close"] is not None:self.assertLessEqual(first["wick_far"],first["far_close"])
                count+=1
        self.assertGreater(count,500)
