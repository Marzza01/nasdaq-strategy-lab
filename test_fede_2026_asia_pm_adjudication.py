import json
import unittest
from datetime import datetime,timezone,timedelta
from fede_2026_asia_pm_adjudication import build,PUBLIC,index,direction_set,target_evidence,REVIEW_FIELDS
from fede_2026_asia_pm_expanded_target_path import DEFINITIONS

ORIGIN=datetime(2026,8,2,22,tzinfo=timezone.utc)

class AdjudicationTests(unittest.TestCase):
    def test_cohort_reproducible(self):
        report,packets=build()
        self.assertEqual(report,json.loads(PUBLIC.read_text(encoding="utf-8")))
        c=report["counts"]
        self.assertEqual((report["dates"],c["inversions"],c["decision_batches"],c["multi_candidate_batches"]),(132,2573,2135,353))
        self.assertEqual(c["manual_fields_unresolved"],2573*len(REVIEW_FIELDS))
        self.assertEqual(c["htf_conflict"],1771)
        self.assertEqual(c["with_both_structure_and_htf_conflict"],65)
        self.assertEqual(c["unreached_target_prices"],9860)
        for scope,expected in (("current",(633,1960,1953)),("current_plus_prior",(103,1531,1254))):
            for definition,n in zip(DEFINITIONS,expected):
                self.assertEqual(c[f"{scope}_{definition}_other_zone"],n)
                self.assertEqual(c.get(f"{scope}_{definition}_trigger",0),0)
        self.assertFalse(report["source_path_rule_adjudicated"])
        self.assertEqual((report["signals"],report["backtest_trades"]),(0,0))
        for day in packets:
            self.assertFalse(day["session_review_complete"])
            self.assertEqual([r["decision"] for r in day["records"]],sorted(r["decision"] for r in day["records"]))
            for r in day["records"]:
                self.assertEqual(set(r["manual"]),set(REVIEW_FIELDS))
                self.assertTrue(all(v is None for v in r["manual"].values()))
                self.assertIsNone(r["manual_evidence_as_of"])
                self.assertIsNone(r["selected_model"])
                self.assertFalse(r["execution_authorized"])

    def test_direction_conflict_and_unknown(self):
        self.assertEqual(direction_set([None,1,-1],1),"conflict")
        self.assertEqual(direction_set([None],1),"neither")
        self.assertEqual(direction_set([-1,None],1),"opposed_only")

    def test_duplicate_identity_rejected(self):
        r={"tf":1,"created":120,"decision":121,"direction":1,"model":None}
        with self.assertRaisesRegex(ValueError,"Duplicate inversion"):
            index([{"research_date":"2026-08-03","records":[r,r]}],"context")
        r=dict(r,model="M2")
        with self.assertRaisesRegex(ValueError,"promotion"):
            index([{"research_date":"2026-08-03","records":[r]}],"context")

    def test_other_zone_and_missing_history(self):
        z={"formed":(ORIGIN+timedelta(minutes=121)).isoformat(),"direction":-1,"lower":110,"upper":112}
        values={"1":{**{d:1 for d in DEFINITIONS},"single_zone":{d:z for d in DEFINITIONS}}}
        a=[{"price":115,"all_observed_unreached":True}]
        b=[{"price":115,"observed_unreached":True,"paths":{"current":values,"current_plus_prior":None}}]
        result=target_evidence(a,b,1,120,ORIGIN,1,100,102,105)
        self.assertEqual(result[0]["same_tf_single_zone_identity"]["current"],{d:"other_zone" for d in DEFINITIONS})
        self.assertIsNone(result[0]["same_tf_single_zone_identity"]["current_plus_prior"])
        with self.assertRaisesRegex(ValueError,"identity mismatch"):
            target_evidence(a,[],1,120,ORIGIN,1,100,102,105)
