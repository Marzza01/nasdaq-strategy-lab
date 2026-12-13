import unittest,json
from fede_m2_screen_scale510 import build,OUT,scale,SCREEN,interval
class ScaleTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=build()
 def test_reproduce(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_sensitivity(self):
    c=self.r['comparisons']
    w=lambda r:next(x for x in r['dimensions'] if x['metric']=='first_wick_below_edge_ticks')
    self.assertFalse(w(c[0])['archive_comparisons']['NQ']['inside'])
    self.assertTrue(w(c[0])['archive_comparisons']['MNQ']['inside'])
    self.assertTrue(w(c[1])['archive_comparisons']['NQ']['inside'])
    self.assertTrue(w(c[2])['archive_comparisons']['NQ']['inside'])
    self.assertIsNone(self.r['sample_order']['source_first_accepted_trigger'])
 def test_inconsistent_scale(self):
    with self.assertRaises(ValueError):scale(dict(SCREEN,target=900),2)
    with self.assertRaises(ValueError):scale(SCREEN,-1)
    self.assertLess(interval(3,2,scale(SCREEN,2))[0],0)
if __name__=='__main__':unittest.main()
