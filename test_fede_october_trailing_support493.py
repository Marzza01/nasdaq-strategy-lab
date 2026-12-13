import unittest,json
import pandas as pd
from fede_october_trailing_support493 import build,OUT,lifecycle
class SupportTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=build()
 def test_reproduction(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_boundaries(self):
    self.assertEqual(len(self.r['ob_boundary_comparisons']),6)
    for row in self.r['fvg_candidates']+self.r['ob_boundary_comparisons']:
     self.assertIsNone(row['source_selected'])
     self.assertGreater(row['width_ticks'],0)
    self.assertIsNone(self.r['source_order_block'])
    self.assertIsNone(self.r['source_support_fvg'])
 def test_prefix(self):
    t=pd.date_range('2026-10-02 09:40',periods=3,freq='min',tz='America/New_York')
    b=pd.DataFrame(dict(low=[11,9,7],high=[12,11,8],close=[11,10,7]),index=t)
    x=lifecycle(b,9,10,t[0],t[2],pd.Timedelta(minutes=1))
    self.assertEqual(x['first_far_edge'],t[2].isoformat())
    self.assertIsNone(x['first_close_below'])
if __name__=='__main__':unittest.main()
