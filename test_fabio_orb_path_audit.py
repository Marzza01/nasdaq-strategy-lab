import json
import unittest
import pandas as pd
from fabio_orb_path_audit import OUT, audit_opening_path

DATE = "2025-09-29"


def synthetic_tape():
    start = pd.Timestamp(f"{DATE} 09:30", tz="America/New_York")
    prices = [
        100.00, 100.25, 100.50, 100.25, 101.00,
        101.25, 101.50, 101.75, 102.00, 101.50,
        101.00, 100.50, 100.00, 99.75, 100.00,
        100.50, 100.75, 102.25, 102.50, 101.75,
        101.50, 100.50, 100.25, 99.75, 99.50,
        99.25, 99.50, 100.00, 100.25, 100.50,
    ]
    ts = pd.date_range(start, periods=len(prices), freq="min").tz_convert("UTC")
    volume = [2] * len(prices)
    volume[2] = 12
    bid, ask = [1] * len(prices), [1] * len(prices)
    bid[2], ask[2] = 6, 6
    bid[19], ask[19] = 2, 0
    return pd.DataFrame({
        "ts": ts, "price": prices, "volume": volume,
        "bid_sz": bid, "ask_sz": ask, "trade_count": [1] * len(prices),
        "symbol": ["NQZ5"] * len(prices), "exchange": ["CME"] * len(prices),
    })


