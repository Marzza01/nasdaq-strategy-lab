import json
import unittest
from datetime import datetime, timedelta, timezone
from fede_2026_asia_pm_preinversion_path import build,PUBLIC,trigger_relation,classify_path,ANCHORS
from fede_2026_asia_pm_expanded_target_path import DEFINITIONS

ORIGIN=datetime(2026,8,2,22,tzinfo=timezone.utc)

class PreinversionTests(unittest.TestCase):
    def test_reproducible(self):
        r,days=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["dates"],132)
        self.assertEqual(r["counts"],{"inversions":2573})
        for anchor,n,paired,expected,extended in zip(ANCHORS,(9217,10131,9985),(9122,9992,9848),
                ((123,1129,778),(86,319,327),(41,233,228)),((15,928,528),(18,281,259),(4,199,174))):
            a=r["anchor_stats"][anchor]["current"]
            b=r["anchor_stats"][anchor]["current_plus_prior"]
            self.assertEqual((a["frozen_prices"],b["frozen_prices"]),(n,paired))
            self.assertEqual(tuple(a[d+"_inversions_with_full_trigger_single"] for d in DEFINITIONS),expected)
            self.assertEqual(tuple(b[d+"_inversions_with_full_trigger_single"] for d in DEFINITIONS),extended)
            for x in (a,b):
                self.assertEqual(sum(x.get("relation_"+k,0) for k in ("full_zone","partial_zone","excluded")),x["frozen_prices"])
                for d in DEFINITIONS:
                    self.assertEqual(sum(x.get(d+"_"+k,0) for k in ("not_single","trigger","other_zone")),x["frozen_prices"])
        for day in days:
            for row in day["records"]:
                self.assertFalse(row["execution_authorized"])
                self.assertIsNone(row["selected_model"])
                self.assertIsNone(row["selected_target"])
                for name,v in row["anchors"].items():
                    self.assertLessEqual(row["created"],v["available_minute"])
                    self.assertLess(v["available_minute"],row["decision"])
                    for t in v["targets"]:
                        for path in t["paths"].values():
                            if path is None: continue
                            if path["relation"]=="excluded":
                                self.assertNotIn("trigger",path["single_identity"].values())
                if row["tf"]==1:
                    self.assertEqual(row["anchors"]["inversion_bar_start"],row["anchors"]["last_minute_before_close"])
        self.assertTrue(r["cohort_conditioned_on_later_historical_inversion"])
        self.assertFalse(r["source_path_rule_adjudicated"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))

    def test_full_partial_excluded_both_directions(self):
        for start,target,direction,expected in ((99,103,1,"full_zone"),(101,103,1,"partial_zone"),
                (99,100,1,"excluded"),(102,104,1,"excluded"),(103,99,-1,"full_zone"),
                (101,99,-1,"partial_zone"),(103,102,-1,"excluded"),(100,98,-1,"excluded")):
            self.assertEqual(trigger_relation(start,target,direction,100,102),expected)
        with self.assertRaises(ValueError):
            trigger_relation(103,99,1,100,102)

    def test_lifecycle_and_future_zone(self):
        z={"formed":ORIGIN,"direction":-1,"lower":100,"upper":102,
            "first_touch":ORIGIN+timedelta(minutes=2),"first_edge":ORIGIN+timedelta(minutes=3)}
        future=dict(z,formed=ORIGIN+timedelta(minutes=5),lower=103,upper=104)
        trigger=(ORIGIN,-1,100,102)
        a=classify_path([z,future],99,105,ORIGIN+timedelta(minutes=1),trigger,1)
        self.assertEqual(a["single_identity"],{d:"trigger" for d in DEFINITIONS})
        self.assertEqual(a,classify_path([z],99,105,ORIGIN+timedelta(minutes=1),trigger,1))
        b=classify_path([z],99,105,ORIGIN+timedelta(minutes=2),trigger,1)
        self.assertEqual(b["single_identity"]["untouched"],"not_single")
        self.assertEqual(b["single_identity"]["far_edge_not_reached"],"trigger")
        self.assertEqual(classify_path([z],103,105,ORIGIN,trigger,1)["relation"],"excluded")
        with self.assertRaisesRegex(ValueError,"Trigger identity"):
            classify_path([z,z],99,105,ORIGIN,trigger,1)
