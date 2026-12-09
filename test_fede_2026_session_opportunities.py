import itertools
import unittest

from fede_2026_scenario_precedence import (
    OPPORTUNITY_STATES,
    review_2026_session_opportunities,
)


class FedeSessionOpportunityTests(unittest.TestCase):
    def review(self, m1, m2, m3, taken=False, good=True):
        return review_2026_session_opportunities(
            m1=m1, m2=m2, m3=m3,
            trade_already_taken=taken, day_conditions_good=good,
        )

    def test_missed_m1_does_not_consume_budget(self):
        r = self.review("missed", "available", "available")
        self.assertEqual(r["selected_scenario_for_manual_review"], "M2")
        self.assertEqual(r["status"], "manual_review_after_missed_opportunity")
        self.assertEqual(r["missed_earlier_opportunities"], ["M1"])

    def test_taken_trade_blocks_all_other_opportunities(self):
        for states in itertools.product(OPPORTUNITY_STATES, repeat=3):
            r = self.review(*states, taken=True)
            self.assertEqual(r["status"], "session_trade_budget_consumed")
            self.assertIsNone(r["selected_scenario_for_manual_review"])

    def test_unknown_budget_and_bad_day_fail_closed(self):
        for taken, good in ((None, True), (False, None), (False, False)):
            r = self.review("available", "available", "available", taken, good)
            self.assertIsNone(r["selected_scenario_for_manual_review"])

    def test_unresolved_earlier_model_is_not_absence(self):
        self.assertIsNone(self.review("unresolved", "available", "available")["selected_scenario_for_manual_review"])
        self.assertIsNone(self.review("missed", "unresolved", "available")["selected_scenario_for_manual_review"])

    def test_m3_strict_fallback_and_missed_variant_separated(self):
        r = self.review("no_entry", "no_entry", "available")
        self.assertTrue(r["m3_no_entry_fallback_satisfied"])
        self.assertFalse(r["m3_after_missed_requires_adjudication"])
        for earlier in (("missed", "no_entry"), ("no_entry", "missed"), ("missed", "missed")):
            r = self.review(*earlier, "available")
            self.assertEqual(r["selected_scenario_for_manual_review"], "M3")
            self.assertFalse(r["m3_no_entry_fallback_satisfied"])
            self.assertTrue(r["m3_after_missed_requires_adjudication"])

    def test_all_576_combinations_never_authorize_execution(self):
        for states in itertools.product(OPPORTUNITY_STATES, repeat=3):
            for taken, good in itertools.product((False, True, None), repeat=2):
                r = self.review(*states, taken, good)
                self.assertFalse(r["chronology_verified_by_function"])
                for key in ("execution_authorized", "trade_signal", "backtest_trade", "live_order"):
                    self.assertFalse(r[key])
                selected = r["selected_scenario_for_manual_review"]
                if taken is not False or good is not True:
                    self.assertIsNone(selected)
                if selected is not None:
                    i = ("M1", "M2", "M3").index(selected)
                    self.assertEqual(states[i], "available")
                    self.assertTrue(all(x in ("no_entry", "missed") for x in states[:i]))

    def test_explicit_inputs_required(self):
        for value in (True, None, "loss", "TP", "SL", ""):
            with self.assertRaises(ValueError):
                self.review(value, "available", "available")
        with self.assertRaises(TypeError):
            self.review("available", "no_entry", "no_entry", taken=0)


if __name__ == "__main__":
    unittest.main()
