import unittest
from datetime import datetime,timedelta
from smt_april import paired
class PairedTests(unittest.TestCase):
    def fixture(self):
        start=datetime(2026,4,6,9,30)
        return [dict(symbol=s,timestamp=start+timedelta(minutes=i),open=100,high=101,low=99,close=100,volume=1) for s in ('MNQ','NQ','ES') for i in range(120)]
    def test_aligned(self):
        r=paired(self.fixture(),'2026-04-06')
        self.assertEqual(len(r['ES']),120)
        self.assertEqual(r['NQ'][0]['t'].hour,13)
    def test_missing(self):
        with self.assertRaises(ValueError):paired(self.fixture()[:-1],'2026-04-06')
    def test_duplicate(self):
        r=self.fixture();r[-1]['timestamp']=r[-2]['timestamp']
        with self.assertRaises(ValueError):paired(r,'2026-04-06')

