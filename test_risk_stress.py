import unittest
from risk_stress import metrics,bootstrap
class RiskTests(unittest.TestCase):
    def day(self,*nets):return dict(ledger=[dict(net=n) for n in nets])
    def test_cost_and_streak(self):
        d=[self.day(10,-4),self.day(-3,2)]
        m=metrics(d,2)
        self.assertEqual((m['net_usd'],m['closed_drawdown_usd'],m['max_consecutive_losses']),(-3,11,2))
    def test_empty(self):
        self.assertIsNone(metrics([self.day()])['expectancy_usd'])
    def test_insufficient_sessions(self):
        self.assertIsNone(bootstrap([self.day(1)]*29))
    def test_constant_bootstrap(self):
        m=bootstrap([self.day(2)]*30,runs=10)
        self.assertEqual((m['net_p05'],m['net_p95'],m['positive_fraction']),(60,60,1))
    def test_invalid_cost(self):
        with self.assertRaises(ValueError):metrics([], -1)

