import unittest

from fabio_deep_effort_vsa import classify_effort_result, evaluate_context_gate


class FabioDeepEffortVSATests(unittest.TestCase):
    def classify(self, volume, baseline, progress):
        return classify_effort_result(
            volume, baseline, progress,
            high_effort_ratio=1.5,
            low_effort_ratio=0.65,
            weak_result_ticks=2,
            strong_result_ticks=5,
        )

    def test_heavy_effort_with_weak_result_is_only_a_potential_absorption_area(self):
        result = self.classify(180, 100, 1)
        self.assertEqual(result["observation"], "high_effort_weak_result")
        self.assertEqual(result["interpretation"], "potential_absorption_or_decision_area")
        self.assertFalse(result["passive_absorption_proven"])
        self.assertFalse(result["trade_signal"])

    def test_low_effort_with_strong_result_marks_path_candidate(self):
        result = self.classify(50, 100, -7)
        self.assertEqual(result["observation"], "low_effort_strong_result")
        self.assertEqual(result["price_result_direction"], -1)
        self.assertEqual(result["interpretation"], "path_of_least_resistance_candidate")

    def test_unclassified_case_does_not_force_a_conclusion(self):
        result = self.classify(100, 100, 3)
        self.assertEqual(result["observation"], "unclassified_effort_result")
        self.assertEqual(result["interpretation"], "no_source_defined_conclusion")

    def test_thresholds_are_mandatory_and_not_hidden_defaults(self):
        with self.assertRaises(TypeError):
            classify_effort_result(100, 100, 1)

    def test_invalid_reference_volume_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "reference_volume"):
            self.classify(100, 0, 1)

    def test_invalid_threshold_order_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "strong_result_ticks"):
            classify_effort_result(
                100, 100, 1,
                high_effort_ratio=1.5,
                low_effort_ratio=0.65,
                weak_result_ticks=5,
                strong_result_ticks=4,
            )

    def test_context_gate_requires_all_four_source_conditions(self):
        result = evaluate_context_gate(
            poi_preframed=True,
            bias_aligned=True,
            retest_confirmed=True,
            within_timing_window=True,
        )
        self.assertTrue(result["manual_review_eligible"])
        self.assertFalse(result["execution_authorized"])
        self.assertFalse(result["trade_signal"])

    def test_counter_bias_or_unfilled_area_is_blocked(self):
        result = evaluate_context_gate(
            poi_preframed=True,
            bias_aligned=False,
            retest_confirmed=False,
            within_timing_window=True,
        )
        self.assertFalse(result["manual_review_eligible"])
        self.assertEqual(result["blocked_reasons"], ["bias_aligned", "retest_confirmed"])

    def test_context_gate_rejects_non_boolean_inputs(self):
        with self.assertRaises(TypeError):
            evaluate_context_gate(
                poi_preframed=1,
                bias_aligned=True,
                retest_confirmed=True,
                within_timing_window=True,
            )


if __name__ == "__main__":
    unittest.main()
