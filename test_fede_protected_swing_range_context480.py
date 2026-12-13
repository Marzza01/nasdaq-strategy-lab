import unittest,json
import pandas as pd
from fede_protected_swing_range_context480 import relation,range_evidence,build,OUT
class RangeTests(unittest.TestCase):
 def test_boundary_and_origin(self):
    t=pd.date_range('2026-06-03 09:00',periods=4,freq='min',tz='America/New_York')
    r=range_evidence(pd.DataFrame({'high':[4,5,5,4],'low':[1,2,2,1]},index=t))
    self.assertEqual(relation(5,'high',t[0],1,r),dict(position='upper_boundary',same_extreme_bar=False))
    self.assertTrue(relation(5,'high',t[1],1,r)['same_extreme_bar'])
    self.assertTrue(relation(5,'high',t[2],1,r)['same_extreme_bar'])
    self.assertEqual(relation(6,'high',t[0],1,r)['position'],'above')
    self.assertEqual(relation(3,'high',t[0],1,r)['position'],'inside')
    self.assertEqual(relation(3,'high',t[0],1,None)['position'],'unavailable')
 @classmethod
 def setUpClass(cls): cls.r=build()
 def test_reproduction(self): self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_cohort(self):
    self.assertEqual(self.r['records'],127)
    self.assertEqual(len(self.r['cases']),6)
    self.assertTrue(all(r['source_scope'] is None and r['protected_swing'] is None for r in self.r['rows']))
    self.assertEqual(self.r['source_scope_assigned'],0)
 def test_origin_requires_price(self):
    self.assertTrue(all(not r['swept_reference_origin_match'] or r['swept_reference_price_match'] for r in self.r['rows']))
    for v in self.r['summary']['range_positions'].values(): self.assertEqual(sum(v.values()),127)
if __name__=='__main__':unittest.main()
