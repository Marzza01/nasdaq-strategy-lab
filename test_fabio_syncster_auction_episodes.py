import json
import unittest
import pandas as pd
from fabio_syncster_auction_episodes import observe,OUT

class EpisodeTests(unittest.TestCase):
    def test_tied_final_prices_no_arbitrary_close(self):
        t=pd.Timestamp("2025-09-24T13:30Z")
        x=pd.DataFrame(dict(ts=[t,t,t+pd.Timedelta(minutes=1),t+pd.Timedelta(minutes=2)],price=[99.,100.,98.,100.],volume=[2,3,5,6]))
        r=observe(x,dict(val=100,vah=101))
        self.assertIsNone(r["minutes"][0]["close_price"])
        self.assertEqual(r["minutes"][0]["close_side"],"ambiguous")
        self.assertEqual(r["ambiguous_side_minutes"],1)
        self.assertEqual(len(r["return_inside"]),1)
        self.assertEqual(r,observe(x.iloc[::-1],dict(val=100,vah=101)))
        self.assertEqual(sum(r["volume"].values()),16)
        self.assertIsNone(r["manual_failed_auction"])

    def test_same_side_ties_and_volume_mismatch(self):
        t=pd.Timestamp("2025-09-24T13:30Z")
        x=pd.DataFrame(dict(ts=[t,t+pd.Timedelta(seconds=1),t+pd.Timedelta(seconds=1)],price=[100.,98.,99.],volume=[10,1,1]))
        r=observe(x,dict(val=100,vah=101))
        self.assertEqual(r["minutes"][0]["close_side"],"below")
        self.assertIsNone(r["minutes"][0]["close_price"])
        self.assertEqual(r["outside_close_without_majority_same_side_volume"],1)

    def test_archive(self):
        r=json.loads(OUT.read_text())
        self.assertTrue(r["quarantined"])
        self.assertFalse(r["eligible_for_backtest"])
        self.assertEqual(len(r["rows"]),12)
        self.assertEqual(sum(len(x["minutes"]) for x in r["rows"]),360)
        ambiguous={(x["target"],m["available_at"]) for x in r["rows"] for m in x["minutes"] if m["ambiguous_close_price"]}
        self.assertEqual(len(ambiguous),13)
        self.assertEqual(sum(x["ambiguous_side_minutes"] for x in r["rows"]),0)
        self.assertEqual(sum(len(x["return_inside"]) for x in r["rows"]),8)
        self.assertEqual(sum(x["outside_close_without_majority_same_side_volume"] for x in r["rows"]),5)
        for x in r["rows"]:
            self.assertIsNone(x["manual_acceptance"])
            self.assertEqual(sum(a["minutes"] for a in x["runs"]),30)
            self.assertEqual(sum(x["close_counts"].values()),30)
            for s in ("above","inside","below"):
                self.assertEqual(x["volume"][s],sum(m["volume"][s] for m in x["minutes"]))
            for a in x["return_inside"]:
                self.assertIsNone(a["source_failed_auction"])