class FabioORBPathAuditTests(unittest.TestCase):
    def audit(self, raw=None, as_of=f"{DATE}T10:00:00-04:00"):
        return audit_opening_path(
            synthetic_tape() if raw is None else raw, DATE, 15, as_of
        )

    def test_bullish_breakout_and_range_retest_are_separate_events(self):
        result = self.audit()
        bullish = result["directional_path_observations"]["bullish"]
        self.assertEqual(bullish["first_breakout"]["price"], 102.25)
        self.assertEqual(bullish["first_range_edge_return"]["price"], 101.75)
        self.assertTrue(bullish["breakout_then_boundary_return_observed"])
        event = bullish["first_range_edge_return"]
        self.assertEqual(event["level_name"], "opening_range_edge")
        self.assertGreater(event["seconds_after_breakout"], 0)
        self.assertFalse(event["source_qualified_retest"])

    def test_model1_bullish_val_to_poc_region_and_val_close_are_separate_observations(self):
        result = self.audit()
        model = result["model_1_bullish_location_observations"]
        region = model["reload_region"]
        self.assertEqual(region["lower_val"], 99.75)
        self.assertEqual(region["upper_poc"], 100.5)
        self.assertFalse(region["exact_entry_tolerance_source_defined"])
        self.assertFalse(model["profile_fraction_source_confirmed"])
        self.assertFalse(model["short_side_symmetry_source_defined"])
        entry = model["first_post_breakout_tick_in_region"]
        self.assertIsNotNone(entry)
        self.assertEqual(entry["timestamp_et"], f"{DATE}T09:51:00-04:00")
        self.assertGreaterEqual(entry["price"], region["lower_val"])
        self.assertLessEqual(entry["price"], region["upper_poc"])
        invalidation_proxy = model["first_post_breakout_completed_1m_close_below_val"]
        self.assertIsNotNone(invalidation_proxy)
        self.assertEqual(invalidation_proxy["bar_available_et"], f"{DATE}T09:55:00-04:00")
        self.assertLess(invalidation_proxy["close"], region["lower_val"])
        self.assertFalse(invalidation_proxy["is_source_confirmed_candle_duration"])
        self.assertFalse(model["trade_signal"])

    def test_preclose_boundary_return_is_not_counted_as_post_acceptance_retest(self):
        raw = synthetic_tape()
        extras = pd.DataFrame({
            "ts": [
                pd.Timestamp(f"{DATE} 09:47:10", tz="America/New_York").tz_convert("UTC"),
                pd.Timestamp(f"{DATE} 09:47:50", tz="America/New_York").tz_convert("UTC"),
            ],
            "price": [101.75, 102.5], "volume": [3, 4],
            "bid_sz": [2, 2], "ask_sz": [1, 2], "trade_count": [1, 1],
            "symbol": ["NQZ5", "NQZ5"], "exchange": ["CME", "CME"],
        })
        raw = pd.concat([raw, extras], ignore_index=True).sort_values("ts").reset_index(drop=True)
        bullish = self.audit(raw)["directional_path_observations"]["bullish"]
        immediate = bullish["first_range_edge_return"]
        acceptance = bullish["first_completed_minute_close_beyond_range"]
        post_acceptance = bullish["first_post_acceptance_boundary_return"]
        self.assertEqual(immediate["timestamp_et"], f"{DATE}T09:47:10-04:00")
        self.assertEqual(acceptance["minute_start_et"], f"{DATE}T09:47:00-04:00")
        self.assertEqual(acceptance["bar_available_et"], f"{DATE}T09:48:00-04:00")
        self.assertEqual(acceptance["close"], 102.5)
        self.assertEqual(post_acceptance["timestamp_et"], f"{DATE}T09:49:00-04:00")
        self.assertEqual(post_acceptance["seconds_after_acceptance"], 60.0)
        self.assertFalse(post_acceptance["source_qualified_retest"])
        self.assertFalse(acceptance["is_source_confirmed_candle_duration"])

    def test_profile_level_crossings_are_separate_from_range_retest(self):
        result = self.audit()
        bullish = result["directional_path_observations"]["bullish"]
        poc = bullish["first_profile_level_crossings"]["poc"]
        self.assertIsNotNone(poc)
        self.assertEqual(poc["level_name"], "poc")
        self.assertNotEqual(poc["level_price"], result["opening_range"]["high"])

    def test_orderflow_is_raw_one_minute_descriptor_not_absorption(self):
        result = self.audit()
        event = result["directional_path_observations"]["bullish"]["first_range_edge_return"]
        minute = event["completed_minute_observation"]
        self.assertEqual(minute["delta"], -2)
        self.assertEqual(minute["volume"], 2)
        self.assertTrue(minute["includes_prints_before_event"])
        self.assertTrue(minute["includes_prints_after_event"])
        self.assertFalse(minute["is_source_rule_or_trade_signal"])
        self.assertIn("aggression_progress_alignment", minute["effort_result_descriptor"])
        self.assertNotIn("absorption", minute["effort_result_descriptor"])

    def test_future_ticks_do_not_change_cutoff_report(self):
        raw = synthetic_tape()
        base = self.audit(raw)
        future = pd.DataFrame({
            "ts": [pd.Timestamp(f"{DATE} 10:05", tz="America/New_York").tz_convert("UTC")],
            "price": [999.0], "volume": [2], "bid_sz": [1], "ask_sz": [1],
            "trade_count": [1], "symbol": ["NQZ5"], "exchange": ["CME"],
        })
        self.assertEqual(base, self.audit(pd.concat([raw, future], ignore_index=True)))

    def test_bearish_breakout_is_reported_independently(self):
        bearish = self.audit()["directional_path_observations"]["bearish"]
        self.assertEqual(bearish["first_breakout"]["price"], 99.5)
        self.assertEqual(bearish["first_range_edge_return"]["price"], 100.0)
        self.assertTrue(bearish["breakout_then_boundary_return_observed"])
        acceptance = bearish["first_completed_minute_close_beyond_range"]
        self.assertIsNotNone(acceptance)
        self.assertLess(acceptance["close"], 99.75)
        post_acceptance = bearish["first_post_acceptance_boundary_return"]
        self.assertIsNotNone(post_acceptance)
        self.assertGreaterEqual(post_acceptance["price"], 99.75)
        self.assertGreater(post_acceptance["seconds_after_acceptance"], 0)

    def test_no_breakout_has_no_retest(self):
        raw = synthetic_tape()
        raw.loc[15:, "price"] = [
            100.5, 100.75, 101.0, 101.25, 101.5,
            101.75, 101.5, 101.25, 101.0, 100.75,
            100.5, 100.25, 100.0, 100.25, 100.5,
        ]
        result = self.audit(raw)
        for direction in ("bullish", "bearish"):
            path = result["directional_path_observations"][direction]
            self.assertIsNone(path["first_breakout"])
            self.assertIsNone(path["first_completed_minute_close_beyond_range"])
            self.assertIsNone(path["first_post_acceptance_boundary_return"])

    def test_naive_cutoff_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            self.audit(as_of=f"{DATE}T10:00:00")

    def test_unsupported_duration_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "minutes must be one"):
            audit_opening_path(synthetic_tape(), DATE, 20, f"{DATE}T10:00:00-04:00")

    def test_missing_minute_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "missing observed print minutes"):
            self.audit(synthetic_tape().drop(index=5))

    def test_unsorted_ticks_are_rejected(self):
        raw = synthetic_tape().iloc[[0, 1, 2, 4, 3] + list(range(5, 30))].reset_index(drop=True)
        with self.assertRaisesRegex(ValueError, "timestamps are not ordered"):
            self.audit(raw)

    def test_outputs_remain_observations_only(self):
        result = self.audit()
        self.assertEqual(result["status"], "causal_orb_path_observation_only")
        self.assertFalse(result["eligible_for_trade_signal"])
        self.assertFalse(result["eligible_for_backtest"])
        self.assertFalse(result["live_authorized"])
        self.assertIn("no near-tolerance band", result["model_separation"]["model_1_profile_reload"])
        self.assertIn("separately from profile crossings", result["model_separation"]["model_2_breakout_retest"])


    def test_signed_nq_sample_returns_are_same_minute_not_qualified_retests(self):
        report = json.loads(OUT.read_text(encoding="utf-8"))
        self.assertEqual(report["status"], "one_session_causal_path_observation_not_strategy_validation")
        self.assertEqual([row["opening_range_minutes"] for row in report["rows"]], [15, 30, 60])
        expected_lags = {15: 0.003999, 30: 0.647993, 60: 0.004989}
        for row in report["rows"]:
            path = row["directional_path_observations"]["bullish"]
            event = path["first_range_edge_return"]
            self.assertTrue(event["same_minute_as_breakout"])
            self.assertFalse(event["source_qualified_retest"])
            self.assertAlmostEqual(event["seconds_after_breakout"], expected_lags[row["opening_range_minutes"]], places=6)
            minute = event["completed_minute_observation"]
            self.assertTrue(minute["includes_prints_before_event"])
            self.assertTrue(minute["includes_prints_after_event"])
            acceptance = path["first_completed_minute_close_beyond_range"]
            self.assertIsNotNone(acceptance)
            self.assertTrue(acceptance["bar_available_et"] <= row["as_of_et"])
            self.assertFalse(acceptance["is_source_confirmed_candle_duration"])
            model_1 = row["model_1_bullish_location_observations"]
            self.assertLessEqual(model_1["reload_region"]["lower_val"], model_1["reload_region"]["upper_poc"])
            self.assertFalse(model_1["profile_fraction_source_confirmed"])
            self.assertFalse(model_1["short_side_symmetry_source_defined"])
            self.assertIsNone(model_1["first_post_breakout_tick_in_region"])
            self.assertIsNone(model_1["first_post_breakout_completed_1m_close_below_val"])
            post_acceptance = path["first_post_acceptance_boundary_return"]
            if row["opening_range_minutes"] == 15:
                self.assertIsNone(post_acceptance)
            else:
                self.assertIsNotNone(post_acceptance)
                expected_post_lags = {30: 7.4, 60: 93.136}
                self.assertAlmostEqual(
                    post_acceptance["seconds_after_acceptance"],
                    expected_post_lags[row["opening_range_minutes"]], places=6
                )
                self.assertFalse(post_acceptance["source_qualified_retest"])
            self.assertFalse(row["eligible_for_trade_signal"])
        for row in report["rows"]:
            crossings = row["directional_path_observations"]["bullish"]["first_profile_level_crossings"]
            self.assertIsNone(crossings["poc"])
            self.assertIsNone(crossings["val"])
        self.assertIsNotNone(report["rows"][0]["directional_path_observations"]["bullish"]["first_profile_level_crossings"]["vah"])
        self.assertIsNone(report["rows"][1]["directional_path_observations"]["bullish"]["first_profile_level_crossings"]["vah"])
        self.assertIsNotNone(report["rows"][2]["directional_path_observations"]["bullish"]["first_profile_level_crossings"]["vah"])


if __name__ == "__main__":
    unittest.main()
