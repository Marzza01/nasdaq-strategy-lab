import unittest,json
from copy import deepcopy
from fede_2026_aug20_illustration_label import build,summarize,ROOT,V,C,S,EXPECTED,CAP_HASH,PUBLIC

def inputs():
    return [json.loads((ROOT/"reports"/p).read_text(encoding="utf-8-sig")) for p in (V,C,S)]

class IllustrationTests(unittest.TestCase):
    def test_exact_source_and_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["illustration"]["narrated_model_label"],"M1")
        self.assertEqual(r["illustration_labels_added"],1)
        self.assertEqual(r["source_assertions_added"],0)
    def test_label_does_not_adjudicate(self):
        r=summarize(*inputs(),EXPECTED,CAP_HASH)
        for k in ("source_decision_model","source_actual_execution","source_opportunity_state","source_selected_gap","source_selected_poi"):
            self.assertIsNone(r[k])
        for k in ("m3_prior_entry_eligibility_resolved","source_prior_opportunity_certified","execution_authorized","universal_ifvg_rule_confirmed","local_candidates_discriminate_wick_vs_close"):
            self.assertFalse(r[k])
    def test_adjusted_target_not_fixed(self):
        r=summarize(*inputs(),EXPECTED,CAP_HASH)
        self.assertEqual([x["target_ticks"] for x in r["illustration"]["drawings"]],[317,324,323])
        self.assertTrue(r["illustration"]["target_changed_during_explanation"])
    def test_hash_and_parent_promotion_rejected(self):
        f=dict(EXPECTED);f[995]="bad"
        with self.assertRaises(ValueError):summarize(*inputs(),f,CAP_HASH)
        with self.assertRaises(ValueError):summarize(*inputs(),EXPECTED,"bad")
        v,c,s=inputs();c["source_actual_execution"]=True
        with self.assertRaises(ValueError):summarize(v,c,s,EXPECTED,CAP_HASH)
    def test_unchanged_inputs(self):
        a=inputs();b=deepcopy(a);summarize(*a,EXPECTED,CAP_HASH);self.assertEqual(a,b)
