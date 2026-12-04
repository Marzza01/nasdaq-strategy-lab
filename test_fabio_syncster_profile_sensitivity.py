import json
import unittest
import pandas as pd
from fabio_syncster_profile_sensitivity import profile,session,OUT

class ProfileSensitivityTests(unittest.TestCase):
    def test_raw_rows_preserved_and_collapse_only_comparison(self):
        t=pd.date_range("2025-09-22T13:30Z",periods=390,freq="min")
        x=pd.DataFrame(dict(ts=t,symbol="NQ",price=100.,volume=1.,ask=100.25))
        x=pd.concat([x,x.iloc[:1]],ignore_index=True)
        r=session(x,"2025-09-22","2025-09-22T20:00Z")
        self.assertEqual(r["published_rows"]["volume"],391)
        self.assertEqual(r["exact_row_collapse_sensitivity"]["volume"],390)
        self.assertEqual(r["removed_record_count"],1)
        self.assertIsNone(r["published_rows"]["delta"])
        self.assertFalse(r["eligible_for_trade_signal"])
        with self.assertRaises(ValueError):session(x,"2025-09-22","2025-09-22T19:59Z")
        with self.assertRaises(ValueError):session(x[x.ts!=t[2]],"2025-09-22","2025-09-22T20:00Z")
    def test_grid_and_fractional_volume_rejected(self):
        for price,vol in [(100.1,1),(100,1.5)]:
            with self.assertRaises(ValueError):profile(pd.DataFrame(dict(price=[price],volume=[vol])))
    def test_archive_and_comparison(self):
        r=json.loads(OUT.read_text())
        self.assertEqual(r["summary"],dict(profiles=18,level_changes=10,poc_changes=2,comparison_count=16,area_direction_changes=0,overlap_status_changes=0))
        self.assertTrue(r["quarantined"])
        self.assertFalse(r["approved_for_backtest"] or r["approved_for_delta"])
        n=next(a for a in r["rows"] if a["symbol"]=="NQ" and a["session_date"]=="2025-09-30")
        self.assertEqual(n["published_rows"]["poc"],24780)
        self.assertEqual(n["exact_row_collapse_sensitivity"]["poc"],24765)
        for a in r["rows"]:
            self.assertEqual(a["published_rows"]["volume"]-a["exact_row_collapse_sensitivity"]["volume"],a["removed_volume"])
            for mode in ("published_rows","exact_row_collapse_sensitivity"):
                q=a[mode]
                self.assertLessEqual(q["val"],q["poc"])
                self.assertLessEqual(q["poc"],q["vah"])
                self.assertGreaterEqual(q["value_area_volume"],.68*q["volume"])
                self.assertIsNone(q["delta"])
        for a in r["comparisons"]:
            self.assertGreater(a["later"],a["earlier"])
            self.assertIsNone(a["manual_bias"])
