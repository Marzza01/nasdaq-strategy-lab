import unittest

from fede_2025_bootcamp_bias_guard import review_bias


class BootcampBiasGuardTests(unittest.TestCase):
    def evaluate(self, event, bias="bullish", clear=True):
        return review_bias(prior_bias=bias, event=event, clear_4h=clear,
                           clear_medium_context=True)

    def test_day22_sweep_preserves_existing_bullish_direction(self):
        result = self.evaluate("sweep_without_opposite_break")
        self.assertEqual(result["preserved_reviewed_bias"], "bullish")
        self.assertFalse(result["automated_bias_flip"])
        self.assertFalse(result["trade_signal"])

    def test_opposite_break_does_not_promote_reversal(self):
        result = self.evaluate("opposite_break")
        self.assertIsNone(result["preserved_reviewed_bias"])
        self.assertTrue(result["requires_new_bias_review"])

    def test_day37_unclear_4h_stops_descent(self):
        result = self.evaluate("unresolved", bias="unresolved", clear=False)
        self.assertIsNone(result["preserved_reviewed_bias"])
        self.assertFalse(result["lower_timeframe_review_allowed"])

    def test_unknown_bias_is_not_filled_in_from_sweep(self):
        result = self.evaluate("sweep_without_opposite_break", bias="unresolved")
        self.assertIsNone(result["preserved_reviewed_bias"])
