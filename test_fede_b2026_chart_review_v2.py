import unittest
from types import SimpleNamespace
import pandas as pd
from fede_b2026_chart_review_v2 import local_bounds,svg_chart
class ChartReviewV2Tests(unittest.TestCase):
 def fixture(self):
  e=SimpleNamespace(trading_date='2026-11-28',window='ny_am_0930_1100',candidate_timeframe_minutes=1,fvg_lower=100.1,fvg_upper=100.3,level_price=100.5,inversion_close=100.25,candidate_target_price=90.0,candidate_target_name='far_low',level_name='prev_week_high',sweep_available_at='2026-11-28T09:40:00-04:00',ifvg_available_at='2026-11-28T09:42:00-04:00')
  b=pd.DataFrame([{'low':99.5,'high':100.7,'open':99.8,'close':100.2,'timestamp_local':'2026-11-28T13:40:00Z'},{'low':99.9,'high':100.6,'open':100.2,'close':100.4,'timestamp_local':'2026-11-28T13:41:00Z'}])
  return e,b
 def test_distant_target_does_not_compress_local_zoom(self):
  e,b=self.fixture();lo,hi=local_bounds(e,b);self.assertLess(lo,99.5);self.assertGreater(hi,100.7);self.assertGreater(lo,90.0)
 def test_distant_target_is_labeled_off_scale(self):
  e,b=self.fixture();s=svg_chart(e,b);self.assertIn('OFF-SCALE',s);self.assertIn('far_low',s);self.assertIn('90.00',s)
 def test_local_target_is_drawn_in_range(self):
  e,b=self.fixture();e.candidate_target_price=99.75;s=svg_chart(e,b);self.assertIn('Primary target proxy far_low',s);self.assertNotIn('OFF-SCALE',s)
if __name__=='__main__':unittest.main()
