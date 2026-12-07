import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from threading import Barrier
from pathlib import Path
from tempfile import TemporaryDirectory
from decimal import Decimal

from fede_2026_risk_guard import (
    Outcome,
    Session,
    SessionKey,
    SessionRiskGuard,
    requires_manual_break_even_review,
    validate_risk_fraction,
)




class SessionKeyValidationTests(unittest.TestCase):
    def test_datetime_is_rejected_as_trading_date(self):
        with self.assertRaisesRegex(TypeError, "datetime.date, not datetime"):
            SessionKey(datetime(2026, 12, 6, 9, 30), Session.ASIA)

    def test_string_is_rejected_as_trading_date(self):
        with self.assertRaises(TypeError):
            SessionKey("2026-12-06", Session.ASIA)


class RiskFractionTests(unittest.TestCase):
    def test_lower_bound_05_percent_is_accepted(self):
        self.assertEqual(validate_risk_fraction("0.005"), Decimal("0.005"))

    def test_upper_bound_07_percent_is_accepted(self):
        self.assertEqual(validate_risk_fraction("0.007"), Decimal("0.007"))

    def test_midpoint_is_accepted_without_selecting_it_as_default(self):
        self.assertEqual(validate_risk_fraction("0.006"), Decimal("0.006"))

    def test_below_source_range_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_risk_fraction("0.0049")

    def test_above_source_range_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_risk_fraction("0.0071")

    def test_nan_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_risk_fraction("NaN")

    def test_infinity_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_risk_fraction("Infinity")


class SessionGuardTests(unittest.TestCase):
    def setUp(self):
        self.guard = SessionRiskGuard()
        self.asia = SessionKey(date(2026, 12, 6), Session.ASIA)
        self.ny = SessionKey(date(2026, 12, 6), Session.NY_AM)

    def permit(self, key=None, trade_id="trade-1", risk="0.005", target=True, day_good=True):
        return self.guard.request_trade(
            key or self.asia,
            trade_id,
            risk,
            clear_target=target,
            day_conditions_good=day_good,
        )

    def test_first_trade_within_source_risk_range_is_permitted(self):
        decision = self.permit()
        self.assertTrue(decision.allowed)
        self.assertEqual(self.guard.snapshot(self.asia).state, "TRADE_TAKEN")

    def test_second_trade_in_same_session_is_blocked(self):
        self.assertTrue(self.permit().allowed)
        second = self.permit(trade_id="trade-2")
        self.assertFalse(second.allowed)
        self.assertEqual(second.code, "ONE_TRADE_PER_SESSION")

    def test_tp_closes_session_and_blocks_another_trade(self):
        self.assertTrue(self.permit().allowed)
        closed = self.guard.record_outcome(self.asia, "trade-1", Outcome.TP)
        self.assertTrue(closed.allowed)
        self.assertEqual(self.guard.snapshot(self.asia).state, "CLOSED_TP")
        blocked = self.permit(trade_id="trade-2")
        self.assertFalse(blocked.allowed)
        self.assertEqual(blocked.code, "SESSION_CLOSED_AFTER_TP_SL")

    def test_sl_closes_session_and_blocks_another_trade(self):
        self.assertTrue(self.permit().allowed)
        closed = self.guard.record_outcome(self.asia, "trade-1", Outcome.SL)
        self.assertTrue(closed.allowed)
        self.assertEqual(self.guard.snapshot(self.asia).state, "CLOSED_SL")
        blocked = self.permit(trade_id="trade-2")
        self.assertFalse(blocked.allowed)
        self.assertEqual(blocked.code, "SESSION_CLOSED_AFTER_TP_SL")

    def test_asia_and_ny_am_have_independent_session_budgets(self):
        self.assertTrue(self.permit(self.asia, "asia-1").allowed)
        self.assertTrue(self.permit(self.ny, "ny-1").allowed)

    def test_same_session_on_next_date_is_independent(self):
        next_day = SessionKey(date(2026, 12, 7), Session.ASIA)
        self.assertTrue(self.permit(self.asia, "asia-day-1").allowed)
        self.assertTrue(self.permit(next_day, "asia-day-2").allowed)

    def test_bad_day_conditions_abstain(self):
        decision = self.permit(day_good=False)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "ABSTAIN_BAD_DAY_CONDITIONS")
        self.assertEqual(self.guard.snapshot(self.asia).state, "AVAILABLE")

    def test_missing_clear_target_abstains(self):
        decision = self.permit(target=False)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "ABSTAIN_NO_CLEAR_TARGET")
        self.assertEqual(self.guard.snapshot(self.asia).state, "AVAILABLE")

    def test_invalid_risk_does_not_consume_session(self):
        bad = self.permit(risk="0.01")
        self.assertFalse(bad.allowed)
        self.assertEqual(bad.code, "RISK_OUT_OF_SOURCE_RANGE")
        self.assertTrue(self.permit(risk="0.005").allowed)

    def test_missing_trade_id_is_rejected(self):
        decision = self.permit(trade_id="  ")
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "INVALID_TRADE_ID")

    def test_non_boolean_gate_inputs_are_rejected(self):
        decision = self.guard.request_trade(
            self.asia, "trade-1", "0.005", clear_target=1, day_conditions_good=True
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "INVALID_GATE_INPUT")

    def test_cannot_record_outcome_without_registered_trade(self):
        decision = self.guard.record_outcome(self.asia, "trade-1", Outcome.TP)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "NO_REGISTERED_TRADE")

    def test_wrong_trade_id_cannot_close_session(self):
        self.assertTrue(self.permit().allowed)
        decision = self.guard.record_outcome(self.asia, "other-trade", Outcome.TP)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "TRADE_ID_MISMATCH")
        self.assertEqual(self.guard.snapshot(self.asia).state, "TRADE_TAKEN")

    def test_non_tp_sl_outcome_is_not_accepted(self):
        self.assertTrue(self.permit().allowed)
        decision = self.guard.record_outcome(self.asia, "trade-1", "MANUAL")
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "UNSUPPORTED_OUTCOME")

    def test_duplicate_outcome_is_rejected(self):
        self.assertTrue(self.permit().allowed)
        self.assertTrue(self.guard.record_outcome(self.asia, "trade-1", Outcome.TP).allowed)
        decision = self.guard.record_outcome(self.asia, "trade-1", Outcome.SL)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "SESSION_ALREADY_CLOSED")

    def test_snapshot_keeps_selected_risk_fraction(self):
        self.assertTrue(self.permit(risk="0.006").allowed)
        self.assertEqual(self.guard.snapshot(self.asia).risk_fraction, Decimal("0.006"))


