import json
import unittest
from datetime import datetime,timedelta,timezone
from fede_2026_asia_pm_delivery_chronology import build,PUBLIC,phase,first_contact,review,PHASES
from fede_2026_asia_pm_prior_htf import ObservedHistory

ORIGIN=datetime(2026,8,2,22,tzinfo=timezone.utc)
def bar(i,h,l,c):
    return {"timestamp":ORIGIN+timedelta(minutes=i),"open":c,"high":h,"low":l,"close":c}

class DeliveryChronologyTests(unittest.TestCase):
    def test_phases_and_cutoff(self):
        self.assertEqual([phase(t,2,5,9) for t in (2,3,5,8,9)],list(PHASES))
        for t in (0,10):
            with self.assertRaises(ValueError): phase(t,2,5,9)

    def test_contact_only_after_formation_and_before_cutoff(self):
        bars=[bar(0,104,99,103),bar(1,105,104,104),bar(2,104,101,103),bar(3,104,99,103)]
        z={"tf":5,"direction":1,"formed":ORIGIN+timedelta(minutes=1),"lower":100,"upper":102}
        self.assertIsNone(first_contact(bars,z,ORIGIN,0,2))
        self.assertEqual(first_contact(bars,z,ORIGIN,0,3),3)
        self.assertEqual(first_contact(bars,z,ORIGIN,3,4),4)
        self.assertEqual(first_contact(bars,z,ORIGIN,0,3),first_contact(bars[:3],z,ORIGIN,0,3))

    def test_same_close_not_strict_and_postformation_identity(self):
        bars=[bar(0,104,103,103),bar(1,104,101,103),bar(2,105,104,104),
              bar(3,104,101,103),bar(4,104,101,103)]
        z={"tf":5,"direction":1,"formed":ORIGIN,"lower":100,"upper":102}
        history=ObservedHistory({b["timestamp"]:b for b in bars})
        liq=[{"name":"proxy","available":0,"penetration":2,"reclaim":2}]
        run={"start":1,"available":3}
        r=review(bars,[z],history,liq,[z],run,3,5,1)
        self.assertTrue(r["same_close_availability"])
        self.assertFalse(r["reclaim_before_poi"])
        self.assertFalse(r["poi_before_reclaim"])
        self.assertTrue(r["both_strictly_before_formation"])
        self.assertEqual(r["contacts"][0]["first_contact_after_formation"],4)
        with self.assertRaisesRegex(ValueError,"identity mismatch"):
            review(bars,[z],history,liq,[],run,3,5,1)
        with self.assertRaisesRegex(ValueError,"noncausal"):
            review(bars,[z],history,liq,[z],dict(run,available=4),3,5,1)

    def test_reproduce(self):
        r,days=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["dates"],132)
        self.assertEqual(r["counts"],{"inversions":2573,"with_run_to_decision_contact":2348,
            "with_contact_by_formation":2263,"with_contact_strictly_before_formation":2193,
            "with_newly_included_preformation_contact":654,"with_reclaim":1797,
            "with_reclaim_by_formation":1343,"reclaim_before_poi":1201,"poi_before_reclaim":866,
            "same_close_availability":193,"both_strictly_before_formation":1074,
            "both_strictly_before_decision":1574,
            "with_any_cisd_level_strictly_before_decision_after_freeze":1997,
            "with_ordered_reclaim_poi_and_prior_cisd_level":818})
        for k,v in r["counts"].items():
            self.assertEqual(v,sum(g[k] for g in r["by_archived_link"].values()))
        for day in days:
            for row in day["records"]:
                self.assertFalse(row["execution_authorized"])
                self.assertIsNone(row["selected_model"])
                self.assertIsNone(row["selected_poi"])
                self.assertIsNone(row["selected_liquidity"])
                self.assertLessEqual(row["run_known_by"],row["created"])
                for z in row["contacts"]:
                    self.assertLess(row["run_start"],z["first_contact_in_run_to_decision"])
                    self.assertLessEqual(z["first_contact_in_run_to_decision"],row["decision"])
                for x in row["reclaims"]:
                    self.assertLess(x["available"],x["penetration"])
                    self.assertLessEqual(x["penetration"],x["reclaim"])
        self.assertFalse(r["source_rules_adjudicated"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
