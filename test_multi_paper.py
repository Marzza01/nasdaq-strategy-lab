import unittest
from datetime import datetime,timezone
from multi_paper import MultiPaper
class MultiTests(unittest.TestCase):
    def ref(self,minute=0):
        return dict(t=datetime.fromtimestamp(minute*60,timezone.utc),h=101,l=99,c=100)
    def test_missing_reference(self):
        p=MultiPaper();p.feed(1,100,1,1,0)
        with self.assertRaises(ValueError):p.feed(60000000001,100,1,1,0)
        self.assertEqual(p.bars,[])
    def test_future_reference(self):
        p=MultiPaper();p.feed(1,100,1,1,0)
        with self.assertRaises(ValueError):p.submit_closed_reference(self.ref(1))
    def test_duplicate_reference(self):
        p=MultiPaper();p.feed(1,100,1,1,0);p.submit_closed_reference(self.ref())
        with self.assertRaises(ValueError):p.submit_closed_reference(self.ref())
    def test_books(self):
        p=MultiPaper();p.feed(1,100,1,1,0);p.submit_closed_reference(self.ref());p.feed(60000000001,100,1,1,0)
        self.assertEqual(len(p.reference),1)
        p.ledger['A'].append(dict(net=10))
        result=p.finish()
        self.assertEqual([result[k]['closing_virtual_balance'] for k in ('A','B','C')],[25010,25000,25000])

