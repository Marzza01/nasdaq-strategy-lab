import json
import unittest
from datetime import datetime,timedelta,timezone
from fede_2026_asia_pm_expanded_target_path import (
    build,PUBLIC,prepare,path_counts,review_target,
)
from fede_2026_asia_pm_prior_htf import ObservedHistory

ORIGIN=datetime(2026,8,2,22,tzinfo=timezone.utc)
def bar(i,h,l,c):
    return {"timestamp":ORIGIN+timedelta(minutes=i),"open":c,"high":h,"low":l,"close":c}

class ExpandedTargetPathTests(unittest.TestCase):
    def test_reproducible_cohort(self):
        r,days=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["counts"],{"dates":132,"dates_with_full_prior":128,
            "inversions":2573,"inversions_prior_unavailable":80,
            "inversions_without_target":16,"target_price_inversions":14819,
            "observed_unreached_target_price_inversions":9860})
        self.assertEqual([v["same_tf_single"] for v in r["unreached_path_counts"]["current"].values()],[633,1960,1953])
        self.assertEqual([v["same_tf_single"] for v in r["unreached_path_counts"]["current_plus_prior"].values()],[103,1531,1254])
        self.assertEqual([v["count_changed"] for v in r["same_tf_history_sensitivity"].values()],[9190,4454,5348])
        for day in days:
            for x in day["records"]:
                self.assertIsNone(x["selected_target"])
                self.assertIsNone(x["selected_timeframe"])
                self.assertIsNone(x["visual_clarity"])
                self.assertIsNone(x["model"])
                self.assertFalse(x["execution_authorized"])
                for t in x["targets"]:
                    cur=t["paths"]["current"]
                    prior=t["paths"]["current_plus_prior"]
                    self.assertEqual(set(cur),{"1","2","3","5","15"})
                    self.assertEqual(prior is not None,x["prior_full_session_available"])
                    for k,v in cur.items():
                        for definition in ("geometric","untouched","far_edge_not_reached"):
                            self.assertEqual(v["single_zone"][definition] is not None,v[definition]==1)
                            if prior is not None:
                                self.assertLessEqual(v[definition],prior[k][definition])
                        self.assertLessEqual(v["untouched"],v["geometric"])
                        self.assertLessEqual(v["far_edge_not_reached"],v["geometric"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
        self.assertFalse(r["source_rule_adjudicated"])
        self.assertFalse(r["raw_prices_published"])

    def test_formation_and_lifecycle_causal(self):
        bars=[bar(0,104,99,103),bar(1,105,104,104),bar(2,104,101,103),bar(3,104,99,103)]
        h=ObservedHistory({b["timestamp"]:b for b in bars})
        z={"tf":1,"direction":1,"lower":100,"upper":102,"formed":ORIGIN+timedelta(minutes=1)}
        p=prepare([z],h,ORIGIN+timedelta(minutes=4))
        self.assertEqual(p[0]["first_touch"],ORIGIN+timedelta(minutes=3))
        self.assertEqual(p[0]["first_edge"],ORIGIN+timedelta(minutes=4))
        for minute,counts in ((0,(0,0,0)),(1,(1,1,1)),(2,(1,1,1)),(3,(1,0,1)),(4,(1,0,0))):
            result=path_counts(p,99,103,ORIGIN+timedelta(minutes=minute))
            self.assertEqual(tuple(result[k] for k in ("geometric","untouched","far_edge_not_reached")),counts)
        self.assertEqual(path_counts(p,102,104,ORIGIN+timedelta(minutes=4))["geometric"],0)
        with self.assertRaises(ValueError):
            path_counts(p,100,100,ORIGIN)

    def test_gap_edge_does_not_prove_touch(self):
        bars=[bar(0,104,103,103),bar(1,99,98,99)]
        h=ObservedHistory({b["timestamp"]:b for b in bars})
        z={"tf":1,"direction":1,"lower":100,"upper":102,"formed":ORIGIN+timedelta(minutes=1)}
        p=prepare([z],h,ORIGIN+timedelta(minutes=2))
        self.assertIsNone(p[0]["first_touch"])
        result=path_counts(p,99,103,ORIGIN+timedelta(minutes=2))
        self.assertEqual((result["geometric"],result["untouched"],result["far_edge_not_reached"]),(1,1,0))

    def test_target_flags_and_future_reference(self):
        bars=[bar(0,101,99,100),bar(1,104,99,100),bar(2,101,99,100)]
        h=ObservedHistory({b["timestamp"]:b for b in bars})
        t={"price":103,"references":[{"source":"current","reference":{"side":1,"price":103,"available":0},
                                    "observed_reached":False}],"all_observed_unreached":True}
        self.assertTrue(review_target(t,bars,h,1,1))
        with self.assertRaisesRegex(ValueError,"reach mismatch"):
            review_target(t,bars,h,2,1)
        t["references"][0]["reference"]["available"]=2
        with self.assertRaisesRegex(ValueError,"Future"):
            review_target(t,bars,h,1,1)
