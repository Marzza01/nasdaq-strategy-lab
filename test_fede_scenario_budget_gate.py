"""Acceptance of the manual precedence gate against real local budget/ledger logic."""
import unittest
from datetime import date, datetime, time, timedelta
from copy import deepcopy

from fede_2026_opportunity_ledger_review import bounds, clock, NY
from fede_2026_session_budget_review import review_budget
from fede_august_session_complete516 import project_scenario_precedence
from fede_local_journal_store import digest


class ScenarioBudgetGateTests(unittest.TestCase):
    def fixture(self, mode="one_each_session", model="M1", prior=False,
                prior_coverage=False, execution_coverage=True, late_plan=False,
                current_trade=False, good=True, missed=False):
        day = date(2026, 8, 20)
        session = "ASIA_PM"
        start, _ = bounds(day, session)
        cut = start + timedelta(minutes=20)
        def event(oid, m, state, minute):
            at = start + timedelta(minutes=minute)
            return dict(opportunity_id=oid, model=m, state=state,
                        event_at=at, known_at=at, evidence_ref="fixture")
        events = [event("a", model, "observed", 1), event("a", model, "available", 2)]
        if missed:
            events += [event("b", "M1", "observed", 1),
                       event("b", "M1", "available", 2), event("b", "M1", "missed", 3)]
        scopes = ["M1", "M2", "M3"] + (["execution"] if execution_coverage else [])
        reports = []
        def report(tid, when):
            return dict(trade_id=tid, opportunity_id=None, event_at=when,
                        known_at=when, evidence_ref="fixture")
        if prior:
            reports.append(report("prior", bounds(day, "NY_AM")[0] + timedelta(minutes=5)))
        if current_trade:
            reports.append(report("current", start + timedelta(minutes=5)))
        q = dict(day=day, session=session, as_of=cut, events=events,
                 coverage=[dict(scope=m, start=start, end=cut, known_at=cut,
                                evidence_ref="fixture") for m in scopes],
                 day_suitability=dict(value=good, known_at=start, evidence_ref="fixture"),
                 budget_plan=None if mode is None else dict(value=mode, known_at=cut if late_plan else start, evidence_ref="fixture"),
                 execution_reports=reports,
                 prior_execution_coverage=dict(start=clock(datetime.combine(day, time(0), NY)),
                      end=start, known_at=start, evidence_ref="fixture") if prior_coverage else None)
        budget = review_budget(**q)
        base = dict(budget_review=budget, review_sha256="fixture-parent", cases={m: None for m in ("M1", "M2", "M3")})
        base["cases"][model] = dict(model=model, instrument="MNQ", feed_id="fixture", cut=cut.isoformat(), row_hash="fixture-row")
        block = dict(opportunities={m: dict(state=s, known_at=cut, evidence_ref="fixture") for m, s in budget["ledger"]["model_states"].items()},
                     trade_already_taken=dict(value=budget["session_trade_taken"], known_at=cut, evidence_ref="fixture"),
                     day_conditions_good=dict(value=good, known_at=cut, evidence_ref="fixture"),
                     binding=dict(day=day, session=session, as_of=cut, known_at=cut, parent_session_sha256="fixture-parent",
                         budget_sha256=digest(budget), instrument="MNQ", feed_id="fixture", evidence_ref="fixture"))
        return base, q, block

    def assert_safe(self, result):
        for obj in (result, result["review"]):
            for key in ("execution_authorized", "trade_signal", "backtest_trade", "live_order"):
                self.assertIs(obj[key], False, key)
        self.assertEqual(result["scenario_precedence_sha256"], digest({k:v for k,v in result.items() if k!="scenario_precedence_sha256"}))

    def test_prior_trade_is_daily_not_current_session(self):
        for mode, expected, selected in (("one_daily", "applicable_budget_consumed_reported", None),
                                        ("one_each_session", "manual_review_in_source_order", "M1")):
            with self.subTest(mode=mode):
                base, q, block = self.fixture(mode=mode, prior=True)
                r = project_scenario_precedence(base, q, block)
                self.assertEqual(r["review"]["status"], expected)
                self.assertEqual(r["review"]["selected_scenario_for_manual_review"], selected)
                self.assertIs(r["review"]["trade_already_taken"], False)
                self.assertIs(r["budget_crosscheck"]["ledger_session_trade_taken"], False)
                self.assertTrue(base["budget_review"]["earlier_day_trade_taken"])
                self.assert_safe(r)

    def test_unresolved_budget_never_selects_a_candidate(self):
        for opts in (dict(mode="one_daily"), dict(mode=None), dict(execution_coverage=False),
                     dict(late_plan=True)):
            for model in ("M1", "M2", "M3"):
                with self.subTest(opts=opts, model=model):
                    base, q, block = self.fixture(model=model, **opts)
                    # A manual assertion of no current trade cannot substitute for
                    # unresolved coverage or a plan known only after session start.
                    block["trade_already_taken"]["value"] = False
                    r = project_scenario_precedence(base, q, block)
                    self.assertEqual(r["review"]["status"], "applicable_budget_unresolved")
                    self.assertIsNone(r["review"]["selected_scenario_for_manual_review"])
                    self.assertFalse(r["review"]["m3_no_entry_fallback_satisfied"])
                    self.assertFalse(r["review"]["m3_after_missed_requires_adjudication"])
                    self.assert_safe(r)

    def test_consumed_daily_budget_does_not_certify_m3_after_missed(self):
        base, q, block = self.fixture(mode="one_daily", model="M3", prior=True, missed=True)
        r = project_scenario_precedence(base, q, block)
        self.assertEqual(r["review"]["status"], "applicable_budget_consumed_reported")
        self.assertIsNone(r["review"]["selected_scenario_for_manual_review"])
        self.assertFalse(r["review"]["m3_after_missed_requires_adjudication"])
        self.assertEqual(r["review"]["missed_earlier_opportunities"], ["M1"])
        self.assert_safe(r)

    def test_resolved_budget_preserves_manual_precedence(self):
        for model in ("M1", "M2", "M3"):
            for mode in ("one_daily", "one_each_session"):
                with self.subTest(model=model, mode=mode):
                    base, q, block = self.fixture(mode=mode, model=model, prior_coverage=True)
                    r = project_scenario_precedence(base, q, block)
                    self.assertEqual(r["review"]["selected_scenario_for_manual_review"], model)
                    self.assertIs(r["review"]["m3_no_entry_fallback_satisfied"], model=="M3")
                    self.assert_safe(r)
        base, q, block = self.fixture(model="M3", missed=True)
        r = project_scenario_precedence(base, q, block)
        self.assertEqual(r["review"]["status"], "manual_review_after_missed_opportunity")
        self.assertTrue(r["review"]["m3_after_missed_requires_adjudication"])
        self.assertFalse(r["review"]["m3_no_entry_fallback_satisfied"])
        self.assert_safe(r)

    def test_conflicting_current_session_claims_rejected(self):
        for opts, claim in ((dict(current_trade=True), False), (dict(current_trade=True), None),
                            (dict(), True), (dict(), None), (dict(mode="one_daily", prior=True), True),
                            (dict(mode="one_daily"), True)):
            with self.subTest(opts=opts, claim=claim):
                base, q, block = self.fixture(**opts)
                block["trade_already_taken"]["value"] = claim
                with self.assertRaisesRegex(ValueError, "conflicts with"):
                    project_scenario_precedence(base, q, block)

    def test_current_trade_and_unsuitable_day_remain_blocked(self):
        for opts, status in ((dict(current_trade=True), "session_trade_budget_consumed"),
                             (dict(good=False), "day_conditions_not_suitable")):
            with self.subTest(opts=opts):
                base, q, block = self.fixture(**opts)
                r = project_scenario_precedence(base, q, block)
                self.assertEqual(r["review"]["status"], status)
                self.assertIsNone(r["review"]["selected_scenario_for_manual_review"])
                self.assert_safe(r)

    def test_identity_and_future_evidence_still_rejected(self):
        base, q, block = self.fixture()
        for field in ("budget_sha256", "parent_session_sha256", "feed_id"):
            with self.subTest(field=field):
                bad = deepcopy(block)
                bad["binding"][field] = "changed"
                with self.assertRaises(ValueError):
                    project_scenario_precedence(base, q, bad)
        bad = deepcopy(block)
        bad["opportunities"]["M1"]["known_at"] += timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError, "future evidence"):
            project_scenario_precedence(base, q, bad)


if __name__ == "__main__":
    unittest.main()
