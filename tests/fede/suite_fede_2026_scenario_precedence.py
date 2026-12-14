import unittest

from fede_2026_scenario_precedence import (
    evaluate_2026_scenario_precedence,
    review_2026_session_opportunities,
)


class Fede2026ScenarioPrecedenceTests(unittest.TestCase):
    def test_m1_has_first_priority_when_it_produces_valid_entry(self):
        result = evaluate_2026_scenario_precedence(True, True, True)
        self.assertEqual(result["selected_scenario_for_manual_review"], "M1")
        self.assertEqual(result["status"], "m1_first_opportunity_manual_case_review")
        self.assertFalse(result["m3_fallback_condition_satisfied"])

    def test_m2_is_considered_only_after_m1_no_entry(self):
        result = evaluate_2026_scenario_precedence(False, True, True)
        self.assertEqual(result["selected_scenario_for_manual_review"], "M2")
        self.assertEqual(result["status"], "m2_after_m1_no_entry_manual_case_review")
        self.assertFalse(result["m3_fallback_condition_satisfied"])

    def test_m3_is_fallback_only_after_m1_and_m2_no_entry(self):
        result = evaluate_2026_scenario_precedence(False, False, True)
        self.assertEqual(result["selected_scenario_for_manual_review"], "M3")
        self.assertEqual(result["status"], "m3_fallback_candidate_manual_case_review")
        self.assertTrue(result["m3_fallback_condition_satisfied"])

    def test_no_scenario_is_selected_when_all_three_are_absent(self):
        result = evaluate_2026_scenario_precedence(False, False, False)
        self.assertIsNone(result["selected_scenario_for_manual_review"])
        self.assertEqual(result["status"], "no_valid_scenario_candidate")
        self.assertFalse(result["m3_fallback_condition_satisfied"])

    def test_unknown_m1_blocks_later_scenario_priority(self):
        result = evaluate_2026_scenario_precedence(None, True, True)
        self.assertIsNone(result["selected_scenario_for_manual_review"])
        self.assertIn("M1 status unresolved", result["reason"])

    def test_unknown_m2_blocks_m3_fallback(self):
        result = evaluate_2026_scenario_precedence(False, None, True)
        self.assertIsNone(result["selected_scenario_for_manual_review"])
        self.assertIn("M2 status is unresolved", result["reason"])

    def test_unknown_m3_candidate_stays_manual(self):
        result = evaluate_2026_scenario_precedence(False, False, None)
        self.assertIsNone(result["selected_scenario_for_manual_review"])
        self.assertIn("M3 candidate status is unresolved", result["reason"])

    def test_no_branch_authorizes_execution_or_trading(self):
        for inputs in ((True, False, False), (False, True, False), (False, False, True), (False, False, False)):
            result = evaluate_2026_scenario_precedence(*inputs)
            self.assertFalse(result["execution_authorized"])
            self.assertFalse(result["trade_signal"])
            self.assertFalse(result["backtest_trade"])
            self.assertFalse(result["live_order"])

    def test_non_boolean_manual_annotations_are_rejected(self):
        with self.assertRaisesRegex(TypeError, "booleans or None"):
            evaluate_2026_scenario_precedence("yes", False, False)


class Fede2026SessionOpportunityPrecedenceTests(unittest.TestCase):
    def review(self,m1,m2,m3,trade=False,good=True):
        return review_2026_session_opportunities(
            m1=m1,m2=m2,m3=m3,
            trade_already_taken=trade,
            day_conditions_good=good,
        )

    def test_cooccurring_available_models_keep_m1_first(self):
        r=self.review("available","available","available")
        self.assertEqual(r["selected_scenario_for_manual_review"],"M1")
        self.assertEqual(r["status"],"manual_review_in_source_order")
        self.assertFalse(r["execution_authorized"])

    def test_m2_follows_a_missed_m1_opportunity(self):
        r=self.review("missed","available","available")
        self.assertEqual(r["selected_scenario_for_manual_review"],"M2")
        self.assertEqual(r["missed_earlier_opportunities"],["M1"])
        self.assertEqual(r["status"],"manual_review_after_missed_opportunity")

    def test_m3_no_entry_fallback_requires_both_earlier_no_entry_states(self):
        r=self.review("no_entry","no_entry","available")
        self.assertEqual(r["selected_scenario_for_manual_review"],"M3")
        self.assertTrue(r["m3_no_entry_fallback_satisfied"])
        self.assertFalse(r["m3_after_missed_requires_adjudication"])

    def test_m3_after_missed_opportunity_remains_manual_adjudication(self):
        r=self.review("missed","no_entry","available")
        self.assertEqual(r["selected_scenario_for_manual_review"],"M3")
        self.assertFalse(r["m3_no_entry_fallback_satisfied"])
        self.assertTrue(r["m3_after_missed_requires_adjudication"])

    def test_taken_trade_suppresses_later_scenario_selection(self):
        r=self.review("available","available","available",trade=True)
        self.assertEqual(r["status"],"session_trade_budget_consumed")
        self.assertIsNone(r["selected_scenario_for_manual_review"])

    def test_bad_day_conditions_suppress_scenario_selection(self):
        r=self.review("available","available","available",good=False)
        self.assertEqual(r["status"],"day_conditions_not_suitable")
        self.assertIsNone(r["selected_scenario_for_manual_review"])

    def test_unresolved_earlier_scenario_blocks_later_priority(self):
        r=self.review("unresolved","available","available")
        self.assertEqual(r["status"],"earlier_opportunity_unresolved")
        self.assertIsNone(r["selected_scenario_for_manual_review"])

    def test_invalid_manual_states_are_rejected(self):
        with self.assertRaisesRegex(ValueError,"unresolved, no_entry, missed or available"):
            self.review("valid","available","available")

if __name__ == "__main__":
    unittest.main()

