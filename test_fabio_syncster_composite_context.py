import json
import unittest
import pandas as pd
from fabio_syncster_composite_context import compare, OUT

def fixture():
    frames=[]
    for date,price in (("2025-09-22",100.),("2025-09-23",100.25),("2025-09-24",100.5)):
        t=pd.date_range(date+"T13:30Z",periods=390,freq="min")
        frames.append(pd.DataFrame(dict(ts=t,symbol="NQ",price=price,volume=1.,ask=price+.25)))
    return pd.concat(frames,ignore_index=True)

class CompositeContextTests(unittest.TestCase):
    def test_causal_partition_and_future_exclusion(self):
        raw=fixture()
        dates=["2025-09-22","2025-09-23"]
        r=compare(raw,dates,"2025-09-24")
        a=r["published_rows"]
        self.assertEqual(a["composite"]["volume"],780)
        self.assertEqual(a["opening_volume"],30)
        self.assertEqual(a["opening_against_last"],dict(below=0,inside=0,above=30))
        self.assertEqual(a["opening_against_composite"],dict(below=0,inside=0,above=30))
        future=raw.ts>=pd.Timestamp("2025-09-24T14:00Z")
        raw.loc[future,"price"]=99999
        self.assertEqual(r,compare(raw,dates,"2025-09-24"))
        self.assertFalse(r["eligible_for_backtest"])
    def test_invalid_dates_and_coverage(self):
        x=fixture()
        for dates in (["2025-09-22","2025-09-24"],["2025-09-22","2025-09-22"],["2025-09-23","2025-09-22"]):
            with self.assertRaises(ValueError):compare(x,dates,"2025-09-24")
        with self.assertRaises(ValueError):compare(x.iloc[1:],["2025-09-22","2025-09-23"],"2025-09-24")
    def test_archive(self):
        r=json.loads(OUT.read_text())
        self.assertTrue(r["quarantined"])
        self.assertEqual(len(r["rows"]),6)
        a=r["rows"][2]["published_rows"]
        self.assertEqual(a["adjacent_overlap_points"],[98.,44.25])
        self.assertEqual(a["all_session_common_overlap_points"],0)
        for row in r["rows"]:
            self.assertTrue(all(d<row["target"] for d in row["prior_dates"]))
            self.assertIsNone(row["manual_merge"])
            self.assertIsNone(row["manual_acceptance"])
            for mode in ("published_rows","exact_row_collapse_sensitivity"):
                q=row[mode]
                self.assertEqual(q["composite"]["volume"],sum(d["volume"] for d in q["daily"]))
                self.assertEqual(sum(q["opening_against_last"].values()),q["opening_volume"])
                self.assertEqual(sum(q["opening_against_composite"].values()),q["opening_volume"])
                self.assertIsNone(q["opening_delta"])
        a=r["rows"][0]["published_rows"]
        self.assertEqual(a["opening_against_last"],dict(below=28038,inside=41484,above=0))
        self.assertEqual(a["opening_against_composite"],dict(below=65865,inside=3657,above=0))
