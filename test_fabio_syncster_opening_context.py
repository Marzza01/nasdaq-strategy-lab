import json,unittest
import pandas as pd
from fabio_syncster_opening_context import review,OUT

class OpeningContextTests(unittest.TestCase):
    def test_causal_range_and_cutoff(self):
        t=pd.date_range("2025-09-29T13:30Z",periods=91,freq="min")
        x=pd.DataFrame(dict(ts=t,symbol="NQ",price=[100.]*15+[101.]*75+[999.],volume=1.,ask=101.))
        prior=dict(reference_available_at="2025-09-26T20:00Z",prior_dates=["2025-09-25","2025-09-26"],published_rows=dict(daily=[dict(val=99,vah=100)],composite=dict(val=98,vah=101)))
        r=review(x,"2025-09-29",15,prior)
        self.assertEqual(r["high"],100)
        self.assertEqual(r["outside_close_counts"],{"above":75})
        self.assertEqual(r,review(x.iloc[:-1],"2025-09-29",15,prior))
        self.assertIsNone(r["ivb_bias"])
        with self.assertRaises(ValueError):review(x.drop(2),"2025-09-29",15,prior)
        prior["reference_available_at"]="2025-09-29T14:00Z"
        with self.assertRaises(ValueError):review(x,"2025-09-29",15,prior)

    def test_archive(self):
        r=json.loads(OUT.read_text())
        self.assertTrue(r["quarantined"])
        self.assertFalse(r["eligible_for_backtest"])
        self.assertEqual(len(r["rows"]),18)
        self.assertEqual(len({(x["target"],x["duration"]) for x in r["rows"]}),15)
        for x in r["rows"]:
            self.assertEqual(sum(x["outside_close_counts"].values()),90-x["duration"])
            for k in ("opening_vs_last","opening_vs_composite"):
                self.assertEqual(sum(x[k].values()),x["opening"]["volume"])
            self.assertIsNone(x["opening"]["delta"])
            self.assertIsNone(x["ivb_bias"])
            self.assertIsNone(x["ivb_projection"])
            for v in x["first_closed_minute_outside"].values():
                if v:self.assertGreater(pd.Timestamp(v),pd.Timestamp(x["available_at"]))
        z=[x for x in r["rows"] if x["target"]=="2025-09-29"]
        self.assertEqual([x["outside_close_counts"].get("above",0) for x in z],[75,15,0])
        self.assertEqual([len(x["return_inside_range"]) for x in z],[0,5,0])
