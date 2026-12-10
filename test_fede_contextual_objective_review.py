import unittest,json
from datetime import datetime,timedelta,timezone
from copy import deepcopy
from fede_contextual_objective_review import review,build,PUBLIC

T=datetime(2025,1,14,14,tzinfo=timezone.utc)
def at(i):return T+timedelta(minutes=i)
def stamp(i):return at(i).isoformat()
def fixture(side=1):
    vals=[(100,102,98,101),(101,103,99,102),(102,104,100,103),
          (103,105,101,104),(104,106,102,105),(105,107,103,106)]
    def px(x):return x if side==1 else 300-x
    if side==-1:vals=[(px(o),px(l),px(h),px(c)) for o,h,l,c in vals]
    bars=[dict(zip(("open","high","low","close"),v),timestamp=at(i)) for i,v in enumerate(vals)]
    def ref(ident,kind,tf,lo,hi,formed=1,known=2):
        lo,hi=sorted((px(lo),px(hi)))
        return dict(id=ident,kind=kind,tf=tf,lower=lo,upper=hi,formed_at=at(formed),
            direction=side,available_at=at(known),evidence_ref="synthetic ref")
    refs=[ref("daily","fvg_zone",1440,120,125),ref("mid","swing",1,110,110),
          ref("final","swing",15,115,115),ref("other","swing",5,108,108)]
    def sel(ident,i):return dict(reference_id=ident,selected_at=at(i),available_at=at(i),
        rationale="synthetic manual choice",evidence_ref="synthetic selection")
    return dict(bars=bars,decision=at(6),source_scope="historical_2025",local_direction=side,
        references=refs,selections={"contextual_dol":sel("daily",3),"intermediate":sel("mid",4),"final":sel("final",4)})

