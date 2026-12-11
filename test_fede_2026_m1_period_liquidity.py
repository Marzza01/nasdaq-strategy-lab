import unittest
from datetime import datetime,timedelta
from copy import deepcopy
from fede_2026_m1_period_liquidity import inventory,from_observer
from fede_2026_model_review_contract import htf_history_plan
from fede_2026_source_schedule import NY
from fede_2026_bound_context_review import digest

MIN=timedelta(minutes=1)
def fixture(day,days):
    origin=datetime.fromisoformat(day+"T07:30:00").replace(tzinfo=NY)
    cut=origin+121*MIN
    ranges=htf_history_plan(origin,days)["ranges"]
    ranges=ranges[:-1]+[(ranges[-1][0],cut)]
    parts=[]
    for j,(start,end) in enumerate(ranges):
        px=100+10*j
        parts.append([dict(timestamp=start+i*MIN,open=px,high=px+1,low=px-1,close=px)
            for i in range((end-start)//MIN)])
    return dict(parts=parts,origin=origin,cut=cut,days=days)

class PeriodLiquidityTests(unittest.TestCase):
    def test_complete_week_and_daily_geometry(self):
        args=fixture("2026-08-20",10);r=inventory(**args)
        by={x["kind"]:x for x in r["references"] if x["kind"]!="daily_fvg"}
        self.assertEqual(set(by),{"PDH","PDL","PDCC","PWH","PWL"})
        self.assertEqual(by["PDH"]["lower_ticks"],764)
        self.assertEqual(by["PWH"]["period_dates"],["2026-08-10","2026-08-11","2026-08-12","2026-08-13","2026-08-14"])
        self.assertEqual(by["PWH"]["lower_ticks"],644)
        self.assertEqual(by["PDH"]["historical_2025_classification"],"ERL")
        self.assertIsNone(by["PWH"]["historical_2025_classification"])
        self.assertEqual(r["eligible_daily_triplets"],8)
        self.assertEqual(sum(x["kind"]=="daily_fvg" for x in r["references"]),8)
        self.assertTrue(all(x["definitive_2026_classification"] is None for x in r["references"]))
        self.assertFalse(r["execution_authorized"])
        short=inventory(**fixture("2026-08-20",5))
        self.assertIn("previous_full_week_incomplete_or_roll_inside",short["exclusions"])
        self.assertNotIn("PWH",[x["kind"] for x in short["references"]])
        args["parts"][-1].pop()
        with self.assertRaises(ValueError):inventory(**args)
    def test_holiday_and_roll(self):
        r=inventory(**fixture("2026-09-16",10))
        self.assertIn("previous_full_week_incomplete_or_roll_inside",r["exclusions"])
        self.assertEqual(r["completed_daily_sessions"],8)
        self.assertEqual(r["eligible_daily_triplets"],2)
        self.assertTrue(any(x["policy_roll_between_reference_and_decision"] for x in r["references"]))
        for x in r["references"]:
            if x["kind"]=="daily_fvg":
                self.assertFalse(x["period_dates"][0]<"2026-09-14"<=x["period_dates"][-1])
                self.assertNotIn("2026-09-07",x["period_dates"])
                self.assertNotIn("2026-09-08",x["period_dates"])
    def test_bound_actual_case(self):
        from test_fede_2026_m1_session_opening_context import ExpandedOpeningTests
        ExpandedOpeningTests.setUpClass();x=ExpandedOpeningTests
        args=dict(output=x.output,prefix_rows=x.rows,record_id=x.rid,htf_history=x.history)
        r=from_observer(**args)
        self.assertEqual(r["record_id"],x.rid)
        self.assertEqual(r["history_sha256"],x.history["payload_sha256"])
        self.assertEqual(r["completed_daily_sessions"],5)
        self.assertEqual(r["eligible_daily_triplets"],3)
        self.assertEqual(len({z["reference_id"] for z in r["references"]}),len(r["references"]))
        self.assertFalse(r["same_contract_authenticated"])
        late=deepcopy(args);late["htf_history"]["payload"]["available_at"]=x.output["payload"]["cut"]
        late["htf_history"]["payload_sha256"]=digest(late["htf_history"]["payload"])
        b=from_observer(**late)
        self.assertTrue(all(z["available_at"]==b["cut"] for z in b["references"]))
        self.assertTrue(set(z["reference_id"] for z in r["references"]).isdisjoint(z["reference_id"] for z in b["references"]))
        bad=deepcopy(args);bad["htf_history"]["payload"]["minutes"].pop()
        with self.assertRaises(ValueError):from_observer(**bad)

    def test_reach_thresholds_and_gap_jump(self):
        from fede_2026_m1_period_reach import observe
        av=datetime(2026,8,19,17,tzinfo=NY)
        start=av+timedelta(hours=1)
        def bar(t,lo,hi,c):return dict(timestamp=t,low=lo,high=hi,close=c,open=c)
        # Bullish gap [100,110]: decline crosses far threshold without
        # observed overlap; a later bar touches it, but is outside early cut.
        ref=dict(kind="daily_fvg",available_at=av.isoformat(),lower_ticks=400,upper_ticks=440,
            geometry_direction=1,period_dates=["2026-08-17","2026-08-18","2026-08-19"],
            policy_roll_between_reference_and_decision=False)
        parts=[[bar(av-MIN,99,111,105)],[bar(start,95,99,98),bar(start+MIN,102,105,103)]]
        r=observe(ref,parts,start+MIN,dict(excluded_calendar_dates=[]))
        self.assertEqual(r["observed_minutes"],1)
        self.assertIsNone(r["first_range_overlap_at"])
        self.assertEqual(r["gap_fill_comparators"]["first_far_threshold_at"],(start+MIN).isoformat())
        self.assertEqual(r["gap_fill_comparators"]["maximum_threshold_depth_fraction"],"1")
        self.assertFalse(r["source_mitigation_confirmed"])
        later=observe(ref,parts,start+2*MIN,dict(excluded_calendar_dates=[]))
        self.assertEqual(later["first_range_overlap_at"],(start+2*MIN).isoformat())
        ref=dict(ref,geometry_direction=-1)
        r=observe(ref,[[bar(start,101,105,104)]],start+MIN,dict(excluded_calendar_dates=["2026-08-20"]))
        self.assertEqual(r["gap_fill_comparators"]["maximum_threshold_depth_fraction"],"1/2")
        self.assertIsNone(r["gap_fill_comparators"]["first_far_threshold_at"])
        self.assertEqual(r["excluded_nominal_dates_after_formation"],["2026-08-20"])

    def test_period_dol_bound_risk(self):
        from test_fede_2026_m1_session_opening_context import ExpandedOpeningTests
        from fede_2026_m1_objective_risk_binding import review_objective_risk
        from fede_2026_model_review_contract import review_observer_m1_risk
        from fede_2026_bound_context_review import context_identity
        from datetime import date
        ExpandedOpeningTests.setUpClass();x=ExpandedOpeningTests
        base=dict(output=x.output,prefix_rows=x.rows,record_id=x.rid,htf_history=x.history)
        inv=from_observer(**base,include_reach=True)
        refs={r["kind"]:r for r in inv["references"]}
        self.assertIn("daily_fvg",refs)
        cut=datetime.fromisoformat(x.output["payload"]["cut"])
        ctx=dict(account_scope="synthetic",instrument="MNQ",feed_id="fixture",day=date(2026,8,20),
            session="NY_AM",as_of=cut,model="M1",opportunity_id=x.rid,trigger_seconds=60)
        _,h=context_identity(ctx)
        packet=dict(context=ctx,ledger_inputs=dict(day=ctx["day"],session=ctx["session"],as_of=cut,events=[],coverage=[]))
        entry=x.rows[-1]["close_ticks"]/4
        plan=dict(context_sha256=h,known_at=cut,equity_usd="10000",risk_percent="0.5",side=-1,
            entry_reference=entry,initial_stop=entry+5,contracts=1,entry_fee_per_contract="0.75",
            exit_fee_per_contract="0.75",entry_slippage_ticks=1,exit_slippage_ticks=1,evidence_ref="synthetic")
        pre=review_observer_m1_risk(**{k:v for k,v in base.items() if k!="htf_history"},context_packet=packet,plan=plan)
        trigger="first_strict_close_observed_at"
        ladder=x().row(x.history)["objective_ladders"][trigger]
        selection=dict(record_id=x.rid,observer_payload_sha256=x.output["payload_sha256"],
            risk_plan_sha256=pre["declared_risk_review"]["risk_plan_sha256"],history_sha256=x.history["payload_sha256"],
            trigger=trigger,final_level_id=ladder["levels"][-1]["level_id"],intermediate_level_id=None,
            contextual_dol_level_id=None,known_at=cut,evidence_ref="synthetic")
        args=dict(base,context_packet=packet,plan=plan,selection=selection)
        legacy=review_objective_risk(**args)
        for kind in ("PDH","daily_fvg"):
            r=refs[kind]
            selection["period_dol"]=dict(reference_id=r["reference_id"],direction=1)
            result=review_objective_risk(**args)
            d=result["objective_declaration"]["period_contextual_dol"]
            self.assertEqual(d["reference"],r)
            self.assertFalse(d["context_and_local_direction_match"])
            self.assertEqual(result["planned_gross_reward_risk_exact"],legacy["planned_gross_reward_risk_exact"])
            self.assertEqual(result["objective_declaration"]["roles"],legacy["objective_declaration"]["roles"])
            self.assertFalse(result["execution_authorized"])
        bad=deepcopy(args);bad["selection"]["period_dol"]["direction"]=True
        with self.assertRaises(ValueError):review_objective_risk(**bad)
        bad=deepcopy(args);bad["selection"]["contextual_dol_level_id"]=selection["final_level_id"]
        with self.assertRaises(ValueError):review_objective_risk(**bad)
        bad=deepcopy(args);bad["selection"]["period_dol"]["reference_id"]="foreign"
        with self.assertRaises(ValueError):review_objective_risk(**bad)
