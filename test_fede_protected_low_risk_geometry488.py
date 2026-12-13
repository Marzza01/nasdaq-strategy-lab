import unittest,json
from fede_protected_low_risk_geometry488 import ticks,ratio,build,OUT
class RiskGeometryTests(unittest.TestCase):
 def test_exact_ticks_and_ratio(self):
    self.assertEqual(ticks(100.25),401)
    with self.assertRaises(ValueError):ticks(100.1)
    self.assertEqual(ratio(100,90,120,0)['reward_to_risk_exact'],'2')
    self.assertEqual(ratio(100,90,120,4)['reward_to_risk_exact'],'10/7')
    self.assertIsNone(ratio(100,100,120,0))
    self.assertIsNone(ratio(100,90,99,1))
    with self.assertRaises(ValueError):ratio(100,90,120,-1)
 @classmethod
 def setUpClass(cls):cls.r=build()
 def test_reproduce(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_no_promotion(self):
    self.assertEqual(self.r['summary']['source_plans'],0)
    for c in self.r['cases']:
     for k in ('source_stop','source_intermediate','source_final','source_break_even'):self.assertIsNone(c[k])
     for r in c['comparisons']:
      self.assertIsNone(r['source_plan'])
      for g,b in zip(r['geometry'],(0,1,4)):
       if g is not None:self.assertEqual(g['risk_distance_ticks'],g['reference_distance_ticks']+b)
if __name__=='__main__':unittest.main()
