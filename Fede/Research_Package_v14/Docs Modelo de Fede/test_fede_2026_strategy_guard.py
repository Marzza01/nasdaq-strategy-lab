import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from fede_2026_risk_guard import Outcome, Session
from fede_2026_strategy_guard import Definitive2026StrategyGuard, SessionPhase
from test_fede_2026_model_adjudication import valid_record

UTC = timezone.utc


def confirmed_record(entry_time, session=Session.NY_AM, instrument="MNQ"):
    record = valid_record("M1")
    record["session"] = session.value
    record["instrument"] = instrument
    record["chart_evidence"]["captured_at"] = entry_time.isoformat()
    record["liquidity_take"]["timestamp"] = (entry_time - timedelta(minutes=2)).isoformat()
    record["poi_reaction"]["timestamp"] = (entry_time - timedelta(minutes=1)).isoformat()
    record["ifvg"]["timestamp"] = (entry_time - timedelta(seconds=30)).isoformat()
    record["entry"]["timestamp"] = entry_time.isoformat()
    return record


class SessionTimingTests(unittest.TestCase):
    def setUp(self):
        self.guard = Definitive2026StrategyGuard()

    def test_asia_pm_clock_not_legacy_morning(self):
        for dt,expected in (
            (datetime(2026,12,6,13,0,tzinfo=UTC),SessionPhase.OUTSIDE),
            (datetime(2026,12,6,14,30,tzinfo=UTC),SessionPhase.OUTSIDE),
            (datetime(2026,12,7,0,44,59,tzinfo=UTC),SessionPhase.OUTSIDE),
            (datetime(2026,12,7,0,45,tzinfo=UTC),SessionPhase.PREPARATION),
            (datetime(2026,12,7,1,0,tzinfo=UTC),SessionPhase.ACTIVE),
            (datetime(2026,12,7,2,29,59,tzinfo=UTC),SessionPhase.ACTIVE),
            (datetime(2026,12,7,2,30,tzinfo=UTC),SessionPhase.CLOSED),
        ):
            timing=self.guard.evaluate_session_timing(Session.ASIA,dt)
            self.assertEqual(timing.phase,expected)
            self.assertEqual(timing.preparation_start.isoformat(),"19:45:00")
            self.assertEqual(timing.session_start.isoformat(),"20:00:00")
            self.assertEqual(timing.session_end.isoformat(),"21:30:00")

    def test_asia_pm_dst_and_civil_date(self):
        dt=datetime(2026,8,21,0,15,tzinfo=UTC)
        timing=self.guard.evaluate_session_timing(Session.ASIA,dt)
        self.assertEqual(timing.phase,SessionPhase.ACTIVE)
        self.assertEqual(timing.local_timestamp.isoformat(),"2026-08-20T20:15:00-04:00")

    def test_ny_am_preparation_starts_15_minutes_before(self):
        dt = datetime(2026, 12, 6, 14, 20, tzinfo=UTC)  # 09:20 ET
        timing = self.guard.evaluate_session_timing(Session.NY_AM, dt)
        self.assertEqual(timing.phase, SessionPhase.PREPARATION)

    def test_ny_am_session_start_is_active(self):
        dt = datetime(2026, 12, 6, 14, 30, tzinfo=UTC)  # 09:30 ET
        timing = self.guard.evaluate_session_timing(Session.NY_AM, dt)
        self.assertEqual(timing.phase, SessionPhase.ACTIVE)

    def test_ny_am_session_end_is_closed(self):
        dt = datetime(2026, 12, 6, 16, 0, tzinfo=UTC)  # 11:00 ET
        timing = self.guard.evaluate_session_timing(Session.NY_AM, dt)
        self.assertEqual(timing.phase, SessionPhase.CLOSED)

    def test_daylight_saving_conversion_uses_new_york_zone(self):
        dt = datetime(2026, 3, 9, 13, 30, tzinfo=UTC)  # 09:30 EDT
        timing = self.guard.evaluate_session_timing(Session.NY_AM, dt)
        self.assertEqual(timing.local_timestamp.hour, 9)
        self.assertEqual(timing.local_timestamp.utcoffset().total_seconds(), -4 * 3600)
        self.assertEqual(timing.phase, SessionPhase.ACTIVE)

    def test_naive_timestamp_is_rejected(self):
        with self.assertRaises(ValueError):
            self.guard.evaluate_session_timing(Session.NY_AM, datetime(2026, 12, 6, 9, 45))


