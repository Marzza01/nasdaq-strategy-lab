import unittest
from hybrid_replay import combine
class HybridTests(unittest.TestCase):
    def test_agreement(self):
        a=[(1,0,0),(-1,0,0),(0,0,0)]
        b=[(0,1,0),(0,1,0),(0,-1,0)]
        self.assertEqual(combine(a,b,[1,-1,-1]),([(0,0,1),(0,0,0),(0,0,0)],[(0,0,1),(0,0,0),(0,0,-1)]))
    def test_neutral_context(self):
        self.assertEqual(combine([(0,0,0)],[(0,1,0)],[0]), ([(0,0,0)],[(0,0,0)]))
    def test_missing_data(self):
        with self.assertRaises(ValueError):combine([(1,0,0)],[],[1])
    def test_prefix(self):
        a=[(1,0,0),(0,0,0)];b=[(0,1,0),(0,-1,0)];r=[1,-1]
        self.assertEqual(combine(a[:1],b[:1],r[:1]),tuple(x[:1] for x in combine(a,b,r)))

