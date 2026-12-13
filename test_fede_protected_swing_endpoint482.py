import unittest,json
import pandas as pd
from fede_protected_swing_endpoint482 import endpoint,build,OUT,LOCAL
class EndpointTests(unittest.TestCase):
 def test_repeated_extreme_and_breach(self):
    t=pd.date_range('2026-10-07 10:25',periods=4,freq='min',tz='America/New_York')
    b=pd.DataFrame({'high':[4,5,5,6],'low':[1,1,1,1],'close':[2,3,3,4]},index=t)
    e,p=endpoint(b,t[1],t[2],t[-1]+pd.Timedelta(minutes=1),'high')
    self.assertEqual(p,5)
    self.assertFalse(e['penetration_bar_is_interval_extreme'])
    self.assertFalse(e['interval_extreme_unbreached_through_decision'])
    self.assertEqual(e['first_later_equal_touch'],t[3].isoformat())
    self.assertIsNone(e['first_later_strict_close'])
    with self.assertRaises(ValueError): endpoint(b.drop(t[1]),t[1],t[2],t[-1]+pd.Timedelta(minutes=1),'high')
 @classmethod
 def setUpClass(cls): cls.r=build()
 def test_reproducible(self): self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_charts_and_no_promotion(self):
    import xml.etree.ElementTree as ET
    self.assertEqual(self.r['summary']['local_charts'],4)
    for c in self.r['cases']:
     self.assertIsNone(c['stop_reference'])
     self.assertIsNone(c['source_protected_swing'])
     for chart in c['local_charts']: self.assertEqual(ET.parse(LOCAL/chart['file']).getroot().tag,'{http://www.w3.org/2000/svg}svg')
if __name__=='__main__':unittest.main()
