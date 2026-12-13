import unittest,json
from fede_august_missed_opportunity451 import documentary,compare,fixture,build,PUBLIC
class MissedContextTests(unittest.TestCase):
    def test_source_boundary(self):
        r=documentary();self.assertTrue(r["missed_opportunity_other_possibility_described"])
        self.assertFalse(r["automatic_missed_eligibility_confirmed"])
    def test_absence_vs_missed(self):
        a=compare(**fixture("absent"));b=compare(**fixture("missed"))
        self.assertEqual(a["prior_model_states"],{"M1":"no_entry"})
        self.assertEqual(b["prior_model_states"],{"M1":"missed"})
        self.assertEqual(b["status"],"documented_missed_opportunity_context_requires_adjudication")
        self.assertIn("missed_opportunity_eligibility_unresolved",b["existing_ledger_blockers"])
        self.assertIsNone(b["selected_model"]);self.assertFalse(b["execution_authorized"])
    def test_consumed_and_unknown(self):
        for mode,status in (("taken","reported_execution_consumes_session"),("unknown_execution","execution_coverage_unresolved"),
                            ("unknown_earlier","earlier_history_unresolved"),("bad_day","day_suitability_not_confirmed")):
            self.assertEqual(compare(**fixture(mode))["status"],status)
    def test_late_evidence(self):
        r=compare(**fixture("late"));self.assertEqual(r["status"],"missed_chronology_requires_adjudication")
        self.assertFalse(r["prior_missed"][0]["known_before_later_availability"])
    def test_report_replay(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
