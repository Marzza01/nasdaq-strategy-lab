import unittest,json
import pandas as pd
from fede_protected_low_path_lifecycle486 import observations,summarize,build,OUT
class PathLifecycleTests(unittest.TestCase):
 def test_gap_through_distinction(self):
    t=pd.date_range('2026-07-31 10:00',periods=3,freq='min',tz='America/New_York')
    b=pd.DataFrame({'high':[15,8,11],'low':[14,7,10]},index=t)
    r=observations(b,9,12,1,t[0],pd.Timedelta(minutes=1))
    self.assertEqual(r['first_far_edge'],t[2].isoformat())
    self.assertEqual(r['first_intersection'],(t[2]+pd.Timedelta(minutes=1)).isoformat())
    self.assertTrue(r['far_edge_without_intersection'])
 @classmethod
 def setUpClass(cls):cls.r=build()
 def test_reproduction(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_partition(self):
    for c in self.r['cases']:
     self.assertIsNone(c['source_clear_path'])
     for scope in c['scopes'].values():
      for r in scope:
       self.assertEqual(r['not_inverted'],r['not_inverted_without_minute_far_edge']+r['not_inverted_far_edge_reached'])
       self.assertEqual(r['not_inverted'],len(r['non_inverted_zones']))
       self.assertLessEqual(r['not_inverted_opposing_without_far_edge'],r['not_inverted_without_minute_far_edge'])
if __name__=='__main__':unittest.main()
