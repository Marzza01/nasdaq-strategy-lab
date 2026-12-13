import unittest,json
from fede_october_trailing_alignment492 import build,OUT
class AlignmentTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=build()
 def test_reproduce(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_parity(self):
    c=self.r['coverage']
    self.assertEqual(c['ten_seconds']['present'],438)
    self.assertEqual(c['thirty_seconds']['present'],146)
    self.assertEqual(c['minute_parity']['matched'],73)
    self.assertEqual(c['minute_parity']['mismatches'],dict(open=0,high=0,low=0,close=0,volume=1))
    self.assertEqual(c['volume_disagreements'][0]['delta'],3)
 def test_no_promotion(self):
    r=self.r
    self.assertFalse(r['source_clock_confirmed'])
    self.assertIsNone(r['source_protected_low'])
    for x in r['structural_references']:
     for obs in x['observations_from_reference_bar_close'].values():
      for t in obs.values():
       if t:self.assertLessEqual(t,r['window']['cutoff_et'])
    low=next(x for x in r['structural_references'] if '09:41:00' in x['bar_start_et'])
    self.assertEqual(low['stop_minus_reference_ticks'],0)
if __name__=='__main__':unittest.main()
