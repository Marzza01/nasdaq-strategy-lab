import unittest,json
from fede_protected_swing_sequence481 import phase,order,build,OUT,clock
class SequenceTests(unittest.TestCase):
 def test_clock_order(self):
    a,b,c,d=map(clock,['2026-06-03T09:00:00-04:00','2026-06-03T09:01:00-04:00','2026-06-03T09:02:00-04:00','2026-06-03T09:03:00-04:00'])
    self.assertEqual(phase(a,a,b,c,d),'by_freeze')
    self.assertEqual(phase(b,a,b,c,d),'penetration_bar')
    self.assertEqual(phase(c,a,b,c,d),'through_reclaim')
    self.assertEqual(phase(d,a,b,c,d),'after_reclaim')
    self.assertEqual(order(b,b),'same_completed_clock')
    self.assertEqual(order(a,b),'before')
    self.assertEqual(order(None,b),'unavailable')
    with self.assertRaises(ValueError): phase('2026-06-03T09:04:00-04:00',a,b,c,d)
 @classmethod
 def setUpClass(cls): cls.r=build()
 def test_reproduce(self): self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_source_not_promoted(self):
    self.assertEqual(len(self.r['cases']),6)
    self.assertEqual(self.r['source_causal_swings_selected'],0)
    self.assertTrue(all(not c['source_adjudicated'] and all(s['source_causal_swing'] is None for s in c['swings']) for c in self.r['cases']))
 def test_counts(self):
    for c in self.r['cases']:
     self.assertLessEqual(c['clean_exit'],c['later_exit'])
     self.assertLessEqual(c['later_exit'],c['preexisting_aligned_intact'])
     self.assertLessEqual(c['new_close'],c['new_wick']+sum(s['wick_phase']=='by_freeze' for s in c['swings']))
if __name__=='__main__':unittest.main()
