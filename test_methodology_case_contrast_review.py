import json
import unittest
import pandas as pd
from methodology_case_contrast_review import fede_cases,horizontal,OUT,R

class CaseContrastTests(unittest.TestCase):
    def test_fede_cohort_and_priority(self):
        d=json.loads((R/"fede_integrated_case_review_2026-12-03.json").read_text())["rows"]
        c=pd.read_csv(R/"fede_b2026_priority_chronology_audit_2026-11-30.csv").to_dict("records")
        rows=fede_cases(d,c)
        self.assertEqual(rows,json.loads(OUT.read_text())["fede"])
        self.assertEqual(len(rows),7)
        self.assertEqual([r["event_id"].split("|")[0] for r in rows if r["review_priority_only"]],["2026-10-07"])
        self.assertFalse(any(r["eligible_for_backtest"] for r in rows))
        with self.assertRaises(ValueError):fede_cases(d,c[:-1])
    def test_signed_delta_and_future_exclusion(self):
        t=pd.date_range("2026-11-09T15:00Z",periods=3,freq="s")
        x=pd.DataFrame(dict(ts=t,price=[100.,101.,102.],volume=[5,2,999],bid_sz=[5,0,0],ask_sz=[0,2,999],symbol=["NQZ6"]*3))
        for k in ("volume","bid_sz","ask_sz"):x[k]=x[k].astype("uint64")
        r=horizontal(x,t[0],t[2])
        self.assertEqual(r["delta"],-3)
        self.assertEqual(r["max_delta_level"]["delta"],2)
        self.assertEqual(r["min_delta_level"]["delta"],-5)
        self.assertEqual(r,horizontal(x.iloc[:2],t[0],t[2]))
        self.assertIsNone(r["book_absorption"])
    def test_real_horizontal_archive(self):
        a=json.loads(OUT.read_text())["fabio"]
        self.assertEqual([r["delta"] for r in a],[-368,-330,231])
        self.assertEqual([r["volume"] for r in a],[14516,12318,10133])
        self.assertEqual([r["max_delta_level"]["delta"] for r in a],[245,50,45])
        self.assertFalse(any(r["source_validated"] for r in a))
