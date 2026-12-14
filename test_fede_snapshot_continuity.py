"""Section 538: later position snapshots cannot silently rewrite prior knowledge."""
import unittest
from copy import deepcopy
from datetime import timedelta
from fede_2026_position_budget_lifecycle import review
from test_fede_2026_position_budget_lifecycle import fixture, bind

OP = "new_opportunity_evidence_claimed_known_at_earlier_cut"
EX = "new_execution_evidence_claimed_known_at_earlier_cut"
PLAN = "earlier_budget_plan_evidence_not_preserved"
DAY = "earlier_day_suitability_evidence_not_preserved"


def earlier_cut(q):
    return q["risk_inputs"]["context_packet"]["ledger_inputs"]["as_of"]


def add_opportunity(q, model, terminal, known_late=False):
    cut = earlier_cut(q)
    for i, state in enumerate(("observed", "available", terminal) if terminal != "rejected" else ("observed", "rejected")):
        at = cut - timedelta(seconds=30-i)
        known = cut + timedelta(seconds=1+i) if known_late else at
        q["ledger_inputs"]["events"].append(dict(opportunity_id="new", model=model,
            state=state, event_at=at, known_at=known, evidence_ref="synthetic additional review"))


class SnapshotContinuityTests(unittest.TestCase):
    def check(self, q):
        bind(q)
        before = deepcopy(q)
        r = review(**q)
        self.assertEqual(q, before)
        self.assertTrue(r["session_slot_consumed_from_supplied_entry"])
        self.assertFalse(r["slot_released_by_exit"])
        self.assertFalse(r["reentry_authorized"])
        self.assertFalse(r["execution_authorized"])
        return r

    def test_earlier_unknown_opportunities_cannot_be_inserted(self):
        for model in ("M1", "M2", "M3"):
            for terminal in ("rejected", "missed", "invalidated", "taken"):
                with self.subTest(model=model, terminal=terminal):
                    q = fixture()
                    add_opportunity(q, model, terminal)
                    self.assertIn(OP, self.check(q)["blockers"])

    def test_later_known_evidence_is_not_prior_knowledge(self):
        q = fixture()
        add_opportunity(q, "M2", "invalidated", known_late=True)
        r = self.check(q)
        self.assertNotIn(OP, r["blockers"])
        self.assertIn("retrospective_event_evidence_present", r["blockers"])

    def test_new_prior_execution_report_is_detected(self):
        q = fixture()
        at = earlier_cut(q) - timedelta(seconds=10)
        q["ledger_inputs"]["execution_reports"].append(dict(trade_id="other",
            opportunity_id=None, event_at=at, known_at=at, evidence_ref="synthetic"))
        self.assertIn(EX, self.check(q)["blockers"])
        q["ledger_inputs"]["execution_reports"][-1]["known_at"] = earlier_cut(q) + timedelta(seconds=1)
        r = self.check(q)
        self.assertNotIn(EX, r["blockers"])
        self.assertIn("retrospective_execution_evidence_present", r["blockers"])

    def test_same_mode_budget_provenance_cannot_be_swapped(self):
        q = fixture()
        q["ledger_inputs"]["budget_plan"]["evidence_ref"] = "replacement"
        r = self.check(q)
        self.assertIn(PLAN, r["blockers"])
        self.assertNotIn("budget_plan_changed_or_unresolved", r["blockers"])

    def test_day_suitability_rewrite_and_new_assessment_distinguished(self):
        q = fixture()
        q["ledger_inputs"]["day_suitability"]["evidence_ref"] = "replacement"
        self.assertIn(DAY, self.check(q)["blockers"])
        q["ledger_inputs"]["day_suitability"]["known_at"] = earlier_cut(q) + timedelta(seconds=1)
        q["ledger_inputs"]["day_suitability"]["value"] = False
        r = self.check(q)
        self.assertNotIn(DAY, r["blockers"])
        self.assertIn("unsuitable_day_reported", r["blockers"])
        q["ledger_inputs"]["day_suitability"] = None
        self.assertIn(DAY, self.check(q)["blockers"])

    def test_ordinary_extension_is_unchanged(self):
        r = self.check(fixture())
        self.assertTrue(r["ledger_execution_linked"])
        self.assertFalse(set((OP, EX, PLAN, DAY)) & set(r["blockers"]))

    def test_new_model_after_cut_is_not_retroactively_blocked(self):
        q = fixture()
        cut = earlier_cut(q)
        q["ledger_inputs"]["events"].append(dict(opportunity_id="later", model="M3",
            state="observed", event_at=cut+timedelta(seconds=3),
            known_at=cut+timedelta(seconds=3), evidence_ref="synthetic"))
        r = self.check(q)
        self.assertNotIn(OP, r["blockers"])
        self.assertIn("opportunity_history_unresolved", r["blockers"])


if __name__ == "__main__":
    unittest.main()
