import json
import unittest
from datetime import datetime,timedelta,timezone
from fede_day26_smt_lifecycle_review import review,build,PUBLIC

T=datetime(2025,2,21,15,tzinfo=timezone.utc)
def fixture(tf=3,side=1):
    step=timedelta(minutes=tf)
    a=[(100,110,95,105),(105,108,100,104),(104,109,100,105),
       (105,108,98,101),(101,106,88,92),(92,111,91,109),(109,114,100,112)]
    b=[(200,210,195,205),(205,208,200,204),(204,211,200,205),
       (205,208,198,201),(201,206,188,192),(192,206,191,200),(200,207,195,201)]
    if side==-1:
        a=[(300-o,300-l,300-h,300-c) for o,h,l,c in a]
        b=[(500-o,500-l,500-h,500-c) for o,h,l,c in b]
    def rows(values):return [dict(zip(("open","high","low","close"),r),timestamp=T+i*step) for i,r in enumerate(values)]
    def ev(i,**v):return dict(v,available_at=T+i*step,evidence_ref="synthetic")
    q=dict(decision=T+7*step,tf=tf,markets=("MNQ","MES"),bars={"MNQ":rows(a),"MES":rows(b)},
      references={"MNQ":ev(1,index=0,price=110 if side==1 else 190),
                  "MES":ev(1,index=0,price=210 if side==1 else 290)},side=side,
      pair_selection=ev(2,value=True),objective=ev(2,price=90 if side==1 else 210),
      protected=ev(3,index=2,price=109 if side==1 else 191),
      comparison_objective=ev(2,price=190 if side==1 else 310))
    return q
def stamp(i,tf=3):return (T+timedelta(minutes=tf*i)).isoformat()

class Day26LifecycleTests(unittest.TestCase):
    def test_objective_first_then_reference_penetration_and_close(self):
        for side in (1,-1):
            for tf in (1,3,15,60):
                r=review(**fixture(tf,side))
                self.assertEqual(r["state"],"objective_reached_expiry_candidate")
                self.assertEqual(r["first_penetrating_market"],"MES")
                self.assertEqual(r["divergence_observation_available"],stamp(3,tf))
                self.assertEqual(r["objective_expiry_candidate_available"],stamp(5,tf))
                self.assertEqual(r["both_references_penetrated_available"],stamp(6,tf))
                self.assertEqual(r["first_close_beyond_by_market"]["MNQ"],stamp(7,tf))
                self.assertEqual(r["protected_reference"]["first_penetration_available"],stamp(6,tf))
                self.assertEqual(r["protected_reference"]["first_close_beyond_available"],stamp(7,tf))
                self.assertEqual(r["protected_reference"]["penetration_relative_to_objective_touch"],"after")
                self.assertIsNone(r["protected_reference"]["structural_invalidation_confirmed"])
                self.assertFalse(r["execution_authorized"])
    def test_prefix_no_lookahead(self):
        q=fixture();q["decision"]=T+timedelta(minutes=12)
        r=review(**q)
        self.assertEqual(r["state"],"one_sided_observation_objective_unreached")
        self.assertIsNone(r["objective_first_observed_touch"])
        self.assertIsNone(r["both_references_penetrated_available"])
        self.assertIsNone(r["protected_reference"]["first_penetration_available"])
    def test_second_before_objective_and_same_clock(self):
        q=fixture();q["bars"]["MNQ"][3]["high"]=111
        r=review(**q)
        self.assertEqual(r["state"],"both_references_penetrated")
        self.assertEqual(r["objective_first_observed_touch"],stamp(5))
        q=fixture();q["bars"]["MNQ"][4]["high"]=111
        r=review(**q)
        self.assertEqual(r["state"],"both_events_same_clock_order_unresolved")
    def test_both_same_bar_and_preselection(self):
        q=fixture();q["bars"]["MNQ"][2]["high"]=111
        with self.assertRaisesRegex(ValueError,"extreme"):review(**q)
        q["protected"]["price"]=111
        r=review(**q)
        self.assertIsNone(r["divergence_observation_available"])
        self.assertIn("both_penetrated_same_availability_clock",r["blockers"])
        q=fixture();q["pair_selection"]["available_at"]=T+timedelta(minutes=9)
        self.assertIn("reference_penetrated_before_or_at_pair_selection",review(**q)["blockers"])
        q=fixture();q["bars"]["MES"][1]["high"]=211
        q["references"]["MES"]["available_at"]=T+timedelta(minutes=6)
        r=review(**q)
        self.assertEqual(r["penetration_before_or_at_reference_availability"]["MES"],stamp(2))
        self.assertIsNone(r["divergence_observation_available"])
    def test_missing_or_late_target_and_same_bar(self):
        q=fixture();q["objective"]=None
        self.assertEqual(review(**q)["state"],"objective_history_unresolved")
        q=fixture();q["objective"]["available_at"]=T+timedelta(minutes=9)
        self.assertIn("objective_not_known_before_divergence_bar_completion",review(**q)["blockers"])
        q=fixture();q["bars"]["MNQ"][2]["low"]=89
        self.assertIn("objective_reached_before_or_on_formation_clock",review(**q)["blockers"])
    def test_target_exact_touch_and_comparison_only(self):
        q=fixture();q["bars"]["MNQ"][4]["low"]=90
        q["bars"]["MES"][3]["low"]=190
        r=review(**q)
        self.assertEqual(r["objective_first_observed_touch"],stamp(5))
        self.assertEqual(r["comparison_touch_vs_primary_touch"],"before")
        self.assertIsNone(r["early_exit_decision"])
        self.assertFalse(r["source_exact_expiry_trigger_confirmed"])
    def test_pair_rejected_and_wrong_identity(self):
        q=fixture();q["pair_selection"]["value"]=False
        self.assertIsNone(review(**q)["divergence_observation_available"])
        q=fixture();q["markets"]=("NQ","MNQ")
        with self.assertRaisesRegex(ValueError,"Distinct"):review(**q)
        q=fixture();q["references"]["MNQ"]["price"]=109
        with self.assertRaisesRegex(ValueError,"extreme"):review(**q)
    def test_aligned_history_and_future(self):
        q=fixture();q["bars"]["MES"].pop(2)
        with self.assertRaisesRegex(ValueError,"Contiguous"):review(**q)
        q=fixture()
        for row in q["bars"]["MES"]:row["timestamp"]+=timedelta(minutes=1)
        with self.assertRaisesRegex(ValueError,"Unaligned"):review(**q)
        q=fixture();q["objective"]["available_at"]=q["decision"]+timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"Future"):review(**q)
        q=fixture();q["objective"]["available_at"]=T+timedelta(minutes=6,seconds=1)
        with self.assertRaisesRegex(ValueError,"aligned"):review(**q)
    def test_manifest(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertTrue(all(v is None for v in r["source_case_assertions"].values()))
        self.assertFalse(r["symmetric_protected_rule_confirmed"])
        self.assertFalse(r["source_2026_rule_confirmed"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
