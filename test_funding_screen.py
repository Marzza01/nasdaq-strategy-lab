import unittest
from funding_screen import Rules,evaluate
class FundingTests(unittest.TestCase):
    def day(self,date,values):
        return dict(date=date,ledger=[dict(entry=f'{date}T{i:02}:00',exit=f'{date}T{i:02}:01',net=x) for i,x in enumerate(values)])
    def test_daily_limit(self):
        r=evaluate([self.day('2026-01-01',[-250,-250,900])])
        self.assertEqual((r['reason'],r['trades']),('daily_loss',2))
    def test_trailing_limit(self):
        days=[self.day('2026-01-01',[500]),self.day('2026-01-02',[-400]),self.day('2026-01-03',[-400]),self.day('2026-01-04',[-200])]
        self.assertEqual(evaluate(days)['reason'],'trailing_loss')
    def test_target_not_pass(self):
        self.assertEqual(evaluate([self.day('2026-01-01',[1500])])['status'],'target_reached_unverified')
    def test_daily_reset(self):
        self.assertEqual(evaluate([self.day('2026-01-01',[-300]),self.day('2026-01-02',[-300])])['status'],'incomplete')
    def test_order(self):
        with self.assertRaises(ValueError):evaluate([self.day('2026-01-02',[]),self.day('2026-01-01',[])])
    def test_invalid_rules(self):
        with self.assertRaises(ValueError):Rules(daily_loss=0)

