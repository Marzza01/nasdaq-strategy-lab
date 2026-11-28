import unittest
from datetime import datetime, timedelta, timezone
from backtest import signals,simulate,STOP,TARGET,SLIP,COST,POINT

def bar(i,o=100,h=101,l=99,c=100,v=100,d=0):
    return dict(t=datetime(2026,11,9,14,30,tzinfo=timezone.utc)+timedelta(minutes=i),o=o,h=h,l=l,c=c,v=v,d=d,pv=c*v)

class EngineTests(unittest.TestCase):
    def test_no_signal(self):
        self.assertEqual(simulate([bar(i) for i in range(5)],[(0,0,0)]*5,0)['trades'],0)
    def test_next_bar_and_fees(self):
        b=[bar(0),bar(1,100,140,99,120),bar(2)]
        r=simulate(b,[(1,0,0),(0,0,0),(0,0,0)],0)
        self.assertEqual(r['ledger'][0]['entry'],b[1]['t'].isoformat())
        self.assertAlmostEqual(r['net_usd'],(TARGET-SLIP)*POINT-COST)
    def test_ambiguous_stop_first(self):
        b=[bar(0),bar(1,100,150,50,100),bar(2)]
        r=simulate(b,[(1,0,0),(0,0,0),(0,0,0)],0)
        self.assertEqual(r['ledger'][0]['reason'],'stop')
        self.assertAlmostEqual(r['net_usd'],(-STOP-SLIP)*POINT-COST)
    def test_short_gap_through_stop(self):
        b=[bar(0),bar(1),bar(2,130,131,129,130)]
        r=simulate(b,[(-1,0,0),(0,0,0),(0,0,0)],0)
        self.assertEqual(r['ledger'][0]['reason'],'stop')
        self.assertLess(r['net_usd'],-STOP*POINT)
    def test_prefix_causality(self):
        b=[bar(i,100+i,102+i,99+i,101+i,100,30) for i in range(45)]
        s=signals(b)
        self.assertTrue(all(signals(b[:i])==s[:i] for i in range(1,len(b)+1)))
    def test_hybrid_requires_agreement(self):
        b=[bar(i,100+i,102+i,99+i,101+i,100,30) for i in range(45)]
        for a,f,c in signals(b):
            self.assertEqual(c,a if a==f else 0)
    def test_ifvg_invalidated_after_formation(self):
        b=[bar(0,100,101,99,100),bar(1,102,104,102,103),bar(2,105,106,104,105),bar(3,103,104,99,100)]
        s=signals(b)
        self.assertEqual(s[2][1],0)
        self.assertEqual(s[3][1],-1)
if __name__=='__main__': unittest.main()

