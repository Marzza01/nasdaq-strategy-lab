"""Cadence compatibility is an engineering gate, not source adjudication."""
import unittest
from fede_2026_model_review_contract import review,MODELS,SUPPORTED_TRIGGER_SECONDS
from fede_2026_bound_context_review import review as bound_review,context_identity,budget_binding
from fede_2026_risk_position_review import review_plan
from fede_2026_synthetic_pipeline import prepare
from test_fede_2026_model_review_contract import case,a
from test_fede_2026_bound_context_review import packet
from test_fede_2026_risk_position_review import fixture

def rebind(p,sec):
    ctx=p["context"];ctx["trigger_seconds"]=sec
    _,h=context_identity(ctx)
    p["budget_scope"]=budget_binding(context=ctx,ledger_inputs=p["ledger_inputs"],
      known_at=ctx["as_of"],evidence_ref="synthetic scope",all_account_instruments=True)
    for ev in list(p["conditions"].values())+[p["trigger_coverage"]]:ev["context_sha256"]=h
    return h

class CadenceTests(unittest.TestCase):
    def test_each_model_compatible_and_incompatible(self):
        for m in MODELS:
            for sec in (1,30,60,120):
                with self.subTest(model=m,seconds=sec):
                    r=review(**case(m,sec))
                    self.assertEqual(r["status"],"manual_case_review_ready" if sec==SUPPORTED_TRIGGER_SECONDS[m] else "abstain_or_review")
                    self.assertEqual("trigger_cadence_not_supported" in r["blockers"],sec!=SUPPORTED_TRIGGER_SECONDS[m])
                    self.assertFalse(r["execution_authorized"])
    def test_unknown_model_not_inferred_from_cadence(self):
        q=case("M3",30);q["opportunities"]["M1"]=None
        r=review(**q)
        self.assertIsNone(r["candidate_for_review"])
        self.assertNotIn("trigger_cadence_not_supported",r["blockers"])
        self.assertEqual(r["status"],"abstain_or_review")
    def test_selected_model_not_any_active_model(self):
        q=case("M1",30);q["opportunities"]["M3"]=a("available")
        r=review(**q,same_clock_selection=a("M1"))
        self.assertIn("trigger_cadence_not_supported",r["blockers"])
        self.assertEqual(r["status"],"abstain_or_review")
    def test_bound_context_rebound_incompatible(self):
        for m in MODELS:
            for session in ("NY_AM","ASIA_PM"):
                p=packet(m,session);rebind(p,60 if m=="M3" else 30)
                r=bound_review(**p)
                self.assertIn("contract:trigger_cadence_not_supported",r["blockers"])
                self.assertIsNone(r["candidate_for_manual_review"])
                self.assertFalse(r["execution_authorized"])
    def test_risk_and_synthetic_preserve_blocker(self):
        q=fixture();h=rebind(q["context_packet"],30);q["plan"]["context_sha256"]=h
        r=review_plan(**q)
        self.assertTrue(r["planned_risk_within_cap"])
        self.assertIn("contract:trigger_cadence_not_supported",r["blockers"])
        self.assertEqual(r["status"],"abstain_or_review")
        t=dict(context_sha256=h,risk_plan_sha256=r["risk_plan_sha256"],price=110,
          known_at=q["context_packet"]["context"]["as_of"],evidence_ref="synthetic")
        s=prepare(**q,target=t)
        self.assertIn("contract:trigger_cadence_not_supported",s["frozen"]["blockers"])
        self.assertEqual(s["status"],"abstain_or_review")
