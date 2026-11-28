import unittest
from datetime import datetime,timezone,timedelta
from collections import Counter
from amt_rejection import rejection
class RejectionTests(unittest.TestCase):
    def fixture(self):
        start=datetime(2026,11,9,14,30,tzinfo=timezone.utc)
        b=[dict(t=start+timedelta(minutes=i),o=102,h=104,l=100,c=102,v=100,d=0,pv=10200) for i in range(21)]
        h={int(x['t'].timestamp())//60:Counter({100:40,102:50,104:40}) for x in b[:20]}
        return b,h
    def test_bull(self):
        b,h=self.fixture();b[-1].update(o=98,l=98,h=102,c=102,d=30)
        self.assertEqual(rejection(b,h)[0][-1][0],1)
    def test_bear(self):
        b,h=self.fixture();b[-1].update(o=106,l=102,h=106,c=102,d=-30)
        self.assertEqual(rejection(b,h)[0][-1][0],-1)
    def test_no_aggression(self):
        b,h=self.fixture();b[-1].update(o=98,l=98,h=102,c=102,d=-30)
        self.assertEqual(rejection(b,h)[0][-1][0],0)
    def test_no_lookahead(self):
        b,h=self.fixture();b[-1].update(o=98,l=98,h=102,c=102,d=30)
        before=rejection(b,h)[0]
        h[int(b[-1]['t'].timestamp())//60]=Counter({200:99999})
        self.assertEqual(rejection(b,h)[0],before)
if __name__=='__main__':unittest.main()


