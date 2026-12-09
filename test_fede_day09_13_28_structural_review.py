import json
import unittest
from datetime import timedelta
from fede_day09_13_28_structural_review import context,review,build,PUBLIC
from test_fede_day28_pre_sweep_review import fixture as path_fixture,T

def fixture(trend=1,tf=1,start=T):
    step=timedelta(minutes=tf)
    vals=[(101,105,99,104),(103,104,95,100),(100,109,99,107),
          (107,115,104,112),(110,112,94,103),(103,105,91,93)]
    if trend==-1:vals=[(300-o,300-l,300-h,300-c) for o,h,l,c in vals]
    bars=[dict(zip(("open","high","low","close"),r),timestamp=start+i*step) for i,r in enumerate(vals)]
    def ref(i,side):
        return {"index":i,"price":bars[i]["high" if side==1 else "low"],"available_at":start+(i+1)*step,"evidence_ref":"synthetic"}
    return {"bars":bars,"tf":tf,"decision":start+6*step,"freeze":start+4*step,"trend":trend,
        "prior_extreme":ref(0,trend),"creator":ref(1,-trend),"terminal":ref(3,trend),
        "internal":ref(2,-trend),"break_side":-trend,"break_scope":"external",
        "displacement":{"bar_index":5,"value":True,"available_at":start+6*step,"evidence_ref":"synthetic"}}

class StructuralReviewTests(unittest.TestCase):
    def test_external_wick_then_close_both_directions(self):
        for tf in (1,15,30,60,240):
            for trend in (-1,1):
                q=fixture(trend,tf);r=context(**q)
                self.assertEqual(r["status"],"manual_external_geometry_consistent")
                self.assertEqual(r["creator_leg_first_close_beyond_prior_extreme_index"],2)
                self.assertEqual(r["external_observations"][str(-trend)]["after_freeze"],
                                 {"first_penetration_index":4,"first_close_beyond_index":5})
                self.assertEqual(r["manual_relation"],"direction_change_consistent")
                self.assertIsNone(r["source_bos_mss_label"])
                self.assertFalse(r["creator_causation_verified"])
                self.assertFalse(r["execution_authorized"])

    def test_continuation_is_distinct(self):
        q=fixture();q["bars"][4].update(high=117,low=108,close=116)
        q["decision"]=T+timedelta(minutes=5);q["break_side"]=1;q["internal"]=None
        q["displacement"].update(bar_index=4,available_at=q["decision"])
        r=context(**q)
        self.assertEqual(r["manual_relation"],"continuation_consistent")
        self.assertIsNone(r["source_bos_mss_label"])

    def test_internal_exception_not_promoted(self):
        q=fixture();q["bars"][4].update(low=98,close=98.5)
        q["decision"]=T+timedelta(minutes=5);q["break_scope"]="internal"
        q["displacement"].update(bar_index=4,available_at=q["decision"])
        r=context(**q)
        self.assertEqual(r["selected_close_index"],4)
        self.assertIsNone(r["external_observations"]["-1"]["after_freeze"]["first_penetration_index"])
        self.assertIn("internal_exception_requires_separate_source_adjudication",r["blockers"])
        self.assertFalse(r["internal_promoted"]);self.assertIsNone(r["manual_relation"])

    def test_displacement_missing_rejected_wrong_event(self):
        q=fixture();q["displacement"]=None
        self.assertIn("displacement_unresolved",context(**q)["blockers"])
        q=fixture();q["displacement"]["value"]=False
        self.assertIn("displacement_rejected",context(**q)["blockers"])
        q=fixture();q["displacement"]["bar_index"]=4
        with self.assertRaisesRegex(ValueError,"observed completed break"):context(**q)
        q=fixture();q["displacement"]["available_at"]=q["decision"]+timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"Future"):context(**q)

    def test_creator_and_range_reference_errors(self):
        q=fixture();q["creator"]["price"]=95.25
        with self.assertRaisesRegex(ValueError,"match"):context(**q)
        q=fixture();q["terminal"]["available_at"]=q["freeze"]+timedelta(minutes=1)
        with self.assertRaisesRegex(ValueError,"Future"):context(**q)
        q=fixture();q["prior_extreme"]["available_at"]=T+timedelta(minutes=2)
        with self.assertRaisesRegex(ValueError,"known before creator"):context(**q)
        q=fixture();q["bars"][2]["close"]=104;q["bars"][3]["close"]=104
        self.assertIn("creator_leg_close_beyond_prior_extreme_unobserved",context(**q)["blockers"])

    def test_preexisting_break_and_wick_only(self):
        q=fixture();q["bars"][4].update(close=94)
        q["freeze"]=T+timedelta(minutes=5)
        r=context(**q)
        self.assertIn("selected_external_range_previously_closed_beyond",r["blockers"])
        self.assertIn("selected_reference_previously_closed_beyond",r["blockers"])
        q=fixture();q["decision"]=T+timedelta(minutes=5);q["displacement"]=None
        r=context(**q)
        self.assertIn("selected_close_beyond_unobserved",r["blockers"])
        self.assertEqual(r["external_observations"]["-1"]["after_freeze"]["first_penetration_index"],4)

    def test_complete_prefix_and_htf_partial(self):
        q=fixture(tf=15);r=context(**q)
        q["bars"].append({"timestamp":q["decision"],"open":1,"high":1,"low":1,"close":1})
        self.assertEqual(context(**q),r)
        q["decision"]+=timedelta(minutes=3)
        self.assertEqual(context(**q)["selected_close_index"],5)
        q=fixture();q["bars"].pop(2)
        with self.assertRaisesRegex(ValueError,"Contiguous"):context(**q)
        q=fixture();q["bars"].pop()
        with self.assertRaisesRegex(ValueError,"latest"):context(**q)

    def test_integrated_keeps_independent_evidence(self):
        q=fixture(start=T-timedelta(minutes=1));cut=q.pop("decision")
        p=path_fixture();self.assertEqual(cut,p.pop("decision"))
        r=review(decision=cut,structure=q,path=p)
        self.assertTrue(r["both_manual_geometry_consistent"])
        self.assertTrue(r["directions_match"])
        self.assertEqual(r["availability_chronology"]["structural_close_vs_sweep_bar_completed"],"after")
        self.assertEqual(r["availability_chronology"]["structural_close_vs_historical_inversion"],"same_availability_clock")
        self.assertFalse(r["cross_timeframe_feed_identity_verified"])
        self.assertIsNone(r["source_requires_structural_break_before_ifvg"])
        self.assertIsNone(r["source_model_selected"])
        self.assertFalse(r["execution_authorized"])
        p=path_fixture(side=1);p.pop("decision")
        self.assertFalse(review(decision=cut,structure=q,path=p)["directions_match"])
        p["trigger"]=None
        missing=review(decision=cut,structure=q,path=p)
        self.assertIsNone(missing["availability_chronology"]["structural_close_vs_historical_inversion"])
        self.assertFalse(missing["both_manual_geometry_consistent"])

    def test_source_manifest(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertTrue(all(v is None for v in r["original_case_assertions"].values()))
        self.assertTrue(r["day09_day13_4h_examples_not_counted_as_independent"])
        self.assertFalse(r["internal_exception_automated"])
        self.assertFalse(r["source_2026_rule_confirmed"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
