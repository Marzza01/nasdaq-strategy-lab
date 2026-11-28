import unittest
from datetime import datetime, timedelta, timezone
import backtest as engine
from smt_marginal_value import classify_signal, simulate_event


class SmtMarginalValueTests(unittest.TestCase):
    def test_accepts_latest_matching_divergence(self):
        self.assertEqual(classify_signal(1, [0, -1, 0, 1, 0], 4), (True, 'confirmed'))

    def test_rejects_latest_opposite_divergence(self):
        self.assertEqual(classify_signal(1, [0, 1, 0, -1, 0], 4), (False, 'opposite_smt'))

    def test_rejects_when_no_recent_divergence(self):
        self.assertEqual(classify_signal(1, [1, 0, 0, 0, 0, 0], 5), (False, 'no_recent_smt'))

    def test_classification_does_not_use_future_divergence(self):
        values = [0, 0, 1, 0, 0]
        self.assertEqual(classify_signal(1, values, 1), (False, 'no_recent_smt'))

    def test_signal_enters_on_next_bar_and_stop_wins_ambiguous_bar(self):
        old = (engine.POINT, engine.COST, engine.SLIP, engine.STOP, engine.TARGET)
        engine.POINT, engine.COST, engine.SLIP, engine.STOP, engine.TARGET = 2.0, 1.5, .25, 20.0, 30.0
        try:
            t = datetime(2026, 5, 26, 13, 30, tzinfo=timezone.utc)
            bars = [
                {'t': t, 'o': 100.0, 'h': 101.0, 'l': 99.0, 'c': 100.0},
                {'t': t+timedelta(minutes=1), 'o': 100.0, 'h': 101.0, 'l': 99.0, 'c': 100.0},
                {'t': t+timedelta(minutes=2), 'o': 100.0, 'h': 131.0, 'l': 79.0, 'c': 100.0},
            ]
            result = simulate_event(bars, 0, 1)
            self.assertEqual(result['entry'], bars[1]['t'].isoformat())
            self.assertEqual(result['reason'], 'stop')
            self.assertEqual(result['net'], -42.0)
        finally:
            engine.POINT, engine.COST, engine.SLIP, engine.STOP, engine.TARGET = old

    def test_last_bar_signal_is_not_executable(self):
        bars = [{'t': datetime.now(timezone.utc), 'o': 1, 'h': 1, 'l': 1, 'c': 1}]
        self.assertIsNone(simulate_event(bars, 0, 1))

if __name__ == '__main__':
    unittest.main()
