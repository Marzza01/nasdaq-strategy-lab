import json
import unittest
import pandas as pd
from fede_oct07_opening_opportunity_review import replay,OUT

class OpeningReviewTests(unittest.TestCase):
    def test_archive_counts(self):
        r=json.loads(OUT.read_text())
        s=r["summary"]
        self.assertEqual(s["earlier_inversions"],16)
        self.assertEqual(s["earlier_by_tf"],{"1":8,"2":4,"3":2,"5":2})
        self.assertEqual(s["earlier_formed_in_window"],12)
        self.assertEqual(s["earlier_distinct_close_times"],11)
        self.assertEqual(s["earlier_local_pivot_reclaims"],13)
        earlier=[a for a in r["inversions"] if a["before_selected_decision"]]
        self.assertEqual(sum(a["direction"]==1 for a in earlier),12)
        self.assertEqual(sum(a["direction"]==-1 for a in earlier),4)
        self.assertFalse(r["earlier_manipulation_absence_verified"])
        self.assertFalse(r["eligible_for_backtest"])
        self.assertEqual(len([x for x in r["local_pivot_reclaims"] if x["price"]==31276]),2)
    def test_archive_causality(self):
        r=json.loads(OUT.read_text())
        for x in r["inversions"]:
            self.assertLess(pd.Timestamp(x["formed_et"]),pd.Timestamp(x["available_et"]))
            self.assertLessEqual(pd.Timestamp(x["available_et"]),pd.Timestamp(r["cut"]))
            self.assertFalse(x["eligible_for_backtest"])
        for x in r["local_pivot_reclaims"]:
            self.assertLess(pd.Timestamp(x["pivot_et"]),pd.Timestamp(x["confirmed_et"]))
            self.assertLess(pd.Timestamp(x["confirmed_et"]),pd.Timestamp(x["penetration_available_et"]))
            self.assertIsNone(x["source_liquidity_selected"])
    def test_future_exclusion_and_missing_minute(self):
        t=pd.date_range("2026-10-07T13:30Z",periods=7,freq="min")
        x=pd.DataFrame(dict(open=[100,101,105,103,99,102,999],high=[101,103,106,104,100,103,1000],low=[99,100,104,102,98,101,998],close=[100,102,105,103,99,102,999]),index=t)
        r=replay(x,t[0],t[6],t[0])
        self.assertEqual(r,replay(x.iloc[:6],t[0],t[6],t[0]))
        self.assertTrue(any(a["direction"]==-1 and a["available_et"]==t[5].isoformat() for a in r["inversions"]))
        with self.assertRaises(ValueError):replay(x.drop(t[1]),t[0],t[6],t[0])
