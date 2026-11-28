import unittest
from amt_ohlcv_multiday import build_signals, cost_stress, histogram, price_bin, session_bootstrap, value_area


def bar(t, o, h, l, c, v):
    return {'t': t, 'o': o, 'h': h, 'l': l, 'c': c, 'v': v, 'd': 0, 'pv': c*v}

class AmtOhlcvMultidayTests(unittest.TestCase):
    def test_typical_price_bucket_uses_2_point_bins(self):
        self.assertEqual(price_bin(bar(0, 100, 103, 99, 102, 10)), 102.0)

    def test_histogram_conserves_volume(self):
        bars = [bar(i, 100, 102, 98, 100, 10+i) for i in range(3)]
        self.assertEqual(sum(histogram(bars).values()), sum(x['v'] for x in bars))

    def test_value_area_contains_poc_and_is_nonempty(self):
        levels = value_area(histogram([bar(0,100,102,98,100,10),bar(1,102,104,100,102,20),bar(2,104,106,102,104,30)]))
        self.assertEqual(len(levels), 3)
        self.assertLessEqual(levels[1], levels[0])
        self.assertGreaterEqual(levels[2], levels[0])

    def test_empty_profile_rejected(self):
        with self.assertRaisesRegex(ValueError, 'empty profile'):
            value_area(histogram([]))

    def test_no_signals_before_20_bars(self):
        signals = build_signals([bar(i,100,101,99,100,10) for i in range(19)])
        self.assertEqual(signals['regime'], [0]*19)
        self.assertEqual(signals['migration'], [(0,0,0)]*19)
        self.assertEqual(signals['rejection'], [(0,0,0)]*19)

    def test_prefix_invariance(self):
        bars = [bar(i,100+i,102+i,99+i,101+i,100+i) for i in range(60)]
        full = build_signals(bars)
        for end in (1,19,20,21,30,59,60):
            partial = build_signals(bars[:end])
            self.assertEqual(partial['regime'], full['regime'][:end])
            self.assertEqual(partial['migration'], full['migration'][:end])
            self.assertEqual(partial['rejection'], full['rejection'][:end])

    def test_cost_stress_deducts_cost_for_every_trade(self):
        rows = [{'ledger': [{'net': 58.0}, {'net': -42.0}]}]
        result = cost_stress(rows, extras=(0, 1, 2))
        self.assertEqual(result['0']['net_usd'], 16.0)
        self.assertEqual(result['1']['net_usd'], 14.0)
        self.assertEqual(result['2']['net_usd'], 12.0)

    def test_session_bootstrap_is_reproducible(self):
        rows = [{'net_usd': 10.0}, {'net_usd': -5.0}, {'net_usd': 0.0}]
        self.assertEqual(session_bootstrap(rows, runs=100, seed=7), session_bootstrap(rows, runs=100, seed=7))

    def test_session_bootstrap_handles_empty_input(self):
        self.assertEqual(session_bootstrap([])['valid_runs'], 0)

if __name__ == '__main__':
    unittest.main()