class StrategyGateTests(unittest.TestCase):
    def setUp(self):
        self.guard = Definitive2026StrategyGuard()
        self.valid_time = datetime(2026, 12, 6, 14, 45, tzinfo=UTC)  # 09:45 ET

    def request(self, **overrides):
        args = dict(
            trade_id="trade-1",
            session=Session.NY_AM,
            timestamp=self.valid_time,
            instrument="MNQ",
            risk_fraction="0.005",
            model_adjudication=confirmed_record(self.valid_time),
            clear_target=True,
            day_conditions_good=True,
        )
        args.update(overrides)
        return self.guard.request_trade(**args)

    def test_confirmed_2026_gates_allow_valid_manual_setup(self):
        decision = self.request()
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.code, "PERMITTED_BY_GUARDRAILS")

    def test_missing_model_adjudication_is_blocked(self):
        decision = self.request(model_adjudication=None)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "MODEL_ADJUDICATION_REQUIRED")

    def test_incomplete_htf_context_is_blocked_by_model_validator(self):
        record = confirmed_record(self.valid_time)
        record["htf_context"]["4H"]["reviewed"] = False
        decision = self.request(model_adjudication=record)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "MODEL_ADJUDICATION_INCOMPLETE")

    def test_unconfirmed_model_record_is_blocked(self):
        record = confirmed_record(self.valid_time)
        record["decision"] = "PENDING"
        decision = self.request(model_adjudication=record)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "MODEL_ADJUDICATION_INCOMPLETE")

    def test_historical_2025_record_is_blocked_from_2026_gate(self):
        record = confirmed_record(self.valid_time)
        record["strategy_version"] = "BOOTCAMP_2025"
        decision = self.request(model_adjudication=record)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "MODEL_ADJUDICATION_WRONG_STRATEGY_VERSION")

    def test_model_session_must_match_requested_session(self):
        record = confirmed_record(self.valid_time, session=Session.ASIA)
        decision = self.request(model_adjudication=record)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "MODEL_ADJUDICATION_CONTEXT_MISMATCH")

    def test_model_instrument_must_match_requested_instrument(self):
        record = confirmed_record(self.valid_time, instrument="NQ")
        decision = self.request(model_adjudication=record)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "MODEL_ADJUDICATION_CONTEXT_MISMATCH")

    def test_entry_timestamp_must_match_adjudication(self):
        decision = self.request(timestamp=self.valid_time + timedelta(seconds=1))
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "MODEL_ADJUDICATION_ENTRY_MISMATCH")

    def test_trade_during_preparation_is_blocked(self):
        prep_time = datetime(2026, 12, 6, 14, 20, tzinfo=UTC)
        decision = self.request(
            timestamp=prep_time,
            model_adjudication=confirmed_record(prep_time),
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "PREPARATION_ONLY")

    def test_trade_after_session_close_is_blocked(self):
        close_time = datetime(2026, 12, 6, 16, 0, tzinfo=UTC)
        decision = self.request(
            timestamp=close_time,
            model_adjudication=confirmed_record(close_time),
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "SESSION_WINDOW_CLOSED")

    def test_trade_outside_session_is_blocked(self):
        outside_time = datetime(2026, 12, 6, 17, 30, tzinfo=UTC)
        decision = self.request(
            timestamp=outside_time,
            model_adjudication=confirmed_record(outside_time),
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "SESSION_WINDOW_CLOSED")

    def test_bad_day_conditions_abstain(self):
        decision = self.request(day_conditions_good=False)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "ABSTAIN_BAD_DAY_CONDITIONS")

    def test_missing_clear_target_abstains(self):
        decision = self.request(clear_target=False)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "ABSTAIN_NO_CLEAR_TARGET")

    def test_risk_outside_source_range_is_blocked(self):
        decision = self.request(risk_fraction="0.008")
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "RISK_OUT_OF_SOURCE_RANGE")

    def test_second_trade_in_same_session_is_blocked(self):
        self.assertTrue(self.request().allowed)
        next_time = self.valid_time + timedelta(seconds=10)
        record = confirmed_record(next_time)
        decision = self.request(trade_id="trade-2", timestamp=next_time, model_adjudication=record)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "ONE_TRADE_PER_SESSION")

    def test_legacy_morning_asia_is_outside_source_window(self):
        asia_time = datetime(2026, 12, 6, 13, 15, tzinfo=UTC)
        asia_record = confirmed_record(asia_time, session=Session.ASIA)
        asia = self.request(
            session=Session.ASIA,
            timestamp=asia_time,
            model_adjudication=asia_record,
            trade_id="asia-1",
        )
        self.assertFalse(asia.allowed)
        self.assertEqual(asia.code, "OUTSIDE_SESSION_WINDOW")

        # The legacy Asia rejection must not change the separately confirmed
        # NY AM window from operating.
        ny = self.request(trade_id="ny-1")
        self.assertTrue(ny.allowed)

    def test_confirmed_evening_asia_still_integration_blocked(self):
        asia_time = datetime(2026, 12, 7, 1, 15, tzinfo=UTC)  # 20:15 ET on Dec 6
        asia_record = confirmed_record(asia_time, session=Session.ASIA)
        decision = self.request(
            session=Session.ASIA,
            timestamp=asia_time,
            model_adjudication=asia_record,
            trade_id="asia-evening-1",
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "ASIA_INTEGRATION_BLOCKED")

    def test_asia_integration_gate_precedes_model_adjudication(self):
        decision = self.request(
            session=Session.ASIA,
            timestamp=datetime(2026,12,7,1,15,tzinfo=UTC),
            model_adjudication=None,
            trade_id="asia-no-record",
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "ASIA_INTEGRATION_BLOCKED")

    def test_outcome_timestamp_cannot_precede_entry(self):
        self.assertTrue(self.request().allowed)
        result = self.guard.record_outcome(
            session=Session.NY_AM,
            timestamp=self.valid_time - timedelta(seconds=1),
            trade_id="trade-1",
            outcome=Outcome.TP,
        )
        self.assertFalse(result.allowed)
        self.assertEqual(result.code, "OUTCOME_PRECEDES_TRADE")

    def test_tp_closes_session(self):
        self.assertTrue(self.request().allowed)
        result = self.guard.record_outcome(
            session=Session.NY_AM, timestamp=self.valid_time, trade_id="trade-1", outcome=Outcome.TP
        )
        self.assertTrue(result.allowed)
        self.assertEqual(result.code, "SESSION_CLOSED_TP")

    def test_sl_closes_session(self):
        self.assertTrue(self.request().allowed)
        result = self.guard.record_outcome(
            session=Session.NY_AM, timestamp=self.valid_time, trade_id="trade-1", outcome=Outcome.SL
        )
        self.assertTrue(result.allowed)
        self.assertEqual(result.code, "SESSION_CLOSED_SL")

    def test_break_even_only_requests_manual_review(self):
        self.assertTrue(self.guard.requires_manual_break_even_review(
            reached_first_intermediate_swing=True, is_final_target=False
        ))
        self.assertFalse(self.guard.requires_manual_break_even_review(
            reached_first_intermediate_swing=True, is_final_target=True
        ))