class ObjectiveReviewTests(unittest.TestCase):
    def test_roles_distinct_and_nearest_not_selected(self):
        for side in (-1,1):
            r=review(**fixture(side))
            self.assertEqual(r["status"],"manual_observations_complete")
            self.assertEqual(r["roles"]["final"]["reference_id"],"final")
            self.assertEqual(r["inventory_count"],4)
            self.assertTrue(r["local_intermediate_final_strict_geometry"])
            self.assertEqual(r["local_final_vs_context"],"before_contextual_reference_in_context_direction")
            self.assertFalse(r["source_target_rank_confirmed"])
            self.assertIsNone(r["daily_dol_mandatory_2026"])
            self.assertFalse(r["execution_authorized"])
    def test_context_not_mandatory_same_direction_or_distance(self):
        q=fixture();q["references"][0].update(direction=-1,lower=80,upper=85)
        r=review(**q)
        self.assertFalse(r["context_and_local_direction_match"])
        self.assertEqual(r["status"],"manual_observations_complete")
        q=fixture();q["references"][0].update(lower=112,upper=113)
        r=review(**q)
        self.assertEqual(r["local_final_vs_context"],"beyond_contextual_reference_in_context_direction")
        self.assertIsNone(r["source_requires_local_target_before_dol"])
        q["references"][0].update(lower=114,upper=116)
        self.assertEqual(review(**q)["local_final_vs_context"],"within_contextual_reference")
    def test_prior_touch_before_confirmation(self):
        q=fixture();q["bars"][1]["high"]=115
        r=review(**q);f=r["roles"]["final"]
        self.assertEqual(f["since_formation"]["first_range_overlap"],stamp(2))
        self.assertIsNone(f["since_reference_available"]["first_directional_near_threshold"])
        self.assertIn("final_threshold_already_observed_by_selection",r["observational_blockers"])
    def test_touch_and_gap_beyond_separate(self):
        q=fixture();q["bars"][4].update(high=122)
        q["bars"][5].update(open=126,high=129,low=126,close=128)
        r=review(**q);d=r["roles"]["contextual_dol"]["after_selection"]
        self.assertEqual(d["first_directional_near_threshold"],stamp(5))
        self.assertEqual(d["first_range_overlap"],stamp(5))
        self.assertEqual(d["first_directional_far_threshold"],stamp(6))
        self.assertEqual(d["first_close_beyond_far"],stamp(6))
        q=fixture();q["bars"][5].update(open=126,high=129,low=126,close=128)
        d=review(**q)["roles"]["contextual_dol"]["after_selection"]
        self.assertEqual(d["first_directional_far_threshold"],stamp(6))
        self.assertIsNone(d["first_range_overlap"])
    def test_incomplete_origin_and_inside_bar(self):
        q=fixture();q["references"][0]["formed_at"]=at(-3)
        r=review(**q)
        self.assertIn("contextual_dol_origin_history_incomplete",r["observational_blockers"])
        self.assertTrue(r["roles"]["contextual_dol"]["since_reference_available"]["coverage_complete"])
        q=fixture();q["references"][0]["available_at"]=at(2)+timedelta(seconds=1)
        r=review(**q)
        self.assertIn("contextual_dol_availability_history_incomplete",r["observational_blockers"])
        q=fixture();q["selections"]["final"]["selected_at"]=at(3)+timedelta(seconds=1)
        r=review(**q)
        self.assertIn("final_selection_history_incomplete",r["observational_blockers"])
        self.assertIsNone(r["roles"]["final"]["strictly_ahead_at_selection"])
    def test_delayed_selection_evidence_not_backdated(self):
        q=fixture();q["selections"]["final"]["available_at"]=at(5)
        r=review(**q)
        self.assertIn("final_selection_evidence_later_than_reported_choice",r["observational_blockers"])
        self.assertFalse(r["roles"]["final"]["selection_evidence_available_at_reported_choice"])
        q["selections"]["final"]["available_at"]=at(7)
        with self.assertRaisesRegex(ValueError,"Future"):review(**q)
    def test_missing_roles_and_bad_local_order(self):
        q=fixture();q["selections"].pop("contextual_dol");q["selections"].pop("final")
        r=review(**q)
        self.assertIn("contextual_dol_unresolved",r["observational_blockers"])
        self.assertIn("intermediate_without_final",r["observational_blockers"])
        self.assertIsNone(r["roles"]["final"])
        q=fixture();q["selections"]["intermediate"]["reference_id"]="final"
        self.assertFalse(review(**q)["local_intermediate_final_strict_geometry"])
        q=fixture();q["selections"].pop("intermediate")
        self.assertEqual(review(**q)["status"],"manual_observations_complete")
    def test_bad_identity_direction_chronology(self):
        q=fixture();q["selections"]["final"]["reference_id"]="missing"
        with self.assertRaisesRegex(ValueError,"absent"):review(**q)
        q=fixture();q["references"].append(q["references"][0])
        with self.assertRaisesRegex(ValueError,"duplicate"):review(**q)
        q=fixture();q["references"][2]["direction"]=-1
        with self.assertRaisesRegex(ValueError,"direction mismatch"):review(**q)
        q=fixture();q["references"][2].update(kind="fvg_zone",upper=116)
        with self.assertRaisesRegex(ValueError,"explicit point"):review(**q)
        q=fixture();q["selections"]["final"]["selected_at"]=at(1)
        with self.assertRaisesRegex(ValueError,"chronology"):review(**q)
        q=fixture();q["references"][2]["formed_at"]=at(3)
        with self.assertRaisesRegex(ValueError,"before formation"):review(**q)
    def test_prefix_future_and_gaps(self):
        q=fixture();r=review(**q);q["bars"].append(dict(timestamp=at(6),open=1,high=1000,low=1,close=999))
        self.assertEqual(review(**q),r)
        q=fixture();q["bars"].pop(2)
        with self.assertRaisesRegex(ValueError,"Contiguous"):review(**q)
        q=fixture();q["decision"]=at(6)+timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"align"):review(**q)
    def test_manifest(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(r["source_case_assertions"]),5)
        self.assertTrue(all(v is None for v in r["source_case_assertions"].values()))
        self.assertFalse(r["source_2026_rule_confirmed"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
