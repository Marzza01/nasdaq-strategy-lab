import unittest
from test_backtest import bar
from tick_execution import execute
class TickTests(unittest.TestCase):
    def run_case(self, prices):
        b=[bar(i) for i in range(3)]
        start=int(b[1]['t'].timestamp())*10**9
        return execute(b,[(1,0,0),(0,0,0),(0,0,0)],0,[start+i*1000000000 for i in range(len(prices))],prices)
    def test_target_first(self):
        self.assertEqual(self.run_case([100,135,70])['ledger'][0]['reason'],'target')
    def test_stop_first(self):
        self.assertEqual(self.run_case([100,75,135])['ledger'][0]['reason'],'stop')
    def test_gap_stop(self):
        self.assertLess(self.run_case([100,60])['net_usd'],-400)
if __name__=='__main__':unittest.main()

