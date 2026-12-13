import unittest,json
from fede_protected_low_objective_ladder487 import build,OUT,group_levels
class LadderTests(unittest.TestCase):
 def test_grouping(self):
    self.assertEqual(group_levels([(2,{'a':1}),(1,{'b':1}),(2,{'a':2})]),[(1,[{'b':1}]),(2,[{'a':1},{'a':2}])])
 @classmethod
 def setUpClass(cls):cls.r=build()
 def test_reproduce(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_roles_and_cutoff(self):
    for c in self.r['cases']:
     self.assertIsNone(c['source_final'])
     self.assertIsNone(c['source_intermediate'])
     self.assertEqual(c['unreached_levels'],sum(l['has_unreached_reference'] for l in c['levels']))
     self.assertEqual([l['id'] for l in c['levels']],list(range(1,c['unique_levels']+1)))
     for l in c['levels']:
      for r in l['references']:
       if r['kind']=='local_pivot':
        self.assertLessEqual(r['available_et'],c['cutoff_et'])
        if r['first_contact_after_confirmation']:self.assertGreater(r['first_contact_after_confirmation'],r['available_et'])
if __name__=='__main__':unittest.main()
