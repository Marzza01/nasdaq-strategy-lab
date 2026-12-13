import unittest,json
from datetime import datetime,timedelta,timezone
from fede_august_ifvg_lifecycle502 import lifecycle,OUT
class LifecycleTests(unittest.TestCase):
 def fixture(self,side):
    start=datetime(2026,8,19,13,30,tzinfo=timezone.utc)
    # Original bullish gap 100..102, then bearish inversion; mirror for bullish inversion.
    vals=[(99,100,98,99),(100,104,99,103),(103,105,102,104),
          (103,104,98,99),(99,103,97,98),(98,102,98,102),
          (102,104,101,103),(103,104,98,99)]
    if side==1:vals=[(210-o,210-l,210-h,210-c) for o,h,l,c in vals]
    bars=[dict(timestamp=start+i*timedelta(minutes=1),open=o,high=h,low=l,close=c) for i,(o,h,l,c) in enumerate(vals)]
    return bars,start
 def test_symmetric_lifecycle(self):
    for side in (-1,1):
     b,s=self.fixture(side);m=timedelta(minutes=1)
     r=lifecycle(b,s+8*m,s+2*m,side)
     self.assertEqual(r['first_inversion_close'],(s+4*m).isoformat())
     self.assertEqual(r['first_overlap'],(s+5*m).isoformat())
     self.assertEqual(r['first_far_strict_wick'],(s+5*m).isoformat())
     self.assertEqual(r['first_reverse_close'],(s+7*m).isoformat())
     self.assertEqual(r['first_reinversion_close'],(s+8*m).isoformat())
     self.assertEqual(r['post_inversion_bars'][1]['close_state'],'inside_or_boundary')
     self.assertIsNone(r['source_reentry_valid'])
 def test_prefix_and_jump(self):
    b,s=self.fixture(-1);m=timedelta(minutes=1)
    r=lifecycle(b[:4],s+4*m,s+2*m,-1)
    self.assertIsNone(r['first_overlap'])
    b[4].update(open=104,high=106,low=103,close=105)
    r=lifecycle(b[:5],s+5*m,s+2*m,-1)
    self.assertIsNone(r['first_overlap'])
    self.assertIsNone(r['first_far_edge_contact'])
    self.assertTrue(r['post_inversion_bars'][0]['far_threshold_without_overlap'])
    self.assertFalse(r['post_inversion_bars'][0]['full_range_return'])
    with self.assertRaises(ValueError):lifecycle(b[:5],s+6*m,s+2*m,-1)
 def test_report(self):
    r=json.loads(OUT.read_text(encoding='utf-8'))
    self.assertEqual(r['summary'],dict(rows=10,distinct_exposed_cases=1,full_return_after_inversion=2,reverse_close_observed=0,reinversion_observed=0))
    for x in r['rows']:
     t=x['lifecycle'];self.assertIsNone(t['source_expiry']);self.assertFalse(t['execution_authorized'])
     if x['completed_minutes']==168:self.assertTrue(t['post_inversion_bars'][0]['full_range_return'])
if __name__=='__main__':unittest.main()
