import unittest,json
from fede_protected_low_checklist484 import build,OUT,clean
class ProtectedLowTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.r=build()
 def test_reproducible(self): self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_source_boundary(self):
    self.assertEqual(self.r['source_protected_lows_selected'],0)
    for c in self.r['cases']:
     self.assertIsNone(c['source_protected_low'])
     self.assertIsNone(c['source_stop_reference'])
     self.assertTrue(c['primary_ifvg_reproduced'])
     for i in c['inversions']:
      self.assertEqual(i['historical_checklist_tf'],i['timeframe'] in (1,2,3))
      if i['historical_tf_sequence_geometry']:
       self.assertEqual(i['phase'],'after_reclaim')
       self.assertGreater(i['clean_poi_exit_strictly_before'],0)
 def test_clean_flags(self):
    r=dict(direction_aligned=True,formed_before_penetration_bar=True,prior_far_edge_reached=False,prior_tf_body_close_beyond=False,first_later_directional_exit_close_et='x',first_opposite_close_from_contact_et='')
    self.assertTrue(clean(r))
    r['prior_far_edge_reached']='True'
    self.assertFalse(clean(r))
if __name__=='__main__':unittest.main()
