import unittest

from fede_2026_htf_alignment import evaluate_2026_htf_trend_alignment


class Fede2026HtfAlignmentTests(unittest.TestCase):
    def test_m1_bullish_when_all_three_reviewed_timeframes_align(self):
        result = evaluate_2026_htf_trend_alignment("M1", "bullish", "bullish", "bullish")
        self.assertEqual(result["htf_alignment"], "aligned")
        self.assertEqual(result["candidate_direction_for_m1_m2_context_only"], "bullish")
        self.assertTrue(result["manual_review_required"])
        self.assertFalse(result["trade_signal"])

    def test_m2_bearish_when_all_three_reviewed_timeframes_align(self):
        result = evaluate_2026_htf_trend_alignment("M2", "bearish", "bearish", "bearish")
        self.assertEqual(result["htf_consensus_direction"], "bearish")
        self.assertEqual(result["candidate_direction_for_m1_m2_context_only"], "bearish")

    def test_mixed_timeframes_do_not_force_a_direction(self):
        result = evaluate_2026_htf_trend_alignment("M1", "bullish", "bearish", "bullish")
        self.assertEqual(result["htf_alignment"], "mixed")
        self.assertIsNone(result["candidate_direction_for_m1_m2_context_only"])

    def test_unclear_or_neutral_timeframe_requires_manual_review(self):
        result = evaluate_2026_htf_trend_alignment("M2", "bullish", "neutral", "bullish")
        self.assertEqual(result["htf_alignment"], "insufficient_or_non_directional")
        self.assertIsNone(result["htf_consensus_direction"])

    def test_m3_direction_remains_manual_and_is_not_generalized_from_one_example(self):
        result = evaluate_2026_htf_trend_alignment("M3", "bearish", "bearish", "bearish")
        self.assertEqual(result["status"], "manual_review_required")
        self.assertIsNone(result["candidate_direction_for_m1_m2_context_only"])
        self.assertEqual(
            result["scenario_rule"],
            "retracement_direction_not_generalized_from_single_example",
        )

    def test_2026_gate_does_not_import_historical_pdh_pdl_formula(self):
        result = evaluate_2026_htf_trend_alignment("M1", "bullish", "bullish", "bullish")
        self.assertFalse(result["daily_bias_pdh_pdl_formula_applied"])

    def test_invalid_scenario_and_direction_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "scenario"):
            evaluate_2026_htf_trend_alignment("M4", "bullish", "bullish", "bullish")
        with self.assertRaisesRegex(ValueError, "4H direction"):
            evaluate_2026_htf_trend_alignment("M1", "bullish", "up", "bullish")


if __name__ == "__main__":
    unittest.main()
