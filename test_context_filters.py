import unittest
from datetime import datetime,timezone,timedelta
from context_filters import efficiency,higher_context,filter_a,filter_b
class ContextTests(unittest.TestCase):
    def bars(self,prices):
        t=datetime(2026,11,9,14,30,tzinfo=timezone.utc)
        return [dict(t=t+timedelta(minutes=i),c=p) for i,p in enumerate(prices)]
    def test_efficiency(self):
        self.assertEqual(efficiency(self.bars(range(21)))[-1],1)
        self.assertEqual(efficiency(self.bars([0,1]*10+[0]))[-1],0)
    def test_completed_only(self):
        b=self.bars(range(16));r=higher_context(b)
        self.assertEqual(r[:15],[0]*15)
        self.assertEqual(r[-1],1)
        b[-1]['c']=-100
        self.assertEqual(higher_context(b),r)
    def test_missing_minute(self):
        b=self.bars(range(16));del b[8]
        self.assertEqual(higher_context(b)[-1],0)
    def test_filters(self):
        self.assertEqual(filter_a([(1,0,0)]*3,[None,.1,.5]),[(0,0,0),(0,0,0),(1,0,0)])
        self.assertEqual(filter_b([(0,-1,0)]*2,[1,-1]),[(0,0,0),(0,-1,0)])

