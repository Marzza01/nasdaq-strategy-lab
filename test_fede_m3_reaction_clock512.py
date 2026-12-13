import unittest,json
from datetime import datetime,timedelta,timezone
from fede_m3_reaction_clock512 import build,reaction,OUT
class ReactionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=build()
 def test_replay(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_case(self):
    for sym,depth in [('NQ',13),('MNQ',11)]:
     r=self.r['results'][sym];a=r['selected']
     self.assertEqual(a['width_ticks'],78)
     self.assertEqual(a['minute']['max_contact_penetration_ticks'],depth)
     self.assertEqual(a['minute']['first_contact'],'2026-08-20T13:54:00+00:00')
     self.assertEqual(a['minute']['first_directional_close_at_or_after_contact'],r['reference_recovery_available'])
     self.assertEqual(a['native']['first_contact'],'2026-08-20T13:55:00+00:00')
     self.assertIsNone(a['minute']['first_far_threshold'])
     self.assertIsNone(r['source_trigger'])
 def test_symmetry_and_gap(self):
    t=datetime(2026,8,20,13,30,tzinfo=timezone.utc);m=timedelta(minutes=1)
    vals=[(105,106,104,105),(105,106,101,104),(104,107,103,106),(98,99,97,98)]
    for side in (1,-1):
     z=dict(id='test',tf=1,direction=side,formed_at=t.isoformat(),lower=100,upper=102)
     a=vals if side==1 else [(210-o,210-l,210-h,210-c) for o,h,l,c in vals]
     if side==-1:z.update(lower=108,upper=110)
     b=[dict(timestamp=t+i*m,open=o,high=h,low=l,close=c) for i,(o,h,l,c) in enumerate(a)]
     r=reaction(b,t+4*m,z,side)['minute']
     self.assertEqual(r['first_contact'],(t+2*m).isoformat())
     self.assertEqual(r['first_directional_close_at_or_after_contact'],(t+2*m).isoformat())
     self.assertEqual(r['first_directional_close_strictly_after_contact'],(t+3*m).isoformat())
     self.assertEqual(r['first_close_beyond_far'],(t+4*m).isoformat())
     self.assertEqual(r['max_contact_penetration_ticks'],4)
     with self.assertRaises(ValueError):reaction(b,t+5*m,z,side)
if __name__=='__main__':unittest.main()
