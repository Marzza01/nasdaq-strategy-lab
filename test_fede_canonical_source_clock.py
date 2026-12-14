"""Acceptance of the single definitive clock for local session review."""
import unittest
from datetime import date, datetime, time, timedelta, timezone
from unittest.mock import patch

from fede_2026_source_schedule import (
    NY, SESSION_SOURCE_WINDOWS, SOURCE_WINDOWS, source_session_bounds,
    review_source_schedule,
)
from fede_2026_opportunity_ledger_review import bounds, review
from fede_2026_session_budget_review import review_budget


class CanonicalSourceClockTests(unittest.TestCase):
    def test_every_2026_civil_date_and_session_boundaries(self):
        # Independent expected wall clocks, not derived from production constants.
        for i in range(365):
            day = date(2026, 1, 1) + timedelta(days=i)
            for session, label, opening, closing in (
                ("NY_AM", "ny_am_0930_1100", time(9, 30), time(11)),
                ("ASIA_PM", "asia_pm_2000_2130", time(20), time(21, 30)),
            ):
                with self.subTest(day=day, session=session):
                    start = datetime.combine(day, opening, NY).astimezone(timezone.utc)
                    end = datetime.combine(day, closing, NY).astimezone(timezone.utc)
                    self.assertEqual(source_session_bounds(day, session), (start, end))
                    self.assertEqual(bounds(day, session), (start, end))
                    self.assertEqual(SESSION_SOURCE_WINDOWS[session], label)
                    self.assertEqual(end-start, timedelta(minutes=90))
                    prep = start-timedelta(minutes=15)
                    tick = timedelta(microseconds=1)
                    for cut, phase in ((prep-tick, "outside"), (prep, "preparation"),
                                       (start-tick, "preparation"), (start, "operating_window"),
                                       (end-tick, "operating_window"), (end, "outside")):
                        result = review_source_schedule(cut)
                        self.assertEqual(result["ny_calendar_date"], day.isoformat())
                        self.assertEqual(result["phase"], phase)
                        self.assertEqual(result["source_window"], None if phase == "outside" else label)
                        for flag in ("execution_authorized", "backtest_authorized", "trading_date_adjudicated"):
                            self.assertIs(result[flag], False)

    def test_ledger_delegates_to_source_window_definition(self):
        day = date(2026, 12, 8)
        # Mutate only a temporary test mapping to prove actual delegation.
        with patch.dict(SOURCE_WINDOWS, {"asia_pm_2000_2130": (time(20, 5), time(21, 35))}):
            start, end = bounds(day, "ASIA_PM")
            self.assertEqual(start.astimezone(NY).time(), time(20, 5))
            self.assertEqual(end.astimezone(NY).time(), time(21, 35))
            self.assertEqual(review_source_schedule(start)["phase"], "operating_window")
        self.assertEqual(bounds(day, "ASIA_PM")[0].astimezone(NY).time(), time(20))

    def test_invalid_dates_and_legacy_sessions_rejected(self):
        day = date(2026, 12, 8)
        for bad_day, session in ((datetime(2026, 12, 8), "NY_AM"), (day.isoformat(), "NY_AM"),
                                 (day, "asia"), (day, "ASIA_AM"), (day, "ny_am"), (day, None), (day, [])):
            for fn in (bounds, source_session_bounds):
                with self.subTest(day=bad_day, session=session, fn=fn.__name__), self.assertRaises(ValueError):
                    fn(bad_day, session)
        morning = datetime.combine(day, time(8, 30), NY)
        self.assertTrue(review_source_schedule(morning)["legacy_morning_asia_interval"])
        self.assertIsNone(review_source_schedule(morning)["source_window"])

    def test_real_ledger_and_budget_share_open_and_close_semantics(self):
        for day in (date(2026, 3, 7), date(2026, 3, 8), date(2026, 10, 31), date(2026, 11, 1)):
            for session in ("NY_AM", "ASIA_PM"):
                start, end = bounds(day, session)
                for cut in (start, end-timedelta(microseconds=1), end):
                    with self.subTest(day=day, session=session, cut=cut):
                        q = dict(day=day, session=session, as_of=cut, events=[],
                                 coverage=[dict(scope=m, start=start, end=cut, known_at=cut, evidence_ref="fixture")
                                           for m in ("M1", "M2", "M3", "execution")],
                                 day_suitability=dict(value=True, known_at=start, evidence_ref="fixture"))
                        ledger = review(**q)
                        budget = review_budget(**q, budget_plan=dict(value="one_each_session", known_at=start, evidence_ref="fixture"))
                        self.assertEqual(budget["ledger"], ledger)
                        self.assertEqual(budget["applicable_budget_status"], "not_consumed_reported")
                        for obj in (ledger, budget):
                            self.assertEqual("outside_half_open_operating_window" in obj["blockers"], cut == end)
                            self.assertIs(obj["execution_authorized"], False)
                        self.assertEqual(review_source_schedule(cut)["phase"], "outside" if cut == end else "operating_window")
                for cut in (start-timedelta(microseconds=1), end+timedelta(microseconds=1)):
                    with self.subTest(day=day, session=session, cut=cut), self.assertRaisesRegex(ValueError, "Cutoff outside source window"):
                        review(day=day, session=session, as_of=cut, events=[], coverage=[])


if __name__ == "__main__":
    unittest.main()
