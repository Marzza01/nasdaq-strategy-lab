import unittest
import pandas as pd
from fabio_orderflow_features import build_orderflow_candles, effort_result, signed_delta, validate_ticks, value_area


class FabioOrderflowFeatureTests(unittest.TestCase):
    def tick_frame(self):
        return pd.DataFrame([
            {'ts': '2026-11-09T14:30:01Z', 'price': 100.00, 'volume': 5, 'bid_sz': 2, 'ask_sz': 3, 'trade_count': 1, 'symbol': 'NQZ6'},
            {'ts': '2026-11-09T14:31:01Z', 'price': 100.25, 'volume': 7, 'bid_sz': 1, 'ask_sz': 6, 'trade_count': 1, 'symbol': 'NQZ6'},
            {'ts': '2026-11-09T14:32:01Z', 'price': 100.25, 'volume': 4, 'bid_sz': 4, 'ask_sz': 0, 'trade_count': 1, 'symbol': 'NQZ6'},
            {'ts': '2026-11-09T14:33:01Z', 'price': 100.50, 'volume': 8, 'bid_sz': 2, 'ask_sz': 6, 'trade_count': 1, 'symbol': 'NQZ6'},
            {'ts': '2026-11-09T14:34:01Z', 'price': 100.50, 'volume': 6, 'bid_sz': 3, 'ask_sz': 3, 'trade_count': 1, 'symbol': 'NQZ6'},
            {'ts': '2026-11-09T14:35:01Z', 'price': 100.75, 'volume': 5, 'bid_sz': 1, 'ask_sz': 4, 'trade_count': 1, 'symbol': 'NQZ6'},
        ])

    def test_signed_delta_preserves_negative_net_flow(self):
        self.assertEqual(signed_delta(263825, 262523), -1302)
        self.assertEqual(signed_delta(10, 15), 5)

    def test_effort_result_distinguishes_progress_rejection_and_no_progress(self):
        aligned = effort_result(100, 4)
        self.assertEqual(aligned['aggression_progress_alignment'], 1)
        self.assertFalse(aligned['aggression_without_progress'])
        rejected = effort_result(100, -2)
        self.assertEqual(rejected['aggression_progress_alignment'], -1)
        self.assertTrue(rejected['aggression_rejected'])
        flat = effort_result(-50, 0)
        self.assertEqual(flat['aggression_progress_alignment'], 0)
        self.assertTrue(flat['aggression_without_progress'])
        self.assertIsNone(flat['delta_per_abs_price_tick'])

    def test_bid_ask_volume_must_reconcile(self):
        frame = self.tick_frame()
        self.assertEqual(validate_ticks(frame)['unclassified_volume'], 0)
        frame.loc[0, 'ask_sz'] = 2
        with self.assertRaisesRegex(ValueError, 'does not reconcile'):
            validate_ticks(frame)

    def test_off_tick_price_is_rejected(self):
        frame = self.tick_frame()
        frame.loc[0, 'price'] = 100.1
        with self.assertRaisesRegex(ValueError, 'off-tick'):
            validate_ticks(frame)

    def test_value_area_contains_poc_and_reaches_requested_volume(self):
        hist = {100.00: 10, 100.25: 30, 100.50: 20, 100.75: 10}
        poc, val, vah = value_area(hist, 0.68)
        self.assertEqual(poc, 100.25)
        self.assertLessEqual(val, poc)
        self.assertGreaterEqual(vah, poc)
        included = sum(v for p, v in hist.items() if val <= p <= vah)
        self.assertGreaterEqual(included, sum(hist.values()) * 0.68)

    def test_three_minute_candle_conserves_volume_delta_and_ohlc(self):
        frame = self.tick_frame()
        out = build_orderflow_candles(frame, 3)
        self.assertEqual(len(out), 2)
        first = out.iloc[0]
        self.assertEqual(first['volume'], 16)
        self.assertEqual(first['bid_executed_volume'], 7)
        self.assertEqual(first['ask_executed_volume'], 9)
        self.assertEqual(first['delta'], 2)
        self.assertEqual(first['open'], 100.00)
        self.assertEqual(first['close'], 100.25)
        self.assertEqual(first['high'], 100.25)
        self.assertEqual(first['low'], 100.00)
        self.assertTrue(first['complete_minute_coverage'])

    def test_five_minute_partial_candle_is_flagged_incomplete(self):
        out = build_orderflow_candles(self.tick_frame(), 5)
        self.assertEqual(len(out), 2)
        self.assertTrue(bool(out.iloc[0]['complete_minute_coverage']))
        self.assertFalse(bool(out.iloc[1]['complete_minute_coverage']))

    def test_value_area_migration_is_only_relative_to_previous_bar(self):
        out = build_orderflow_candles(self.tick_frame(), 3)
        self.assertEqual(out.iloc[0]['value_area_shift_consensus'], 0)
        self.assertIn(int(out.iloc[1]['value_area_shift_consensus']), (-1, 0, 1))

    def test_outside_rth_is_excluded(self):
        frame = self.tick_frame()
        frame.loc[0, 'ts'] = '2026-11-09T13:00:00Z'
        out = build_orderflow_candles(frame, 3)
        self.assertEqual(int(out['volume'].sum()), 30)
        self.assertNotIn(5, out['volume'].tolist())


if __name__ == '__main__':
    unittest.main()
