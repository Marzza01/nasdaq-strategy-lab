import unittest
from amt_absorption import candidates
class AbsorptionTests(unittest.TestCase):
    def fixture(self):
        return [dict(o=100,h=102,l=98,c=100,v=100,d=0) for _ in range(21)]
    def test_sell_aggression_rejected(self):
        b=self.fixture();b[-1].update(o=98,h=101,l=96,c=100,v=150,d=-50)
        self.assertEqual(candidates(b)[0][-1][0],1)
    def test_buy_aggression_rejected(self):
        b=self.fixture();b[-1].update(o=102,h=104,l=99,c=100,v=150,d=50)
        self.assertEqual(candidates(b)[0][-1][0],-1)
    def test_same_direction_not_absorption(self):
        b=self.fixture();b[-1].update(o=98,h=101,l=96,c=100,v=150,d=50)
        self.assertEqual(candidates(b)[0][-1][0],0)
    def test_low_volume_not_confirmed(self):
        b=self.fixture();b[-1].update(o=98,h=101,l=96,c=100,v=50,d=-20)
        self.assertEqual(candidates(b)[0][-1][0],0)
    def test_no_lookahead(self):
        b=self.fixture();b[-1].update(o=98,h=101,l=96,c=100,v=150,d=-50)
        self.assertEqual(candidates(b)[0],candidates(b+[b[-1]])[0][:-1])

