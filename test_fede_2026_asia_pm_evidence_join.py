import copy
import json
import unittest
from fede_2026_asia_pm_evidence_join import (
    build, join, index, merged_targets, LOCAL, INPUTS, PUBLIC, CONFIGS,
)

class AsiaEvidenceJoinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs={k:json.loads((LOCAL/v).read_text(encoding="utf-8")) for k,v in INPUTS.items()}
        cls.day=next(d["research_date"] for d in cls.inputs["base"] if any(l["pairs"] for l in d["levels"]))

    def subset(self):
        return {k:copy.deepcopy([d for d in v if d["research_date"]==self.day]) for k,v in self.inputs.items()}

    def test_real_inventory_reproducible(self):
        r,rows=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["counts"],{
            "associations":1174,"current_or_prior_poi":1071,"both_poi_inventories":462,
            "any_first_observed_poi_contact":220,"fixed_and_swing_observed":341,
            "fixed_only_observed":19,"swing_only_observed":687,
            "swing_prior_fixed_unavailable":15,"swing_prior_fixed_known_not_one_sided":672,
            "unreached_merged_target":1174,"merged_target_price_associations":7694,
            "merged_unreached_target_price_associations":5189,"shared_target_prices":970,
            "shared_target_reach_disagreement":7,"prior_only_unreached_without_path":2130,
            "poi_unreached_and_swing_prior":940,"poi_unreached_swing_prior_and_fixed":318,
            "poi_unreached_swing_prior_single_untouched_current_path":260,
            "distinct_inversions":1065,"paired_sweep_clocks":150,
            "inversions_with_multiple_level_references":109,
            "paired_sweep_clocks_with_tied_earliest_associations":21})
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
        self.assertFalse(r["raw_prices_published"])
        for row in rows:
            self.assertEqual((row["m1"],row["m2"],row["m3"]),("unresolved",)*3)
            self.assertIsNone(row["trade_already_taken"])
            self.assertIsNone(row["day_conditions_good"])
            self.assertIsNone(row["selected_poi"])
            self.assertIsNone(row["selected_target"])
            self.assertFalse(row["execution_authorized"])
            self.assertEqual(len(row["swing_states"]),len(CONFIGS))

    def test_identity_not_position(self):
        a=self.subset()
        expected=join(a)
        for kind,days in a.items():
            for d in days:
                for k in ("levels","observations","configurations","records"):
                    if k in d:
                        d[k].reverse()
                        for row in d[k]:
                            if "pairs" in row:
                                row["pairs"].reverse()
                            for rec in row.get("records",[]):
                                rec["pairs"].reverse()
        self.assertEqual(join(a),expected)

    def test_duplicate_missing_and_mismatched_identity(self):
        a=self.subset()
        a["current_poi"][0]["records"].append(a["current_poi"][0]["records"][0])
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            join(a)
        a=self.subset()
        a["prior_htf"][0]["records"].pop()
        with self.assertRaisesRegex(ValueError,"mismatch"):
            join(a)
        a=self.subset()
        a["current_poi"][0]["records"][0]["direction"]*=-1
        with self.assertRaisesRegex(ValueError,"POI event mismatch"):
            join(a)

    def test_reject_missing_config_and_future_swing(self):
        a=self.subset()
        a["swing_smt"][0]["configurations"].pop()
        with self.assertRaisesRegex(ValueError,"Missing swing config"):
            join(a)
        a=self.subset()
        x=next(x for c in a["swing_smt"][0]["configurations"] for r in c["records"] for x in r["pairs"] if x["matched"])
        x["matched"][0]["available_minute"]=x["decision"]+1
        with self.assertRaisesRegex(ValueError,"Noncausal"):
            join(a)

    def test_reject_unverified_selection(self):
        a=self.subset()
        a["prior_htf"][0]["records"][0]["selected_target"]=100
        with self.assertRaisesRegex(ValueError,"Unexpected POI promotion"):
            join(a)

    def test_target_conflicts_and_no_path_inheritance(self):
        cur=[{"price":100,"references":[{"reached_since_available":False}],
              "all_references_unreached":True,"path":{"1":{"untouched":1}}}]
        prior=[{"price":100,"refs":[{"reached_in_observed_bars":True}],"all_observed_unreached":False},
               {"price":110,"refs":[{"reached_in_observed_bars":False}],"all_observed_unreached":True}]
        a,b=merged_targets(cur,prior)
        self.assertFalse(a["all_observed_unreached"])
        self.assertTrue(a["has_current_path_review"])
        self.assertTrue(b["all_observed_unreached"])
        self.assertFalse(b["has_current_path_review"])
        self.assertIsNone(b["sources"][0]["path"])
        cur[0]["all_references_unreached"]=False
        with self.assertRaisesRegex(ValueError,"Inconsistent"):
            merged_targets(cur,prior)
