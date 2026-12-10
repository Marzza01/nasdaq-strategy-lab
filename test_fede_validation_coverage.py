import unittest,json
from datetime import date
import pandas as pd
from fede_validation_coverage import utc_window,session_row,build,PUBLIC

class CoverageTests(unittest.TestCase):
    def test_dst_canonical_clock(self):
        a=utc_window(date(2026,10,30),"ny_am_0930_1100")
        b=utc_window(date(2026,11,2),"ny_am_0930_1100")
        self.assertEqual(a[1].hour,13);self.assertEqual(b[1].hour,14)
        self.assertEqual(utc_window(date(2026,11,2),"asia_pm_2000_2130")[1].day,3)
    def test_full_prefix_and_window_distinct(self):
        day=date(2026,10,1);w="ny_am_0930_1100";p,s,e=utc_window(day,w)
        h=pd.date_range(p,e,freq="30s",inclusive="left");m=pd.date_range(p,e,freq="min",inclusive="left")
        r=session_row(day,w,h[1:],m,m,m)
        self.assertTrue(r["complete_operating_30s"]);self.assertFalse(r["complete_context_and_operating_30s"])
        self.assertFalse(r["untouched_holdout_eligible"])
        r=session_row(day,w,h,m,m[1:],m)
        self.assertTrue(r["complete_context_and_operating_mapped_ohlcv"])
        self.assertFalse(r["complete_context_and_operating_exact_ohlcv"])
    def test_published_report_no_holdout_promotion(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["untouched_holdout_windows"],0)
        self.assertFalse(r["historical_performance_validated"])
        self.assertFalse(r["execution_authorized"])
        self.assertTrue(all(not x["untouched_holdout_eligible"] for x in r["rows"]))
        self.assertGreater(len(r["rows"]),0)
