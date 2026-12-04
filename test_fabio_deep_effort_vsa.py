import unittest

from fabio_deep_effort_vsa import (
    classify_effort_result,
    classify_aggressor_reward,
    evaluate_context_gate,
)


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

    def side_result(self, bid, ask, progress, **overrides):
        params = {
            "balanced_effort_low": 0.8,
            "balanced_effort_high": 1.25,
            "dominant_effort_ratio": 1.5,
            "min_result_ticks": 4,
        }
        params.update(overrides)
        return classify_aggressor_reward(bid, ask, progress, **params)

    def test_balanced_effort_with_upward_result_marks_buyers_rewarded_candidate(self):
        result = self.side_result(100, 100, 8)
        self.assertEqual(result["effort_state"], "balanced")
        self.assertEqual(result["observation"], "balanced_effort_result_asymmetry")
        self.assertEqual(result["rewarded_side"], "buyers")
        self.assertEqual(result["unrewarded_side_candidate"], "sellers")
        self.assertFalse(result["passive_absorption_proven"])
        self.assertFalse(result["trade_signal"])

    def test_balanced_effort_with_downward_result_marks_sellers_rewarded_candidate(self):
        result = self.side_result(100, 100, -8)
        self.assertEqual(result["rewarded_side"], "sellers")
        self.assertEqual(result["unrewarded_side_candidate"], "buyers")
        self.assertEqual(result["interpretation"], "sellers_rewarded_buyers_not_rewarded_candidate")

    def test_dominant_buy_aggression_against_downward_result_is_not_rewarded(self):
        result = self.side_result(100, 200, -8)
        self.assertEqual(result["effort_state"], "buyers_dominant")
        self.assertEqual(result["observation"], "dominant_aggression_not_rewarded")
        self.assertEqual(result["unrewarded_side_candidate"], "buyers")
        self.assertFalse(result["passive_absorption_proven"])
        self.assertFalse(result["order_granularity_available"])

    def test_dominant_seller_aggression_with_downward_result_is_rewarded(self):
        result = self.side_result(200, 100, -8)
        self.assertEqual(result["effort_state"], "sellers_dominant")
        self.assertEqual(result["observation"], "dominant_aggression_rewarded")
        self.assertEqual(result["rewarded_side"], "sellers")

    def test_dominant_aggression_with_weak_result_is_only_a_candidate(self):
        result = self.side_result(100, 200, 1)
        self.assertEqual(result["observation"], "dominant_aggression_weak_result")
        self.assertEqual(result["interpretation"], "potential_absorption_or_decision_area_not_proven")

    def test_side_effort_thresholds_and_sizes_are_validated(self):
        with self.assertRaisesRegex(ValueError, "at least one executed side"):
            self.side_result(0, 0, 0)
        with self.assertRaisesRegex(ValueError, "integer quantities"):
            self.side_result(10.5, 10, 8)
        with self.assertRaisesRegex(ValueError, "balanced effort bounds"):
            self.side_result(100, 100, 8, balanced_effort_high=1.6)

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
