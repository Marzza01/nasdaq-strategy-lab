import unittest
from fede_context_rules import can_descend_for_execution, cisd_confirmation, continuation_smt, liquidity_objective_touched


class FedeContextRuleTests(unittest.TestCase):
    def test_cisd_bullish_requires_prior_key_liquidity_sweep(self):
        self.assertEqual(cisd_confirmation(1, 101.0, 100.0, False), 0)

    def test_cisd_bullish_body_close_above_anchor_confirms(self):
        self.assertEqual(cisd_confirmation(1, 100.01, 100.0, True), 1)

    def test_cisd_bullish_close_exactly_at_anchor_does_not_confirm(self):
        self.assertEqual(cisd_confirmation(1, 100.0, 100.0, True), 0)

    def test_cisd_bullish_wick_only_sweep_does_not_confirm(self):
        # High may have crossed the anchor, but the candle close remains below it.
        self.assertEqual(cisd_confirmation(1, 99.5, 100.0, True), 0)

    def test_cisd_bearish_body_close_below_anchor_confirms(self):
        self.assertEqual(cisd_confirmation(-1, 99.99, 100.0, True), -1)

    def test_cisd_bearish_close_exactly_at_anchor_does_not_confirm(self):
        self.assertEqual(cisd_confirmation(-1, 100.0, 100.0, True), 0)

    def test_cisd_rejects_invalid_direction(self):
        with self.assertRaises(ValueError):
            cisd_confirmation(0, 100.0, 99.0, True)

    def test_smt_aligned_with_htf_continuation_is_kept(self):
        self.assertEqual(continuation_smt(-1, -1), -1)

    def test_countertrend_smt_is_not_kept(self):
        self.assertEqual(continuation_smt(1, -1), 0)

    def test_long_liquidity_objective_touch_uses_bar_high(self):
        self.assertTrue(liquidity_objective_touched(1, 105.0, 99.0, 104.0))
        self.assertFalse(liquidity_objective_touched(1, 103.0, 99.0, 104.0))

    def test_short_liquidity_objective_touch_uses_bar_low(self):
        self.assertTrue(liquidity_objective_touched(-1, 101.0, 94.0, 95.0))
        self.assertFalse(liquidity_objective_touched(-1, 101.0, 96.0, 95.0))

    def test_objective_touch_expires_already_normalized_smt(self):
        touched = liquidity_objective_touched(1, 105.0, 99.0, 104.0)
        self.assertEqual(continuation_smt(1, 1, objective_reached=touched), 0)

    def test_objective_touch_rejects_invalid_direction_or_ohlc(self):
        with self.assertRaises(ValueError):
            liquidity_objective_touched(0, 105.0, 99.0, 104.0)
        with self.assertRaisesRegex(ValueError, "bar_low"):
            liquidity_objective_touched(1, 98.0, 99.0, 100.0)

    def test_smt_is_cleared_after_objective_is_reached(self):
        self.assertEqual(continuation_smt(-1, -1, objective_reached=True), 0)

    def test_smt_without_clear_htf_bias_is_not_kept(self):
        self.assertEqual(continuation_smt(1, 0), 0)

    def test_smt_rejects_invalid_direction(self):
        with self.assertRaises(ValueError):
            continuation_smt(2, 1)

    def test_cannot_descend_when_higher_timeframe_is_unclear(self):
        self.assertFalse(can_descend_for_execution(False, True))

    def test_cannot_descend_when_medium_timeframe_is_unclear(self):
        self.assertFalse(can_descend_for_execution(True, False))

    def test_can_descend_when_both_context_layers_are_clear(self):
        self.assertTrue(can_descend_for_execution(True, True))


if __name__ == '__main__':
    unittest.main()
