import unittest,json
from datetime import datetime,timedelta,timezone
from fede_m3_destination_hierarchy511 import build,OUT,rank,approach
class HierarchyTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=build()
 def test_reproduce(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_scope(self):
    for sym,counts in [('NQ',(3,16)),('MNQ',(3,14))]:
     for name,n in zip(('morning','session'),counts):
      s=self.r['symbols'][sym][name];self.assertEqual(s['opposing_candidate_count'],n)
      self.assertEqual(s['selected_comparator']['opposing_rank'],1)
      self.assertEqual(s['selected_comparator']['opposing_rank_ties'],1)
      a=s['post_cut_frozen_zone']
      self.assertEqual(a['first_overlap'],'2026-08-20T13:56:00+00:00')
      self.assertIsNone(a['first_far_threshold']);self.assertIsNone(a['first_strict_close_beyond_far'])
    self.assertIsNone(self.r['source_destination_selected'])
 def test_ties_and_direction(self):
    z=[dict(id=str(i),tf=1,direction=d,formed_at='fixture',lower=l,upper=h,unreached_ahead=True) for i,(d,l,h) in enumerate([(-1,100,101),(-1,100,102),(1,99,100)])]
    r=rank(z,98,1)
    self.assertEqual([x['all_rank'] for x in r],[1,2,2]);self.assertEqual([x.get('opposing_rank') for x in r],[None,1,1])
    z=[dict(x,lower=210-x['upper'],upper=210-x['lower'],direction=-x['direction']) for x in z]
    self.assertEqual([x['all_rank'] for x in rank(z,112,-1)],[1,2,2])
 def test_gap_through(self):
    t=datetime(2026,8,20,13,55,tzinfo=timezone.utc)
    zone=dict(lower=100,upper=102)
    a=approach(zone,[dict(timestamp=t,open=103,high=104,low=103,close=104)],t,1)
    self.assertIsNotNone(a['first_far_threshold']);self.assertIsNone(a['first_overlap'])
    self.assertIsNone(a['first_far_edge_in_range']);self.assertIsNone(a['first_full_zone_range'])
    with self.assertRaises(ValueError):approach(zone,[dict(timestamp=t+timedelta(minutes=1),open=100,high=102,low=99,close=101)],t,1)
if __name__=='__main__':unittest.main()
