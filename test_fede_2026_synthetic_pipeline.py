import unittest
from datetime import timedelta
from copy import deepcopy
from fede_2026_synthetic_pipeline import prepare,run,path_digest
from fede_2026_bound_context_review import context_identity
from fede_2026_risk_position_review import review_plan
from fede_b2026_bracket_replay import Bar
from fede_2026_opportunity_ledger_review import bounds
from test_fede_2026_bound_context_review import packet

def fixture(model="M1",session="NY_AM",side=1):
    q=packet(model,session);ctx=q["context"];cut=ctx["as_of"];_,h=context_identity(ctx)
    plan=dict(context_sha256=h,known_at=cut,equity_usd="10000",risk_percent="0.5",side=side,
        entry_reference=100,initial_stop=100-side*5,contracts=4,entry_fee_per_contract="0.75",
        exit_fee_per_contract="0.75",entry_slippage_ticks=1,exit_slippage_ticks=1,evidence_ref="synthetic")
    r=review_plan(context_packet=q,plan=plan)
    target=dict(context_sha256=h,risk_plan_sha256=r["risk_plan_sha256"],price=100+side*10,known_at=cut,evidence_ref="synthetic")
    args=dict(context_packet=q,plan=plan,target=target)
    p=prepare(**args);end=bounds(ctx["day"],session)[1]
    bars=[Bar(cut+timedelta(minutes=i),100,101,99,100) for i in range(int((end-cut)/timedelta(minutes=1)))]
    bars[1]=Bar(bars[1].start,100,111 if side==1 else 101,89 if side==-1 else 99,100)
    args.update(frozen_sha256=p["frozen_sha256"],bars=bars,path_binding=dict(frozen_sha256=p["frozen_sha256"],feed_id=ctx["feed_id"],
        instrument="MNQ",path_sha256=path_digest(bars),kind="synthetic_control",known_at=end,evidence_ref="synthetic"))
    return args

class PipelineTests(unittest.TestCase):
    def test_models_sessions_sides(self):
        for m in ("M1","M2"):
            for s in ("NY_AM","ASIA_PM"):
                for d in (-1,1):
                    a=fixture(m,s,d);r=run(**a);self.assertEqual(r["status"],"synthetic_scenario_complete")
                    self.assertEqual(r["numerical_result"]["reason"],"target")
                    self.assertEqual(r["numerical_result"]["contracts"],4)
                    self.assertEqual(r["numerical_result"]["net_usd"],70)
                    self.assertTrue(r["synthetic_slot_consumed"])
                    self.assertFalse(r["synthetic_slot_released"]);self.assertFalse(r["execution_authorized"])
    def test_m3_blocked(self):
        r=run(**fixture("M3"));self.assertIn("native_trigger_execution_bridge_unavailable",r["blockers"]);self.assertIsNone(r["numerical_result"])
    def test_missing_conditions_or_budget(self):
        for key in ("conditions","budget_scope"):
            a=fixture();a["context_packet"][key]=None
            p=prepare(context_packet=a["context_packet"],plan=a["plan"],target=a["target"])
            a["frozen_sha256"]=p["frozen_sha256"]
            self.assertIsNone(run(**a)["numerical_result"])
    def test_frozen_target_change(self):
        a=fixture();a["target"]["price"]=111
        with self.assertRaisesRegex(ValueError,"Frozen"):run(**a)
        a=fixture();a["target"]["known_at"]+=timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"Future"):run(**a)
    def test_feed_and_path_hash(self):
        a=fixture();a["path_binding"]["feed_id"]="other"
        with self.assertRaisesRegex(ValueError,"identity"):run(**a)
        a=fixture();a["bars"].pop()
        with self.assertRaisesRegex(ValueError,"hash"):run(**a)
        a["path_binding"]["path_sha256"]=path_digest(a["bars"])
        with self.assertRaisesRegex(ValueError,"contiguous"):run(**a)
    def test_historical_blocked(self):
        a=fixture();a["path_binding"]["kind"]="historical"
        self.assertIn("historical_source_replay_not_certified",run(**a)["blockers"])
    def test_open_drift_no_fill(self):
        a=fixture();b=a["bars"][0];a["bars"][0]=Bar(b.start,100.25,101,99,100)
        a["path_binding"]["path_sha256"]=path_digest(a["bars"])
        r=run(**a);self.assertEqual(r["status"],"synthetic_no_fill");self.assertFalse(r["synthetic_slot_consumed"])
    def test_asymmetric_slippage_both_models_sessions_sides(self):
        for model in ("M1","M2"):
            for session in ("NY_AM","ASIA_PM"):
                for side in (-1,1):
                    a=fixture(model,session,side)
                    a["plan"].update(entry_slippage_ticks=2,exit_slippage_ticks=0,contracts=3)
                    r=review_plan(context_packet=a["context_packet"],plan=a["plan"])
                    a["target"]["risk_plan_sha256"]=r["risk_plan_sha256"]
                    p=prepare(context_packet=a["context_packet"],plan=a["plan"],target=a["target"])
                    a["frozen_sha256"]=a["path_binding"]["frozen_sha256"]=p["frozen_sha256"]
                    result=run(**a);n=result["numerical_result"]
                    self.assertEqual(result["status"],"synthetic_scenario_complete")
                    self.assertEqual(n["entry_price"],100+side*0.5)
                    self.assertEqual(n["exit_price"],100+side*10)
                    self.assertEqual(n["net_usd"],52.5)
                    self.assertEqual(n["entry_slippage_ticks"],2)
                    self.assertEqual(n["exit_slippage_ticks"],0)
                    self.assertFalse(result["execution_authorized"])
    def test_immutability_and_availability(self):
        a=fixture();before=deepcopy(a);run(**a);self.assertEqual(a,before)
        a["path_binding"]["known_at"]-=timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"availability"):run(**a)
    def test_condition_evidence_cannot_change_after_freeze(self):
        a=fixture();a["context_packet"]["conditions"]["ifvg_invalidation"]["evidence_ref"]="changed"
        with self.assertRaisesRegex(ValueError,"Frozen"):run(**a)
    def test_risk_cap_blocks(self):
        a=fixture();a["plan"]["contracts"]=5
        r=review_plan(context_packet=a["context_packet"],plan=a["plan"]);a["target"]["risk_plan_sha256"]=r["risk_plan_sha256"]
        p=prepare(context_packet=a["context_packet"],plan=a["plan"],target=a["target"])
        a["frozen_sha256"]=p["frozen_sha256"]
        r=run(**a);self.assertIn("planned_quantity_exceeds_budget",r["blockers"]);self.assertIsNone(r["numerical_result"])