class PersistentSessionGuardTests(unittest.TestCase):
    def test_trade_budget_survives_process_restart(self):
        with TemporaryDirectory() as directory:
            database = Path(directory) / "session-ledger.sqlite3"
            key = SessionKey(date(2026, 12, 6), Session.NY_AM)
            first = SessionRiskGuard(database_path=database)
            permitted = first.request_trade(
                key, "trade-1", "0.005", clear_target=True, day_conditions_good=True
            )
            self.assertTrue(permitted.allowed)
            first.close()

            reopened = SessionRiskGuard(database_path=database)
            blocked = reopened.request_trade(
                key, "trade-2", "0.005", clear_target=True, day_conditions_good=True
            )
            self.assertFalse(blocked.allowed)
            self.assertEqual(blocked.code, "ONE_TRADE_PER_SESSION")
            self.assertEqual(reopened.snapshot(key).state, "TRADE_TAKEN")
            reopened.close()

    def test_two_instances_share_one_session_budget(self):
        with TemporaryDirectory() as directory:
            database = Path(directory) / "session-ledger.sqlite3"
            key = SessionKey(date(2026, 12, 6), Session.ASIA)
            first = SessionRiskGuard(database_path=database)
            second = SessionRiskGuard(database_path=database)
            permitted = first.request_trade(
                key, "trade-1", "0.005", clear_target=True, day_conditions_good=True
            )
            blocked = second.request_trade(
                key, "trade-2", "0.005", clear_target=True, day_conditions_good=True
            )
            self.assertTrue(permitted.allowed)
            self.assertFalse(blocked.allowed)
            self.assertEqual(blocked.code, "ONE_TRADE_PER_SESSION")
            first.close()
            second.close()


    def test_concurrent_requests_only_allow_one_trade(self):
        with TemporaryDirectory() as directory:
            database = Path(directory) / "session-ledger.sqlite3"
            key = SessionKey(date(2026, 12, 6), Session.NY_AM)
            barrier = Barrier(2)

            def attempt(trade_id):
                # Synchronize before connection creation to exercise simultaneous
                # first-time WAL/database initialization as well as the write race.
                barrier.wait(timeout=10)
                with SessionRiskGuard(database_path=database) as guard:
                    return guard.request_trade(
                        key, trade_id, "0.005",
                        clear_target=True, day_conditions_good=True,
                    )

            with ThreadPoolExecutor(max_workers=2) as pool:
                decisions = list(pool.map(attempt, ("trade-a", "trade-b")))

            self.assertEqual(sum(decision.allowed for decision in decisions), 1)
            with SessionRiskGuard(database_path=database) as reopened:
                self.assertEqual(reopened.snapshot(key).state, "TRADE_TAKEN")

    def test_concurrent_tp_sl_outcomes_only_close_session_once(self):
        with TemporaryDirectory() as directory:
            database = Path(directory) / "session-ledger.sqlite3"
            key = SessionKey(date(2026, 12, 6), Session.NY_AM)
            with SessionRiskGuard(database_path=database) as initial:
                self.assertTrue(initial.request_trade(
                    key, "trade-1", "0.005",
                    clear_target=True, day_conditions_good=True,
                ).allowed)

            barrier = Barrier(2)

            def close_with(outcome):
                barrier.wait(timeout=10)
                with SessionRiskGuard(database_path=database) as guard:
                    return guard.record_outcome(key, "trade-1", outcome)

            with ThreadPoolExecutor(max_workers=2) as pool:
                decisions = list(pool.map(close_with, (Outcome.TP, Outcome.SL)))

            self.assertEqual(sum(decision.allowed for decision in decisions), 1)
            self.assertEqual(
                sum(decision.code == "SESSION_ALREADY_CLOSED" for decision in decisions), 1
            )
            with SessionRiskGuard(database_path=database) as reopened:
                self.assertIn(reopened.snapshot(key).state, ("CLOSED_TP", "CLOSED_SL"))

    def test_tp_outcome_survives_process_restart(self):
        with TemporaryDirectory() as directory:
            database = Path(directory) / "session-ledger.sqlite3"
            key = SessionKey(date(2026, 12, 6), Session.NY_AM)
            first = SessionRiskGuard(database_path=database)
            self.assertTrue(first.request_trade(
                key, "trade-1", "0.005", clear_target=True, day_conditions_good=True
            ).allowed)
            self.assertTrue(first.record_outcome(key, "trade-1", Outcome.TP).allowed)
            first.close()

            reopened = SessionRiskGuard(database_path=database)
            self.assertEqual(reopened.snapshot(key).state, "CLOSED_TP")
            blocked = reopened.request_trade(
                key, "trade-2", "0.005", clear_target=True, day_conditions_good=True
            )
            self.assertFalse(blocked.allowed)
            self.assertEqual(blocked.code, "SESSION_CLOSED_AFTER_TP_SL")
            reopened.close()


class BreakEvenReviewTests(unittest.TestCase):
    def test_first_intermediate_swing_triggers_manual_review(self):
        self.assertTrue(requires_manual_break_even_review(
            reached_first_intermediate_swing=True, is_final_target=False
        ))

    def test_later_swing_does_not_trigger_first_swing_review(self):
        self.assertFalse(requires_manual_break_even_review(
            reached_first_intermediate_swing=False, is_final_target=False
        ))

    def test_final_target_does_not_trigger_break_even_review(self):
        self.assertFalse(requires_manual_break_even_review(
            reached_first_intermediate_swing=True, is_final_target=True
        ))

    def test_non_boolean_first_swing_input_is_rejected(self):
        with self.assertRaisesRegex(TypeError, "reached_first_intermediate_swing must be an explicit boolean"):
            requires_manual_break_even_review(
                reached_first_intermediate_swing="false", is_final_target=False
            )

    def test_non_boolean_final_target_input_is_rejected(self):
        with self.assertRaisesRegex(TypeError, "is_final_target must be an explicit boolean"):
            requires_manual_break_even_review(
                reached_first_intermediate_swing=True, is_final_target=0
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
