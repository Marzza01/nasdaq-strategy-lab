import unittest

from fede_2026_scenario_precedence import evaluate_2026_scenario_precedence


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


if __name__ == "__main__":
    unittest.main()

