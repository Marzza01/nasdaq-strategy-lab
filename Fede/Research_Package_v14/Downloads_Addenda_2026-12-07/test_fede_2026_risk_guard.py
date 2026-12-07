import unittest
from datetime import date
from decimal import Decimal

from fede_2026_risk_guard import (
    Outcome,
    Session,
    SessionKey,
    SessionRiskGuard,
    requires_manual_break_even_review,
    validate_risk_fraction,
)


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


if __name__ == "__main__":
    unittest.main(verbosity=2)
