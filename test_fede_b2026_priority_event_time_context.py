import unittest
import pandas as pd

from fede_b2026_priority_event_time_context import (
    as_utc, build_event_record, numeric_match, select_latest_completed_bar,
    select_group_primary_candidates
)


def bar(start, end, last, complete=True, close=100):
    return {
        "timestamp": start,
        "bucket_end": end,
        "actual_last_timestamp": last,
        "open": 99,
        "high": 101,
        "low": 98,
        "close": close,
        "volume": 1000,
        "bar_count": 15,
        "expected_bar_count": 15,
        "complete": complete,
    }


class EventTimeContextTests(unittest.TestCase):
    def test_selects_last_fully_completed_bar_before_event(self):
        frame = pd.DataFrame([
            bar("2026-09-25T01:00:00-04:00", "2026-09-25T01:15:00-04:00",
                "2026-09-25T01:14:00-04:00"),
            bar("2026-09-25T01:15:00-04:00", "2026-09-25T01:30:00-04:00",
                "2026-09-25T01:29:00-04:00", close=105),
            bar("2026-09-25T01:30:00-04:00", "2026-09-25T01:45:00-04:00",
                "2026-09-25T01:44:00-04:00", close=110),
        ])
        result = select_latest_completed_bar(frame, "2026-09-25T01:32:00-04:00")
        self.assertEqual(result["close"], 105)
        self.assertEqual(result["bucket_end"], "2026-09-25T01:30:00-04:00")
        self.assertEqual(result["age_minutes_at_event"], 2.0)

    def test_later_ifvg_snapshot_advances_to_newly_completed_htf_bar(self):
        frame = pd.DataFrame([
            bar("2026-09-25T01:00:00-04:00", "2026-09-25T01:15:00-04:00",
                "2026-09-25T01:14:00-04:00", close=101),
            bar("2026-09-25T01:15:00-04:00", "2026-09-25T01:30:00-04:00",
                "2026-09-25T01:29:00-04:00", close=105),
            bar("2026-09-25T09:30:00-04:00", "2026-09-25T09:45:00-04:00",
                "2026-09-25T09:44:00-04:00", close=110),
            bar("2026-09-25T09:45:00-04:00", "2026-09-25T10:00:00-04:00",
                "2026-09-25T09:59:00-04:00", close=115),
        ])
        at_penetration = select_latest_completed_bar(frame, "2026-09-25T01:32:00-04:00")
        at_ifvg = select_latest_completed_bar(frame, "2026-09-25T10:05:00-04:00")
        self.assertEqual(at_penetration["bucket_end"], "2026-09-25T01:30:00-04:00")
        self.assertEqual(at_ifvg["bucket_end"], "2026-09-25T10:00:00-04:00")
        self.assertEqual(at_ifvg["age_minutes_at_event"], 5.0)

    def test_excludes_incomplete_bar_even_if_bucket_end_is_before_event(self):
        frame = pd.DataFrame([
            bar("2026-09-25T01:00:00-04:00", "2026-09-25T01:15:00-04:00",
                "2026-09-25T01:14:00-04:00", complete=True, close=101),
            bar("2026-09-25T01:15:00-04:00", "2026-09-25T01:30:00-04:00",
                "2026-09-25T01:29:00-04:00", complete=False, close=110),
        ])
        result = select_latest_completed_bar(frame, "2026-09-25T01:32:00-04:00")
        self.assertEqual(result["close"], 101)

    def test_excludes_bar_ending_after_event(self):
        frame = pd.DataFrame([
            bar("2026-09-25T01:00:00-04:00", "2026-09-25T02:00:00-04:00",
                "2026-09-25T01:59:00-04:00", close=111),
        ])
        self.assertIsNone(select_latest_completed_bar(frame, "2026-09-25T01:32:00-04:00"))

    def test_excludes_bar_with_constituent_timestamp_at_event(self):
        frame = pd.DataFrame([
            bar("2026-09-25T01:00:00-04:00", "2026-09-25T01:32:00-04:00",
                "2026-09-25T01:32:00-04:00", close=111),
        ])
        self.assertIsNone(select_latest_completed_bar(frame, "2026-09-25T01:32:00-04:00"))

    def test_can_use_prior_trading_date_bar_for_overnight_event(self):
        frame = pd.DataFrame([
            bar("2026-09-24T18:00:00-04:00", "2026-09-24T22:00:00-04:00",
                "2026-09-24T21:59:00-04:00", close=30790.75),
            bar("2026-09-25T00:00:00-04:00", "2026-09-25T04:00:00-04:00",
                "2026-09-25T03:59:00-04:00", close=30850.5),
        ])
        result = select_latest_completed_bar(frame, "2026-09-25T01:32:00-04:00")
        self.assertEqual(result["close"], 30790.75)
        self.assertEqual(result["bucket_end"], "2026-09-24T22:00:00-04:00")

    def test_build_event_record_keeps_penetration_and_ifvg_context_separate(self):
        candidate = {
            "event_id": "2026-09-25|ny_am_0930_1100|prev_day_high|5m|192",
            "sweep_group_id": "sweep-a",
            "trading_date": "2026-09-25",
            "candidate_window": "ny_am_0930_1100",
            "penetration_available_at_et": "2026-09-25T09:32:00-04:00",
            "ifvg_available_at_et": "2026-09-25T09:47:00-04:00",
            "penetration_window": "ny_am_0930_1100",
            "chronology_class": "same_window_same_bar_reclaim",
            "same_window_sequence": True,
            "level_name": "prev_day_high",
            "level_price": 30827.5,
            "candidate_trade_direction": "short",
            "ifvg_timeframe_minutes": 5,
            "candidate_target_name_proxy": "prev_day_low",
            "candidate_target_price_proxy": 30370.75,
        }
        context = {
            "context_is_input_only": True,
            "prev_day_complete": True,
            "prev_week_complete": True,
            "prev_day_high": 30827.5,
            "prev_day_low": 30370.75,
        }
        fifteen = pd.DataFrame([
            bar("2026-09-25T09:15:00-04:00", "2026-09-25T09:30:00-04:00",
                "2026-09-25T09:29:00-04:00", close=100),
            bar("2026-09-25T09:30:00-04:00", "2026-09-25T09:45:00-04:00",
                "2026-09-25T09:44:00-04:00", close=105),
            bar("2026-09-25T09:45:00-04:00", "2026-09-25T10:00:00-04:00",
                "2026-09-25T09:59:00-04:00", close=110),
        ])
        hourly = pd.DataFrame([
            bar("2026-09-25T08:00:00-04:00", "2026-09-25T09:00:00-04:00",
                "2026-09-25T08:59:00-04:00", close=100),
        ])
        four_hour = pd.DataFrame([
            bar("2026-09-25T02:00:00-04:00", "2026-09-25T06:00:00-04:00",
                "2026-09-25T05:59:00-04:00", close=100),
        ])
        result = build_event_record(
            candidate, "5", context, {15: fifteen, 60: hourly, 240: four_hour}, "chart.svg"
        )
        self.assertEqual(result["tf_15m_bucket_end"], "2026-09-25T09:30:00-04:00")
        self.assertEqual(result["tf_15m_entry_bucket_end"], "2026-09-25T09:45:00-04:00")
        self.assertEqual(result["tf_15m_entry_age_minutes_at_event"], 2.0)
        self.assertTrue(result["all_selected_bars_precede_event"])
        self.assertTrue(result["all_entry_time_bars_precede_ifvg"])

    def test_rejects_timezone_naive_event(self):
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            as_utc("2026-09-25T01:32:00")

    def test_level_mapping_uses_exact_price_tolerance(self):
        self.assertTrue(numeric_match(30827.5, 30827.5))
        self.assertFalse(numeric_match(30827.5, 30827.75))
        self.assertIsNone(numeric_match(None, 30827.5))


    def test_group_primary_uses_earliest_ifvg_availability_before_timeframe(self):
        chronology = pd.DataFrame([
            {"sweep_group_id": "sep", "event_id": "sep|5m",
             "ifvg_available_at_et": "2026-09-25T10:05:00-04:00", "ifvg_timeframe_minutes": 5},
            {"sweep_group_id": "sep", "event_id": "sep|1m",
             "ifvg_available_at_et": "2026-09-25T09:31:00-04:00", "ifvg_timeframe_minutes": 1},
            {"sweep_group_id": "aug", "event_id": "aug|15m",
             "ifvg_available_at_et": "2026-08-07T10:00:00-04:00", "ifvg_timeframe_minutes": 15},
            {"sweep_group_id": "aug", "event_id": "aug|5m",
             "ifvg_available_at_et": "2026-08-07T10:00:00-04:00", "ifvg_timeframe_minutes": 5},
        ])
        selected = select_group_primary_candidates(chronology)
        chosen = dict(zip(selected.sweep_group_id, selected.event_id))
        self.assertEqual(chosen["sep"], "sep|1m")
        self.assertEqual(chosen["aug"], "aug|5m")  # stable representative only; tie is preserved elsewhere


if __name__ == "__main__":
    unittest.main()
