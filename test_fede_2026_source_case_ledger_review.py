import json,unittest
from copy import deepcopy
from fede_2026_source_case_ledger_review import build,review_case,PUBLIC,INPUTS,ROOT

class SourceCaseLedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=build()
        cls.raw=json.loads((ROOT/"reports"/INPUTS["cases"]).read_text(encoding="utf-8"))["cases"]
    def test_reproducible_and_no_adjudication(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(self.r["reviewed_cases"],3)
        self.assertEqual(self.r["ready_cases"],0)
        self.assertEqual(self.r["new_ledger_events"],0)
        self.assertEqual(self.r["archived_cohort_unchanged"],2573)
    def test_each_case_remains_unresolved(self):
        for m,x in self.r["cases"].items():
            r=x["integrated_review"];b=r["budget_review"];l=b["ledger"]
            self.assertEqual(r["status"],"abstain_or_review")
            self.assertIsNone(r["contract_review"])
            self.assertIsNone(r["candidate_for_manual_review"])
            self.assertEqual(set(l["model_states"].values()),{"unresolved"})
            self.assertEqual(l["covered_scopes"],[])
            self.assertIsNone(b["session_trade_taken"])
            self.assertIsNone(b["earlier_day_trade_taken"])
            self.assertEqual(b["applicable_budget_status"],"unresolved")
            self.assertIn("budget_plan_unresolved",r["blockers"])
            self.assertIn("execution_history_incomplete",r["blockers"])
            self.assertFalse(x["documentary_evidence_used_as_ledger_event"])
            self.assertFalse(r["execution_authorized"])
    def test_comparators_not_source_decisions(self):
        for m,x in self.r["cases"].items():
            self.assertEqual(x["direct_contract_comparator"],self.raw[m]["contract_result"])
            self.assertIsNone(x["source_decision_time"])
            self.assertIsNone(x["source_selected_model_at_decision"])
            self.assertTrue(all(v is None for v in x["unresolved_evidence_requirements"].values()))
    def test_reject_unreviewed_promotion(self):
        x=deepcopy(self.raw["M2"])
        x["fields"]["liquidity_selection"]["decision_time_assertion"]="confirmed"
        with self.assertRaisesRegex(ValueError,"migration"):review_case("M2",x)
        x=deepcopy(self.raw["M3"]);x["contract_result"]["status"]="ready"
        with self.assertRaisesRegex(ValueError,"differs"):review_case("M3",x)
