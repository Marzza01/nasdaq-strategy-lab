import unittest
import pandas as pd
from fede_b2026_alternative_targets import candidate_levels, build_target_research


def fixture():
    times = pd.date_range("2026-11-02T09:00:00-04:00", periods=13, freq="min")
    lows = [102, 101, 100, 99, 95, 98, 99, 97, 99, 100, 97, 96, 80]
    highs = [104, 103, 102, 101, 100, 101, 102, 101, 102, 103, 102, 101, 100]
    closes = [103, 102, 101, 100, 98, 99, 100, 99, 100, 100, 99, 98, 90]
    bars = pd.DataFrame({
        "trading_date": ["2026-11-02"] * len(times),
        "timestamp_local": [x.isoformat() for x in times],
        "window": ["ny_am_0930_1100"] * len(times),
        "open": closes, "high": highs, "low": lows, "close": closes,
        "volume": [100] * len(times),
    })
    event = pd.Series({
        "event_id": "synthetic-short",
        "trading_date": "2026-11-02",
        "window": "ny_am_0930_1100",
        "candidate_timeframe_minutes": 1,
        "ifvg_available_at": "2026-11-02T09:10:00-04:00",
        "structural_ifvg_direction": -1,
        "inversion_close": 100.0,
    })
    return event, bars


class AlternativeTargetTests(unittest.TestCase):
    def test_target_levels_are_derived_only_from_pre_event_bars(self):
        event, bars = fixture()
        levels, pre, post = candidate_levels(event, bars)
        self.assertEqual(len(pre), 10)
        self.assertEqual(len(post), 3)
        self.assertTrue(levels)
        self.assertNotIn(80.0, [x["target_proxy_price"] for x in levels])
        self.assertEqual(levels[0]["target_proxy_type"], "unswept_pivot_low")
        self.assertEqual(levels[0]["target_proxy_price"], 97.0)

    def test_future_extreme_cannot_change_pre_event_target_selection(self):
        event, bars = fixture()
        before, _, _ = candidate_levels(event, bars)
        altered = bars.copy()
        altered.loc[12, "low"] = 10.0
        after, _, _ = candidate_levels(event, altered)
        self.assertEqual(before, after)

    def test_nearest_candidate_target_touch_is_not_a_trade(self):
        event, bars = fixture()
        events = pd.DataFrame([event])
        result = build_target_research(events, bars).iloc[0]
        self.assertTrue(result['target_proxy_touched_after_ifvg'])
        self.assertEqual(result["status"], "research_proxy_only_not_trade")

    def test_first_touch_time_is_an_interval_not_an_exact_intrabar_minute(self):
        event, bars = fixture()
        result = build_target_research(pd.DataFrame([event]), bars).iloc[0]
        self.assertEqual(result["minutes_to_target_proxy_touch_lower_bound"], 0.0)
        self.assertEqual(result["minutes_to_target_proxy_touch_upper_bound_exclusive"], 1.0)
        self.assertEqual(result["target_touch_time_precision"], "1m_bar_interval_not_intrabar_timestamp")
        self.assertTrue(str(result["first_target_touch_bar_end"]).endswith("09:11:00-04:00"))

    def test_prior_day_week_targets_are_excluded_without_overnight_mnq_history(self):
        event, bars = fixture()
        event["prev_day_low"] = 94.0
        event["prev_week_low"] = 92.0
        levels, _, _ = candidate_levels(event, bars)
        kinds = [x["target_proxy_type"] for x in levels]
        self.assertNotIn("prev_day_low", kinds)
        self.assertNotIn("prev_week_low", kinds)

    def test_naive_event_timestamp_is_rejected(self):
        event, bars = fixture()
        event["ifvg_available_at"] = "2026-11-02 09:10:00"
        with self.assertRaises(ValueError):
            candidate_levels(event, bars)


if __name__ == "__main__":
    unittest.main()
