import unittest,json
import pandas as pd
from fede_protected_swing_pair_geometry478 import exact_pivot,comparison,build,OUT
class PairTests(unittest.TestCase):
 def test_strict_pivot_and_freeze(self):
    t=pd.date_range('2026-06-03 09:00',periods=5,freq='15min',tz='America/New_York')
    b=pd.DataFrame({'high':[1,2,5,3,2],'low':[0,0,0,0,0]},index=t)
    self.assertEqual(exact_pivot(b,15,2,'high',t[2],t[-1])[0],'not_confirmed_by_freeze')
    self.assertEqual(exact_pivot(b,15,2,'high',t[2],t[-1]+pd.Timedelta(minutes=15))[0],'strict_pivot')
    self.assertEqual(exact_pivot(b.drop(t[1]),15,2,'high',t[2],t[-1]+pd.Timedelta(minutes=15))[0],'incomplete_pivot_window')
    b.loc[t[1],'high']=5
    self.assertEqual(exact_pivot(b,15,2,'high',t[2],t[-1]+pd.Timedelta(minutes=15))[0],'not_strict_pivot')
 def test_pairing_not_inferred(self):
    self.assertEqual(comparison({'x':True},None,'x'),'unpaired')
    self.assertEqual(comparison({'x':True},{'x':False},'x'),'NQ_only_by_cutoff')
    self.assertEqual(comparison({'x':False},{'x':True},'x'),'ES_only_by_cutoff')
 @classmethod
 def setUpClass(cls):
    cls.r=build()
 def test_reproducible(self):
    self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_parent_and_no_promotion(self):
    self.assertEqual(len(self.r['cases']),6)
    self.assertEqual(self.r['records'],127)
    self.assertTrue(all(x['pivot_status']['MNQ']=='strict_pivot' for x in self.r['rows']))
    self.assertTrue(all(x['scope']=='unassigned' and not x['source_selected'] for x in self.r['rows']))
    self.assertEqual(self.r['smt_adjudications'],0)
    self.assertEqual(self.r['trade_signals'],0)
 def test_no_future(self):
    for r in self.r['rows']:
     for o in r['observations'].values():
      for key in ('first_wick','first_close'):
       if o[key]: self.assertLessEqual(pd.Timestamp(o[key]),pd.Timestamp(r['decision_et']))
if __name__=='__main__':unittest.main()
