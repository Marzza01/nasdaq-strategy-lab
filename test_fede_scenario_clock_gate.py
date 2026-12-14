"""Acceptance of confirmed source-clock gating for manual scenario candidates."""
import unittest
from copy import deepcopy
from datetime import date, datetime, time, timedelta, timezone

from fede_2026_opportunity_ledger_review import bounds, NY
from fede_2026_session_budget_review import review_budget
from fede_2026_source_schedule import review_source_schedule
from fede_august_session_complete516 import project_scenario_precedence
from fede_local_journal_store import digest


class ScenarioClockGateTests(unittest.TestCase):
    def fixture(self, day, session, model, close=False, missed=False):
        start, end = bounds(day, session)
        cut = end if close else end-timedelta(microseconds=1)
        def event(oid, m, state, minute):
            at = start+timedelta(minutes=minute)
            return dict(opportunity_id=oid, model=m, state=state,
                        event_at=at, known_at=at, evidence_ref="fixture")
        events = [event("a", model, "observed", 1), event("a", model, "available", 2)]
        if missed:
            events += [event("b", "M1", "observed", 1), event("b", "M1", "available", 2),
                       event("b", "M1", "missed", 3)]
        q = dict(day=day, session=session, as_of=cut, events=events,
                 coverage=[dict(scope=m, start=start, end=cut, known_at=cut, evidence_ref="fixture")
                           for m in ("M1", "M2", "M3", "execution")],
                 day_suitability=dict(value=True, known_at=start, evidence_ref="fixture"),
                 budget_plan=dict(value="one_each_session", known_at=start, evidence_ref="fixture"))
        budget = review_budget(**q)
        base = dict(budget_review=budget, review_sha256="fixture-parent",
                    cases={m: None for m in ("M1", "M2", "M3")})
        base["cases"][model] = dict(model=model, instrument="MNQ", feed_id="fixture",
                                   cut=cut.isoformat(), row_hash="fixture-row")
        block = dict(opportunities={m: dict(state=s, known_at=cut, evidence_ref="fixture")
                                    for m, s in budget["ledger"]["model_states"].items()},
                     trade_already_taken=dict(value=False, known_at=cut, evidence_ref="fixture"),
                     day_conditions_good=dict(value=True, known_at=cut, evidence_ref="fixture"),
                     binding=dict(day=day, session=session, as_of=cut, known_at=cut,
                                  parent_session_sha256="fixture-parent", budget_sha256=digest(budget),
                                  instrument="MNQ", feed_id="fixture", evidence_ref="fixture"))
        return base, q, block

    def assert_safe(self, result):
        for obj in (result, result["review"]):
            for flag in ("execution_authorized", "trade_signal", "backtest_trade", "live_order"):
                self.assertIs(obj[flag], False)
        self.assertEqual(result["scenario_precedence_sha256"],
                         digest({k:v for k,v in result.items() if k!="scenario_precedence_sha256"}))

    def test_last_instant_and_exact_close_both_sessions_and_dst(self):
        for day in (date(2026, 8, 20), date(2026, 12, 8)):
            for session in ("NY_AM", "ASIA_PM"):
                for model in ("M1", "M2", "M3"):
                    for close in (False, True):
                        with self.subTest(day=day, session=session, model=model, close=close):
                            base, q, block = self.fixture(day, session, model, close)
                            r = project_scenario_precedence(base, q, block)
                            phase = review_source_schedule(q["as_of"])["phase"]
                            self.assertEqual(phase, "outside" if close else "operating_window")
                            self.assertEqual(r["review"]["selected_scenario_for_manual_review"], None if close else model)
                            self.assertEqual(r["review"]["status"], "outside_half_open_operating_window" if close else "manual_review_in_source_order")
                            self.assertIs(r["review"]["m3_no_entry_fallback_satisfied"], not close and model=="M3")
                            self.assertIs(r["review"]["m3_after_missed_requires_adjudication"], False)
                            self.assert_safe(r)

    def test_missed_fallback_cleared_at_close(self):
        for session in ("NY_AM", "ASIA_PM"):
            with self.subTest(session=session):
                base, q, block = self.fixture(date(2026, 12, 8), session, "M3", True, True)
                r = project_scenario_precedence(base, q, block)
                self.assertEqual(r["review"]["status"], "outside_half_open_operating_window")
                self.assertIsNone(r["review"]["selected_scenario_for_manual_review"])
                self.assertEqual(r["review"]["missed_earlier_opportunities"], ["M1"])
                self.assertFalse(r["review"]["m3_after_missed_requires_adjudication"])
                self.assert_safe(r)

    def test_ledger_rejects_preparation_and_after_close(self):
        for session in ("NY_AM", "ASIA_PM"):
            base, q, block = self.fixture(date(2026, 12, 8), session, "M1")
            start, end = bounds(q["day"], session)
            for cut in (start-timedelta(minutes=15), start-timedelta(microseconds=1), end+timedelta(microseconds=1)):
                with self.subTest(session=session, cut=cut), self.assertRaisesRegex(ValueError, "Cutoff outside source window"):
                    review_budget(**dict(q, as_of=cut))

    def test_projection_defense_against_wrong_source_window_and_calendar(self):
        # Direct projection boundary: intentionally rebind a synthetic parent to
        # clocks the upstream ledger would reject. No actual dossier is asserted.
        day = date(2026, 12, 8)
        for hour, minute in ((8, 30), (9, 15), (9, 45), (19, 45), (21, 31)):
            with self.subTest(hour=hour, minute=minute):
                base, q, block = self.fixture(day, "ASIA_PM", "M3")
                cut = datetime.combine(day, time(hour, minute), NY).astimezone(timezone.utc)
                q["as_of"] = cut
                block["binding"].update(as_of=cut, known_at=cut)
                for item in list(block["opportunities"].values())+[block["trade_already_taken"],block["day_conditions_good"]]:
                    item["known_at"] = cut
                base["cases"]["M3"]["cut"] = cut.isoformat()
                r = project_scenario_precedence(base, q, block)
                self.assertIsNone(r["review"]["selected_scenario_for_manual_review"])
                self.assertEqual(r["review"]["status"], "outside_half_open_operating_window")
                self.assert_safe(r)
        base, q, block = self.fixture(day, "ASIA_PM", "M1")
        # Evening in NY falls on the next UTC date; the UTC date is not the source civil date.
        self.assertNotEqual(q["as_of"].date(), day)
        q["day"] = block["binding"]["day"] = q["as_of"].date()
        with self.assertRaisesRegex(ValueError, "source calendar"):
            project_scenario_precedence(base, q, block)


if __name__ == "__main__":
    unittest.main()
