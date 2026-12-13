import unittest,json
import pandas as pd
from fede_protected_low_own_clock485 import episodes,build,OUT
class OwnClockTests(unittest.TestCase):
 def test_episodes(self):
    t=pd.date_range('2026-10-14 08:35',periods=5,freq='min',tz='America/New_York')
    b=pd.DataFrame({'low':[9,10,8,7,9],'close':[11,11,9,9,11]},index=t)
    es=episodes(b,10,t[0],t[-1]+pd.Timedelta(minutes=1))
    self.assertEqual(len(es),2)
    self.assertEqual(es[0][1],t[1])
    self.assertEqual(es[1][0]['low'],7)
    self.assertEqual(es[1][1],t[-1]+pd.Timedelta(minutes=1))
    self.assertIsNone(episodes(b,10,t[0],t[-1])[-1][1])
    with self.assertRaises(ValueError): episodes(b.drop(t[2]),10,t[0],t[-1])
 @classmethod
 def setUpClass(cls): cls.r=build()
 def test_reproduce(self): self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_boundaries(self):
    j,o=self.r['cases']
    self.assertEqual(j['ifvg_timeframe'],2)
    self.assertTrue(j['cutoff_et'].endswith('10:24:00-04:00'))
    for c in (j,o):
     self.assertIsNone(c['source_protected_low'])
     for e in c['same_reference_episodes']:
      self.assertLessEqual(e['penetration_et'],c['cutoff_et'])
      if e['reclaim_et']: self.assertLessEqual(e['reclaim_et'],c['cutoff_et'])
     for p in c['path_geometry']:
      if p['geometric'] is not None:self.assertLessEqual(p['not_inverted'],p['geometric'])
if __name__=='__main__':unittest.main()
