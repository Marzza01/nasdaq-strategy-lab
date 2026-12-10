import unittest,json
from fede_2026_aug20_session_coexistence import build,PUBLIC,synthetic

class CoexistenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_report(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(self.r["synthetic_controls"]),24)
    def test_actual_unknown(self):
        a=self.r["actual_source_review"]
        self.assertEqual(set(a["model_states"].values()),{"unresolved"})
        self.assertIsNone(a["session_taken"])
        self.assertEqual(a["covered_scopes"],[])
        self.assertFalse(a["contract_invoked"])
    def test_taken_consumes_budget(self):
        for row in self.r["synthetic_controls"]:
            if row["prior_hypothetical_state"]=="taken":
                self.assertTrue(row["session_taken"])
                self.assertEqual(row["budget"],"consumed_reported")
                self.assertFalse(row["contract_invoked"])
    def test_missed_distinct_from_taken(self):
        for m in ("M1","M2"):
            r=synthetic(m,"missed","complete_reconciled")
            self.assertFalse(r["session_taken"])
            self.assertEqual(r["budget"],"not_consumed_reported")
            self.assertTrue(r["missed_m3_requires_adjudication"])
            self.assertFalse(r["strict_m3_fallback"])
            self.assertFalse(r["manual_review_ready"])
    def test_rejection_and_native_data(self):
        for m in ("M1","M2"):
            r=synthetic(m,"rejected","unavailable")
            self.assertTrue(r["strict_m3_fallback"])
            self.assertIn("contract:trigger_data_not_reconciled",r["blockers"])
            self.assertFalse(r["manual_review_ready"])
            r=synthetic(m,"rejected","complete_reconciled")
            self.assertTrue(r["manual_review_ready"])
            self.assertEqual(r["candidate_for_manual_review"],"M3")
    def test_remaining_cases_blocked(self):
        for m in ("M1","M2"):
            for state in ("unresolved","invalidated","available"):
                r=synthetic(m,state,"complete_reconciled")
                self.assertFalse(r["manual_review_ready"])
                self.assertFalse(r["contract_invoked"])
    def test_no_authorization(self):
        self.assertEqual(self.r["source_assertions_added"],0)
        self.assertFalse(self.r["execution_authorized"])
        self.assertTrue(all(not r["execution_authorized"] and r["synthetic"] for r in self.r["synthetic_controls"]))
