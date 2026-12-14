import unittest,json
from fede_review_manifest_integrity import verify_current
from copy import deepcopy
from datetime import timedelta,timezone
from fede_2026_bound_context_review import review,context_identity,budget_binding,build,PUBLIC
from fede_2026_model_review_contract import SHARED,SPECIFIC
from test_fede_2026_session_budget_review import fixture,report,AM,prior_cov

def packet(model="M1",session="NY_AM",mode="one_each_session"):
    q=fixture(session=session,mode=mode,model=model)
    ctx=dict(account_scope="synthetic-account",instrument="MNQ",feed_id="synthetic-feed",
        day=q["day"],session=session,as_of=q["as_of"],model=model,opportunity_id="a",
        trigger_seconds=30 if model=="M3" else 60)
    _,h=context_identity(ctx)
    def ev(value):return dict(context_sha256=h,value=value,available_at=q["as_of"],evidence_ref="synthetic")
    return dict(context=ctx,ledger_inputs=q,
      budget_scope=budget_binding(context=ctx,ledger_inputs=q,known_at=q["as_of"],evidence_ref="synthetic coverage",all_account_instruments=True),
      conditions={f:ev("confirmed") for f in SHARED+SPECIFIC[model]},trigger_coverage=ev("complete_reconciled"))

class ContextTests(unittest.TestCase):
    def test_all_models_both_sessions(self):
        for m in ("M1","M2","M3"):
            for session in ("NY_AM","ASIA_PM"):
                r=review(**packet(m,session))
                self.assertEqual(r["status"],"manual_case_review_ready")
                self.assertEqual(r["candidate_for_manual_review"],{"model":m,"opportunity_id":"a"})
                self.assertFalse(r["execution_authorized"])
                self.assertFalse(r["account_coverage_authenticated"])
    def test_wrong_opportunity_same_model(self):
        p=packet();p["context"]["opportunity_id"]="other"
        p["budget_scope"]=budget_binding(context=p["context"],ledger_inputs=p["ledger_inputs"],known_at=p["context"]["as_of"],evidence_ref="synthetic",all_account_instruments=True)
        r=review(**p)
        self.assertIn("bound_opportunity_missing",r["blockers"])
        self.assertIn("condition:ifvg_invalidation_context_mismatch",r["blockers"])
        self.assertIsNone(r["contract_review"])
    def test_cross_instrument_feed_account_or_duration(self):
        for k,v in (("instrument","NQ"),("feed_id","other"),("account_scope","other"),("trigger_seconds",120)):
            p=packet();p["context"][k]=v
            r=review(**p)
            self.assertIn("account_budget_binding_mismatch",r["blockers"])
            self.assertIn("trigger_coverage_context_mismatch",r["blockers"])
            self.assertIsNone(r["candidate_for_manual_review"])
    def test_context_clock_identity_normalized_and_mismatch(self):
        p=packet();before=review(**p)
        p["context"]["as_of"]=p["context"]["as_of"].astimezone(timezone(timedelta(hours=2)))
        self.assertEqual(review(**p),before)
        p["context"]["as_of"]+=timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"differs"):review(**p)
    def test_budget_scope_missing_incomplete_or_early(self):
        p=packet();p["budget_scope"]=None
        self.assertIn("account_budget_scope_unresolved",review(**p)["blockers"])
        p=packet();p["budget_scope"]["all_account_instruments"]=False
        self.assertIn("account_budget_scope_incomplete",review(**p)["blockers"])
        p=packet();p["budget_scope"]["known_at"]-=timedelta(seconds=1)
        self.assertIn("account_budget_binding_precedes_evidence",review(**p)["blockers"])
    def test_budget_snapshot_change_and_prior_daily_trade(self):
        p=packet(session="ASIA_PM",mode="one_daily")
        p["ledger_inputs"]["prior_execution_coverage"]=prior_cov(p["ledger_inputs"])
        p["ledger_inputs"]["execution_reports"]=[report(AM+timedelta(minutes=5))]
        r=review(**p)
        self.assertIn("account_budget_binding_mismatch",r["blockers"])
        self.assertIn("applicable_budget_consumed_reported",r["blockers"])
        self.assertIsNone(r["contract_review"])
    def test_future_evidence_and_future_event_isolation(self):
        p=packet();base=review(**p)
        future=p["context"]["as_of"]+timedelta(seconds=1)
        p["ledger_inputs"]["events"].append(dict(opportunity_id="unseen",model="M2",state="observed",event_at=future,known_at=future,evidence_ref="future"))
        self.assertEqual(review(**p),base)
        p["conditions"]["ifvg_invalidation"]["available_at"]=future
        p["trigger_coverage"]["available_at"]=future
        r=review(**p)
        self.assertIn("condition:ifvg_invalidation_future",r["blockers"])
        self.assertIn("trigger_coverage_future",r["blockers"])
        self.assertIsNone(r["condition_evidence"]["ifvg_invalidation"])
    def test_missing_and_rejected_conditions_remain_blockers(self):
        p=packet();del p["conditions"]["path_clarity"]
        r=review(**p)
        self.assertIn("contract:review_condition_unresolved",r["blockers"])
        p=packet();p["conditions"]["ifvg_invalidation"]["value"]="rejected"
        self.assertIn("contract:review_condition_rejected",review(**p)["blockers"])
    def test_scope_cannot_be_known_in_future(self):
        p=packet();p["budget_scope"]["known_at"]+=timedelta(seconds=1)
        r=review(**p)
        self.assertIn("account_budget_scope_future",r["blockers"])
        self.assertIsNone(r["budget_scope_evidence"])
    def test_input_not_mutated_and_manifest(self):
        p=packet();before=deepcopy(p);review(**p);self.assertEqual(p,before)
        r=verify_current(build,PUBLIC)
        self.assertEqual(r["ready_cases"],0)
        self.assertTrue(all(x["candidate_for_manual_review"] is None for x in r["source_cases"].values()))
