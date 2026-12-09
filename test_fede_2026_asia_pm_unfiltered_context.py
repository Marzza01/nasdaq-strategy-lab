import json
import unittest
from datetime import datetime, timedelta, timezone
from fede_2026_asia_pm_unfiltered_context import (
    build, PUBLIC, liquidity_context, poi_context, smt_context,
)
from fede_2026_asia_pm_prior_htf import ObservedHistory

ORIGIN=datetime(2026,8,2,22,tzinfo=timezone.utc)
def bar(i,h=102,l=98,c=100):
    return {"timestamp":ORIGIN+timedelta(minutes=i),"open":c,"high":h,"low":l,"close":c}

class UnfilteredContextTests(unittest.TestCase):
    def test_reproduce(self):
        r,days=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["dates"],132)
        self.assertEqual(r["counts_by_archived_link"],{
            "linked":{"inversions":1065,"with_frozen_reference_reclaim":1027,
                "with_reclaim_after_formation":420,"with_poi_contact":917,
                "with_first_observed_poi_contact":129,"with_swing_prior":728,
                "smt_unavailable":58,"with_observed_unreached_target":1065,
                "with_reclaim_poi_unreached_target":879,
                "with_reclaim_poi_unreached_target_swing_prior":612},
            "unlinked":{"inversions":1508,"with_frozen_reference_reclaim":770,
                "with_reclaim_after_formation":282,"with_poi_contact":1370,
                "with_first_observed_poi_contact":219,"with_swing_prior":987,
                "smt_unavailable":74,"with_observed_unreached_target":1486,
                "with_reclaim_poi_unreached_target":699,
                "with_reclaim_poi_unreached_target_swing_prior":513}})
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
        self.assertFalse(r["source_rules_adjudicated"])
        self.assertFalse(r["raw_prices_published"])
        for day in days:
            for x in day["records"]:
                self.assertFalse(x["execution_authorized"])
                self.assertIsNone(x["model"])
                self.assertIsNone(x["selected_poi"])
                self.assertIsNone(x["selected_target"])
                self.assertEqual(len(x["swing_smt"]),9)
                for l in x["liquidity"]:
                    self.assertLessEqual(l["available"],x["created"])
                    self.assertLessEqual(l["penetration"],l["reclaim"])
                    self.assertLessEqual(l["reclaim"],x["decision"])

    def test_frozen_refs_and_future_reclaim(self):
        bars=[bar(0),bar(1,104,98,103),bar(2,104,98,100),bar(3)]
        levels=[{"level":"known","side":1,"price":103,"available_minute":0},
                {"level":"future","side":1,"price":103,"available_minute":2}]
        self.assertEqual(liquidity_context(bars,levels,[],1,2,-1),[])
        r=liquidity_context(bars,levels,[],1,3,-1)
        self.assertEqual(len(r),1)
        self.assertEqual(r[0]["name"],"known")
        self.assertTrue(r[0]["reclaimed_after_formation"])
        self.assertEqual(r,liquidity_context(bars[:3],levels,[],1,3,-1))

    def test_poi_formed_before_and_contact_by_cut(self):
        bars=[bar(0,105,104,104),bar(1,105,104,104),bar(2,104,101,103),bar(3,104,99,103)]
        h=ObservedHistory({b["timestamp"]:b for b in bars})
        a={"tf":5,"direction":1,"formed":ORIGIN+timedelta(minutes=1),"lower":100,"upper":102}
        b=dict(a,formed=ORIGIN+timedelta(minutes=3))
        self.assertEqual(poi_context(bars,[a,b],h,1,2,1),[])
        found=poi_context(bars,[a,b],h,1,3,1)
        self.assertEqual(len(found),1)
        self.assertTrue(found[0]["first_observed_contact_after_formation"])
        self.assertFalse(found[0]["far_edge_by_decision"])

    def test_smt_cutoff_and_missing(self):
        def e(m,side="low"):
            return {"available_at_utc":(ORIGIN+timedelta(minutes=m)).isoformat(),"pivot_side":side}
        events={"a":[e(1),e(4,"high"),e(5)],"b":[e(3)],"c":None,"d":[e(6)]}
        self.assertEqual(smt_context(events,ORIGIN,2,5,1),
            {"a":"same_only","b":"prior","c":"unavailable","d":"not_observed"})
