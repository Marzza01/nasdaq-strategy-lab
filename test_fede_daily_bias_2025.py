import unittest

from fede_daily_bias_2025 import classify_fede_2025_daily_bias


def classify(close, h4="unavailable"):
    return classify_fede_2025_daily_bias(
        current_daily_close=close,
        previous_day_high=100.0,
        previous_day_low=90.0,
        current_daily_complete=True,
        previous_day_complete=True,
        h4_context=h4,
    )


class Fede2025DailyBiasTests(unittest.TestCase):
    def test_close_above_previous_day_high_is_bullish(self):
        self.assertEqual(classify(100.25)["daily_bias"], "bullish")

    def test_close_below_previous_day_low_is_bearish(self):
        self.assertEqual(classify(89.75)["daily_bias"], "bearish")

    def test_close_inside_previous_day_range_is_neutral(self):
        self.assertEqual(classify(95.0)["daily_bias"], "neutral")

    def test_close_exactly_at_previous_day_high_is_not_bullish(self):
        self.assertEqual(classify(100.0)["daily_bias"], "neutral")

    def test_close_exactly_at_previous_day_low_is_not_bearish(self):
        self.assertEqual(classify(90.0)["daily_bias"], "neutral")

    def test_manual_h4_method_status_is_preserved_when_daily_data_is_unavailable(self):
        result = classify_fede_2025_daily_bias(
            current_daily_close=101.0,
            previous_day_high=100.0,
            previous_day_low=90.0,
            current_daily_complete=True,
            previous_day_complete=False,
            h4_context="bullish",
        )
        self.assertEqual(result["daily_bias"], "unavailable")
        self.assertTrue(result["daily_bias_methods_can_act_together"])
        self.assertEqual(result["h4_method_status"], "manual_context_only_not_calculated")
        self.assertEqual(result["h4_context_alignment"], "not_evaluated")

    def test_incomplete_previous_day_is_unavailable(self):
        result = classify_fede_2025_daily_bias(
            current_daily_close=101.0,
            previous_day_high=100.0,
            previous_day_low=90.0,
            current_daily_complete=True,
            previous_day_complete=False,
        )
        self.assertEqual(result["status"], "unavailable_previous_day_incomplete")
        self.assertEqual(result["daily_bias"], "unavailable")

    def test_incomplete_current_daily_candle_is_unavailable(self):
        result = classify_fede_2025_daily_bias(
            current_daily_close=101.0,
            previous_day_high=100.0,
            previous_day_low=90.0,
            current_daily_complete=False,
            previous_day_complete=True,
        )
        self.assertEqual(result["status"], "unavailable_current_daily_candle_incomplete")

    def test_four_hour_context_conflict_is_reported_not_overridden(self):
        result = classify(101.0, h4="bearish")
        self.assertEqual(result["daily_bias"], "bullish")
        self.assertEqual(result["h4_context_alignment"], "conflicts")
        self.assertFalse(result["h4_context_overrides_daily_bias"])
        self.assertEqual(result["h4_context_override_policy"],
                         "no_automatic_override_source_precedence_unresolved")
        self.assertEqual(result["h4_method_status"], "manual_context_only_not_calculated")

    def test_four_hour_context_can_act_in_conjunction_but_is_manual_only(self):
        result = classify(101.0, h4="bullish")
        self.assertEqual(result["h4_context_alignment"], "agrees")
        self.assertEqual(result["daily_bias"], "bullish")
        self.assertTrue(result["daily_bias_methods_can_act_together"])
        self.assertEqual(result["h4_method_status"], "manual_context_only_not_calculated")
        self.assertEqual(result["h4_context_override_policy"],
                         "no_automatic_override_source_precedence_unresolved")

    def test_historical_formula_is_not_authorized_for_definitive_2026(self):
        result = classify(101.0)
        self.assertFalse(result["applicable_to_definitive_2026_model"])
        self.assertFalse(result["trade_signal"])
        self.assertEqual(result["model_version"], "Fede_2025_four_step_checklist")
        self.assertEqual(result["pdcc_component_bias"], "bullish")
        self.assertFalse(result["daily_bias_complete"])
        self.assertEqual(result["classification_scope"],
                         "pdcc_component_only_not_full_daily_bias")

    def test_invalid_previous_day_range_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "below previous_day_high"):
            classify_fede_2025_daily_bias(
                current_daily_close=95.0,
                previous_day_high=90.0,
                previous_day_low=90.0,
                current_daily_complete=True,
                previous_day_complete=True,
            )

    def test_completeness_flags_must_be_booleans(self):
        with self.assertRaises(TypeError):
            classify_fede_2025_daily_bias(
                current_daily_close=95.0,
                previous_day_high=100.0,
                previous_day_low=90.0,
                current_daily_complete=1,
                previous_day_complete=True,
            )

    def test_invalid_h4_context_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "h4_context"):
            classify(95.0, h4="up")


if __name__ == "__main__":
    unittest.main()
