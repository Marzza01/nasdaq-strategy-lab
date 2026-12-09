import json
import unittest
from datetime import datetime,timedelta,timezone
from fede_day28_pre_sweep_review import review,build,PUBLIC,TFS

T=datetime(2025,3,13,18,tzinfo=timezone.utc)
def fixture(tf=1,side=-1,multiple=False):
    step=timedelta(minutes=tf)
    values=[(100,102,99,101),(101,105,100,104),(104,108,103,107)]
    if multiple:values.append((107,109,106,108))
    values.extend([(108,111,104,109),(108,109,100,101)])
    sw=len(values)-2;cut=T+len(values)*step
    if side==1:values=[(200-o,200-l,200-h,200-c) for o,h,l,c in values]
    bars=[dict(zip(("open","high","low","close"),r),timestamp=T+i*step) for i,r in enumerate(values)]
    def ref(**kw):return dict(kw,available_at=T,evidence_ref="synthetic")
    trigger=ref(created_index=2,direction=-side,lower=102 if side==-1 else 97,upper=103 if side==-1 else 98)
    trigger["available_at"]=T+3*step
    return dict(bars=bars,tf=tf,decision=cut,signal_direction=side,leg=ref(start_index=0),
        sweep=ref(price=110 if side==-1 else 90,bar_index=sw),trigger=trigger,
        final_target=ref(price=95 if side==-1 else 105),intermediate=ref(price=98 if side==-1 else 102),
        visual_clarity=ref(value=True))

class PreSweepReviewTests(unittest.TestCase):
    def test_single_both_directions_and_timeframes(self):
        for tf in TFS:
            for side in (-1,1):
                r=review(**fixture(tf,side))
                self.assertEqual(r["status"],"manual_geometry_consistent")
                self.assertEqual((r["all_pre_sweep_count"],r["opposing_pre_sweep_count"],r["historical_first_inversion_index"]),(1,1,4))
                self.assertTrue(r["selected_trigger_detected"])
                self.assertFalse(r["execution_authorized"])
                self.assertFalse(r["source_rule_confirmed"])

    def test_multiple_and_wrong_leg(self):
        q=fixture(multiple=True);r=review(**q)
        self.assertEqual(r["opposing_pre_sweep_count"],2)
        self.assertIn("pre_sweep_opposing_gap_count_not_one",r["blockers"])
        q=fixture();q["leg"]["start_index"]=1;q["leg"]["available_at"]=T+timedelta(minutes=1)
        r=review(**q)
        self.assertIn("selected_gap_outside_complete_pre_sweep_triplets",r["blockers"])
        self.assertEqual(r["all_pre_sweep_count"],0)

    def test_sweep_bar_and_early_inversion(self):
        q=fixture();q["bars"][3].update(low=106)
        r=review(**q)
        self.assertEqual(r["sweep_bar_zone_count"],1)
        self.assertIn("sweep_bar_formation_order_unresolved",r["blockers"])
        q=fixture();q["bars"][3].update(low=100,close=101)
        r=review(**q)
        self.assertEqual(r["historical_first_inversion_index"],3)
        self.assertIn("first_historical_strict_close_not_decision_after_sweep",r["blockers"])

    def test_unresolved_and_distinct_targets(self):
        q=fixture();q["visual_clarity"]=None;q["intermediate"]=None;q["final_target"]=None
        r=review(**q)
        self.assertIn("manual_clarity_unresolved",r["blockers"])
        self.assertIn("final_target_unresolved",r["blockers"])
        q=fixture();q["intermediate"]["price"]=95
        with self.assertRaises(ValueError):review(**q)
        q=fixture();q["intermediate"]["price"]=99.5
        self.assertIn("intermediate_reference_already_reached_since_available",review(**q)["blockers"])
        q=fixture();q["final_target"]["available_at"]=T-timedelta(minutes=1)
        self.assertIn("final_reference_history_incomplete",review(**q)["blockers"])

    def test_sweep_evidence(self):
        q=fixture();q["bars"][1]["high"]=112
        self.assertIn("earlier_observed_penetration",review(**q)["blockers"])
        q=fixture();q["sweep"]["price"]=111
        with self.assertRaisesRegex(ValueError,"strict penetration"):review(**q)
        q=fixture();q["sweep"]["available_at"]=T+timedelta(minutes=3,seconds=1)
        with self.assertRaisesRegex(ValueError,"known before"):review(**q)
        q=fixture();q["sweep"]["available_at"]=T+timedelta(seconds=30)
        self.assertIn("reference_release_inside_bar",review(**q)["blockers"])

    def test_cutoff_and_missing(self):
        q=fixture();r=review(**q)
        q["bars"].append({"timestamp":q["decision"],"open":1,"high":1,"low":1,"close":1})
        self.assertEqual(review(**q),r)
        q=fixture();q["bars"].pop(1)
        with self.assertRaisesRegex(ValueError,"contiguous"):review(**q)
        q=fixture();q["visual_clarity"]["available_at"]=q["decision"]+timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"Future"):review(**q)
        q=fixture();q["trigger"]=None
        self.assertEqual(review(**q)["status"],"missing_manual_approach_selection")

    def test_trigger_exact_identity(self):
        q=fixture();q["trigger"]["upper"]=103.25
        r=review(**q)
        self.assertFalse(r["selected_trigger_detected"])
        self.assertIn("selected_gap_not_detected",r["blockers"])

    def test_source_manifest(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertTrue(all(x is None for x in r["source_case_assertions"].values()))
        self.assertFalse(r["execution_authorized"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
