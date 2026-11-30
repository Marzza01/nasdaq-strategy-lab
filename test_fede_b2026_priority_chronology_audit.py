import unittest

from fede_b2026_priority_chronology_audit import (
    audit_candidate, build_audit, summarize, window_for
)


def candidate(event_id, pen, reclaim, ifvg, fvg, same_bar=False,
              pen_outside=False, delta=0, tf=1, level="prev_day_high"):
    return {
        "event_id": event_id,
        "trading_date": event_id.split("|")[0],
        "level_name": level,
        "level_price": 100.0,
        "candidate_trade_direction": "short",
        "penetration_available_at_et": pen,
        "penetration_bar_close_outside": pen_outside,
        "reclaim_available_at_et": reclaim,
        "same_bar_penetration_reclaim": same_bar,
        "penetration_to_reclaim_minutes": delta,
        "fvg_created_available_at_et": fvg,
        "fvg_age_minutes_at_reclaim": None,
        "ifvg_available_at_et": ifvg,
        "ifvg_timeframe_minutes": tf,
        "reclaim_to_ifvg_minutes": 2,
        "ifvg_body_close_confirmed": True,
        "candidate_target_name_proxy": "prev_day_low",
        "candidate_target_price_proxy": 90.0,
        "fvg_path_count_geometric": 3,
        "fvg_path_count_untouched_proxy": 1,
        "fvg_path_count_not_fully_filled_proxy": 2,
    }


class ChronologyAuditTests(unittest.TestCase):
    def test_window_mapping_uses_new_york_clock(self):
        self.assertEqual(window_for("2026-11-02T08:30:00-05:00"), "asia_0800_0930")
        self.assertEqual(window_for("2026-11-02T09:30:00-05:00"), "ny_am_0930_1100")
        self.assertEqual(window_for("2026-11-02T11:00:00-05:00"), "outside_strategy_windows")

    def test_rejects_naive_timestamps(self):
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            window_for("2026-11-02T09:30:00")

    def test_same_window_same_bar_is_rank_one_manual_review(self):
        row = candidate(
            "2026-10-07|ny_am_0930_1100|prev_day_high|1m|1",
            "2026-10-07T10:26:00-04:00", "2026-10-07T10:26:00-04:00",
            "2026-10-07T10:28:00-04:00", "2026-10-07T10:23:00-04:00",
            same_bar=True
        )
        result = audit_candidate(row)
        self.assertEqual(result["chronology_class"], "same_window_same_bar_reclaim")
        self.assertEqual(result["review_rank"], 1)
        self.assertTrue(result["manual_source_review_required"])
        self.assertFalse(result["eligible_for_trade_signal"])
        self.assertFalse(result["eligible_for_backtest"])

    def test_same_window_delayed_reclaim_has_no_invented_threshold(self):
        row = candidate(
            "2026-07-31|ny_am_0930_1100|prev_week_low|5m|1",
            "2026-07-31T10:07:00-04:00", "2026-07-31T10:21:00-04:00",
            "2026-07-31T10:30:00-04:00", "2026-07-31T10:15:00-04:00",
            delta=14, tf=5
        )
        result = audit_candidate(row)
        self.assertEqual(result["chronology_class"], "same_window_delayed_reclaim")
        self.assertEqual(result["review_rank"], 2)
        self.assertIn("does not define a universal maximum", result["review_notes"])

    def test_cross_window_penetration_is_flagged_not_auto_rejected(self):
        row = candidate(
            "2026-08-07|ny_am_0930_1100|prev_day_high|5m|1",
            "2026-08-07T08:31:00-04:00", "2026-08-07T09:58:00-04:00",
            "2026-08-07T10:00:00-04:00", "2026-08-07T08:40:00-04:00",
            delta=87, tf=5
        )
        result = audit_candidate(row)
        self.assertEqual(result["chronology_class"], "cross_window_or_outside_penetration")
        self.assertFalse(result["same_window_sequence"])
        self.assertTrue(result["manual_source_review_required"])
        self.assertFalse(result["eligible_for_trade_signal"])

    def test_outside_window_penetration_is_flagged(self):
        row = candidate(
            "2026-09-25|ny_am_0930_1100|prev_day_high|5m|1",
            "2026-09-25T01:32:00-04:00", "2026-09-25T09:30:00-04:00",
            "2026-09-25T10:05:00-04:00", "2026-09-25T01:40:00-04:00",
            delta=478, tf=5, pen_outside=True
        )
        result = audit_candidate(row)
        self.assertEqual(result["penetration_window"], "outside_strategy_windows")
        self.assertEqual(result["chronology_class"], "cross_window_or_outside_penetration")

    def test_rejects_ifvg_before_reclaim(self):
        row = candidate(
            "2026-10-07|ny_am_0930_1100|prev_day_high|1m|1",
            "2026-10-07T10:26:00-04:00", "2026-10-07T10:27:00-04:00",
            "2026-10-07T10:25:00-04:00", "2026-10-07T10:23:00-04:00"
        )
        with self.assertRaisesRegex(ValueError, "IFVG is earlier"):
            audit_candidate(row)

    def test_rejects_fvg_creation_after_ifvg(self):
        row = candidate(
            "2026-10-07|ny_am_0930_1100|prev_day_high|1m|1",
            "2026-10-07T10:26:00-04:00", "2026-10-07T10:26:00-04:00",
            "2026-10-07T10:28:00-04:00", "2026-10-07T10:29:00-04:00",
            same_bar=True
        )
        with self.assertRaisesRegex(ValueError, "FVG creation occurs after"):
            audit_candidate(row)

    def test_groups_two_timeframes_as_one_sweep_event(self):
        a = candidate(
            "2026-09-25|ny_am_0930_1100|prev_day_high|5m|1",
            "2026-09-25T01:32:00-04:00", "2026-09-25T09:30:00-04:00",
            "2026-09-25T10:05:00-04:00", "2026-09-25T01:40:00-04:00",
            delta=478, tf=5
        )
        b = candidate(
            "2026-09-25|ny_am_0930_1100|prev_day_high|15m|2",
            "2026-09-25T01:32:00-04:00", "2026-09-25T09:30:00-04:00",
            "2026-09-25T10:15:00-04:00", "2026-09-25T02:00:00-04:00",
            delta=478, tf=15
        )
        result = build_audit({"candidate_rows": [a, b]})
        self.assertEqual(result["sweep_group_id"].nunique(), 1)
        self.assertTrue(result["same_sweep_alternative_timeframe"].all())
        summary = summarize({"priority_candidates": 2}, result)
        self.assertEqual(summary["unique_sweep_groups"], 1)
        self.assertEqual(summary["duplicate_timeframe_rows"], 2)
        self.assertEqual(summary["trade_signals"], 0)

    def test_full_candidate_audit_never_enables_trading(self):
        row = candidate(
            "2026-10-14|asia_0800_0930|prev_day_low|1m|1",
            "2026-10-14T08:36:00-04:00", "2026-10-14T08:36:00-04:00",
            "2026-10-14T08:47:00-04:00", "2026-10-14T08:43:00-04:00",
            same_bar=True
        )
        result = audit_candidate(row)
        self.assertFalse(result["eligible_for_trade_signal"])
        self.assertFalse(result["eligible_for_backtest"])


if __name__ == "__main__":
    unittest.main()
