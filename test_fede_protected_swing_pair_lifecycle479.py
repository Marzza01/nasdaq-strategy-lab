import unittest,json
from fede_protected_swing_pair_lifecycle479 import lifecycle,build,OUT
class LifecycleTests(unittest.TestCase):
 def test_transient_and_preexisting(self):
    a='2026-06-03T09:00:00-04:00'; b='2026-06-03T09:15:00-04:00'; c='2026-06-03T09:30:00-04:00'; d='2026-06-03T09:45:00-04:00'
    r=lifecycle(a,d,b,c,d)
    self.assertTrue(r['first_predates_joint'])
    self.assertEqual(r['at_freeze'],'NQ_only')
    self.assertTrue(r['transient_after_joint'])
    self.assertFalse(r['one_sided_at_decision'])
 def test_new_and_same_clock(self):
    a='2026-06-03T09:00:00-04:00'; b='2026-06-03T09:15:00-04:00'; c='2026-06-03T09:30:00-04:00'
    self.assertTrue(lifecycle(c,None,a,b,c)['first_after_freeze'])
    self.assertTrue(lifecycle(c,c,a,b,c)['same_completed_clock'])
    with self.assertRaises(ValueError): lifecycle(c,None,a,a,b)
 @classmethod
 def setUpClass(cls): cls.r=build()
 def test_reproduce(self): self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_bounds_and_partition(self):
    self.assertEqual(self.r['records'],127)
    self.assertEqual(self.r['exact_pairs'],77)
    self.assertEqual(self.r['newly_pairable']+self.r['still_unpaired'],50)
    for r in self.r['rows']:
     for p in r['alternatives']:
      self.assertLessEqual(abs(p['nq_offset']),1)
      self.assertLessEqual(abs(p['es_offset']),1)
      self.assertLessEqual(abs(p['nq_offset']-p['es_offset']),1)
      self.assertLessEqual(p['joint_available_et'],r['freeze_et'])
 def test_no_promotion(self):
    self.assertEqual(self.r['smt_adjudications'],0)
    self.assertTrue(all(r['scope']=='unassigned' and not r['source_selected'] for r in self.r['rows']))
if __name__=='__main__':unittest.main()
