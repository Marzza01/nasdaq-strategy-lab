import unittest
from test_backtest import bar
from smt_replay import smt,filtered
class SMTTests(unittest.TestCase):
    def test_bullish(self):
        n=[bar(i) for i in range(11)];s=[bar(i) for i in range(11)]
        n[-1]['l']=98
        self.assertEqual(smt(n,s)[-1],1)
        s[-1]['l']=98
        self.assertEqual(smt(n,s)[-1],0)
    def test_bearish(self):
        n=[bar(i) for i in range(11)];s=[bar(i) for i in range(11)]
        n[-1]['h']=102
        self.assertEqual(smt(n,s)[-1],-1)
    def test_alignment(self):
        with self.assertRaises(ValueError):smt([bar(0)],[bar(1)])
    def test_filter_causal(self):
        b=[(0,1,0)]*7;d=[0,1,0,0,0,0,-1]
        self.assertEqual([x[1] for x in filtered(b,d)],[0,1,1,1,1,1,0])
if __name__=='__main__':unittest.main()

