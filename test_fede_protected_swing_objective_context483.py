import unittest,json
import pandas as pd
from fede_protected_swing_objective_context483 import geometry,contact,build,OUT
class ObjectiveTests(unittest.TestCase):
 def test_completed_geometry(self):
    t=pd.date_range('2026-10-07 10:00',periods=3,freq='15min',tz='America/New_York')
    b=pd.DataFrame({'high':[5,4,100],'low':[2,1,0],'close':[3,2,99]},index=t)
    self.assertEqual(geometry(b,15,t[2])['state'],'both_lower')
    self.assertEqual(geometry(b,15,t[1])['state'],'insufficient')
 def test_contact_cutoff(self):
    t=pd.date_range('2026-10-07 10:00',periods=3,freq='min',tz='America/New_York')
    b=pd.DataFrame({'low':[4,3,2],'high':[6,6,6]},index=t)
    self.assertIsNone(contact(b,2,'low',t[0],t[2]))
    self.assertEqual(contact(b,3,'low',t[0],t[2]),t[2].isoformat())
    with self.assertRaises(ValueError):contact(b.drop(t[1]),3,'low',t[0],t[2])
 @classmethod
 def setUpClass(cls): cls.r=build()
 def test_reproduce(self): self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_no_source_selection(self):
    self.assertEqual(len(self.r['cases']),2)
    for c in self.r['cases']:
     for k in ('source_htf_direction','source_objective','source_smt_expired','source_protected_swing','source_stop_reference'): self.assertIsNone(c[k])
     self.assertEqual(sum(t['existing_proxy'] for t in c['objective_candidates']),1)
     self.assertTrue(all(not t['source_selected'] for t in c['objective_candidates']))
if __name__=='__main__':unittest.main()
