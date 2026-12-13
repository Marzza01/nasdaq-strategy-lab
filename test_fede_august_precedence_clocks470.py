import unittest,json
from fede_august_precedence_clocks470 import project,synthetic,build,PUBLIC
from fede_august_session_review422 import run_request
from fede_local_journal_store import canonical
class ClockTests(unittest.TestCase):
    def row(self,mode):return next(x for x in project(**synthetic(mode))["opportunities"] if x["opportunity_id"]=="later")
    def test_coverage_not_backdated(self):
        a=self.row("late_coverage");b=self.row("contemporaneous")
        self.assertEqual(a["event_snapshot"]["prior_states"],{"M1":"unresolved"})
        self.assertEqual(a["retrospective_current_prior_states"],{"M1":"no_entry"})
        self.assertEqual(b["event_snapshot"]["prior_states"],{"M1":"no_entry"})
        self.assertEqual(b["event_snapshot"]["budget_status"],"not_consumed_reported")
    def test_ties_and_overlap(self):
        a=self.row("tie");b=self.row("overlap")
        self.assertEqual(a["same_event_clock_ids"],["other"])
        self.assertEqual(b["same_event_clock_ids"],[])
        self.assertEqual(b["event_snapshot"]["other_active_ids"],["other"])
    def test_late_knowledge(self):
        a=self.row("late_available")
        self.assertEqual(a["event_snapshot"]["opportunity_state"],"observed")
        self.assertEqual(a["knowledge_snapshot"]["opportunity_state"],"available")
        self.assertEqual(self.row("late_missed")["prior_missed_not_known_strictly_before"],["earlier"])
        self.assertEqual(self.row("missed")["prior_missed_not_known_strictly_before"],[])
    def test_budget_and_m3(self):
        self.assertEqual(self.row("reported_taken")["event_snapshot"]["budget_status"],"consumed_reported")
        self.assertEqual(self.row("m3")["event_snapshot"]["prior_states"],{"M1":"no_entry","M2":"no_entry"})
    def test_joint_opt_in(self):
        q=json.loads(json.dumps(synthetic("contemporaneous"),default=lambda x:x.isoformat()))
        req=dict(ledger=q,dossiers=dict.fromkeys(("M1","M2","M3")))
        old=run_request(req);new=run_request(req,include_precedence=True)
        self.assertEqual(new["session_review"],old)
        self.assertFalse(new["execution_authorized"])
        self.assertIsNone(new["selected_model"])
        self.assertEqual(new["precedence"]["current_budget_sha256"],__import__("fede_local_journal_store").digest(old["budget_review"]))
    def test_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