class PersistentStrategyGuardTests(unittest.TestCase):
    def test_entry_timestamp_and_session_outcome_survive_restart(self):
        with TemporaryDirectory() as directory:
            database = Path(directory) / "strategy-ledger.sqlite3"
            entry_time = datetime(2026, 12, 6, 14, 45, tzinfo=UTC)
            first = Definitive2026StrategyGuard(ledger_path=database)
            request = first.request_trade(
                trade_id="trade-1",
                session=Session.NY_AM,
                timestamp=entry_time,
                instrument="MNQ",
                risk_fraction="0.005",
                model_adjudication=confirmed_record(entry_time),
                clear_target=True,
                day_conditions_good=True,
            )
            self.assertTrue(request.allowed)
            first.close()

            reopened = Definitive2026StrategyGuard(ledger_path=database)
            too_early = reopened.record_outcome(
                session=Session.NY_AM,
                timestamp=entry_time - timedelta(seconds=1),
                trade_id="trade-1",
                outcome=Outcome.TP,
            )
            self.assertFalse(too_early.allowed)
            self.assertEqual(too_early.code, "OUTCOME_PRECEDES_TRADE")
            closed = reopened.record_outcome(
                session=Session.NY_AM,
                timestamp=entry_time,
                trade_id="trade-1",
                outcome=Outcome.TP,
            )
            self.assertTrue(closed.allowed)
            reopened.close()

            after_close = Definitive2026StrategyGuard(ledger_path=database)
            later_time = entry_time + timedelta(seconds=5)
            blocked = after_close.request_trade(
                trade_id="trade-2",
                session=Session.NY_AM,
                timestamp=later_time,
                instrument="MNQ",
                risk_fraction="0.005",
                model_adjudication=confirmed_record(later_time),
                clear_target=True,
                day_conditions_good=True,
            )
            self.assertFalse(blocked.allowed)
            self.assertEqual(blocked.code, "SESSION_CLOSED_AFTER_TP_SL")
            after_close.close()


if __name__ == "__main__":
    unittest.main()
