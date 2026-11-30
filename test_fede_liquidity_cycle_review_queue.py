import unittest
import pandas as pd

from fede_liquidity_cycle_review_queue import (
    build_review_template, classify_window_priority, group_matches_by_sweep,
    validate_generated_outputs,
)
from fede_b2026_review_schema import FIELDS


class LiquidityCycleReviewQueueTests(unittest.TestCase):
    def _match(self, day, window, level, price, sweep, ifvg, tf, idx):
        return {
            "trading_date": day,
            "window": window,
            "level_name": level,
            "level_price": price,
            "sweep_available_at": sweep,
            "ifvg_available_at": ifvg,
            "ifvg_timeframe_minutes": tf,
            "ifvg_created_index": idx,
            "ifvg_inverted_index": idx + 1,
            "sweep_direction": -1 if "high" in level else 1,
            "fvg_lower": 99.0,
            "fvg_upper": 100.0,
            "inversion_close": 98.0,
            "minutes_after_sweep": 2.0,
            "candidate_target_name": "prev_day_low",
            "candidate_target_price": 90.0,
            "candidate_target_distance_points": 8.0,
            "fvg_path_count": 4,
            "fvg_path_count_untouched": 1,
            "fvg_path_count_not_fully_filled": 2,
            "exactly_one_fvg_on_path": False,
            "exactly_one_untouched_fvg_on_path": True,
            "exactly_one_not_fully_filled_fvg_on_path": False,
            "is_new_vs_first_reclaim_baseline": True,
            "same_bar_close": False,
        }

    def test_timeframe_variants_collapse_to_one_sweep_group(self):
        rows = [
            self._match("2026-11-02", "ny_am_0930_1100", "prev_day_high", 100.0,
                        "2026-11-02T09:35:00-05:00", "2026-11-02T09:40:00-05:00", 1, 10),
            self._match("2026-11-02", "ny_am_0930_1100", "prev_day_high", 100.0,
                        "2026-11-02T09:35:00-05:00", "2026-11-02T09:45:00-05:00", 5, 4),
        ]
        grouped = group_matches_by_sweep(pd.DataFrame(rows))
        self.assertEqual(len(grouped), 1)
        self.assertEqual(grouped.iloc[0]["candidate_timeframe_minutes"], 1)
        self.assertEqual(grouped.iloc[0]["timeframe_variant_count"], 2)

    def test_same_time_earliest_candidates_are_preserved_as_tie(self):
        rows = [
            self._match("2026-11-02", "ny_am_0930_1100", "prev_day_high", 100.0,
                        "2026-11-02T09:35:00-05:00", "2026-11-02T09:40:00-05:00", 1, 10),
            self._match("2026-11-02", "ny_am_0930_1100", "prev_day_low", 90.0,
                        "2026-11-02T09:36:00-05:00", "2026-11-02T09:40:00-05:00", 1, 11),
            self._match("2026-11-02", "ny_am_0930_1100", "prev_week_low", 80.0,
                        "2026-11-02T09:38:00-05:00", "2026-11-02T09:42:00-05:00", 1, 12),
        ]
        grouped = group_matches_by_sweep(pd.DataFrame(rows))
        classified = classify_window_priority(grouped)
        self.assertEqual(int((classified["priority_bucket"] == "first_candidate_tie").sum()), 2)
        self.assertEqual(int((classified["priority_bucket"] == "later_candidate").sum()), 1)
        self.assertTrue(classified["is_first_candidate_tie"].sum() == 2)

    def test_unique_earliest_candidate_and_later_alternative(self):
        rows = [
            self._match("2026-11-02", "asia_0800_0930", "prev_day_high", 100.0,
                        "2026-11-02T08:10:00-05:00", "2026-11-02T08:12:00-05:00", 1, 10),
            self._match("2026-11-02", "asia_0800_0930", "prev_day_low", 90.0,
                        "2026-11-02T08:15:00-05:00", "2026-11-02T08:20:00-05:00", 1, 20),
        ]
        classified = classify_window_priority(group_matches_by_sweep(pd.DataFrame(rows)))
        self.assertEqual(classified["priority_bucket"].tolist(), ["first_candidate", "later_candidate"])

    def test_all_35_manual_fields_remain_blank(self):
        rows = [{
            "event_id": "id", "trading_date": "2026-11-02", "window": "ny_am_0930_1100",
            "priority_bucket": "first_candidate", "candidate_rank_in_window": 1,
            "candidate_timeframe_minutes": 1, "timeframe_variant_count": 1,
            "timeframe_variants_json": "[]", "sweep_available_at": "2026-11-02T09:35:00-05:00",
            "ifvg_available_at": "2026-11-02T09:40:00-05:00", "level_name": "prev_day_high",
            "level_price": 100.0, "sweep_direction": -1, "fvg_lower": 99.0,
            "fvg_upper": 100.0, "inversion_close": 98.0, "candidate_target_name": "prev_day_low",
            "candidate_target_price": 90.0, "candidate_target_distance_points": 8.0,
            "fvg_path_count": 4, "fvg_path_count_untouched": 1,
            "exactly_one_untouched_fvg_on_path": True,
            "is_new_vs_first_reclaim_baseline": True,
        }]
        groups = pd.DataFrame(rows)
        for field in FIELDS:
            groups[field] = ""
        template = build_review_template(groups)
        self.assertEqual(len(template), 1)
        self.assertTrue(template[FIELDS].fillna("").eq("").all().all())

    def test_generated_full_review_pack_is_complete_and_causal(self):
        result = validate_generated_outputs()
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["unique_sweep_events"], 423)
        self.assertEqual(result["charts"], 423)
        self.assertTrue(result["manual_fields_all_blank"])
        self.assertTrue(result["all_htf_context_causal"])

    def test_event_ids_are_unique_for_distinct_sweeps(self):
        rows = [
            self._match("2026-11-02", "ny_am_0930_1100", "prev_day_high", 100.0,
                        "2026-11-02T09:35:00-05:00", "2026-11-02T09:40:00-05:00", 1, 10),
            self._match("2026-11-02", "ny_am_0930_1100", "prev_day_low", 90.0,
                        "2026-11-02T09:36:00-05:00", "2026-11-02T09:42:00-05:00", 1, 12),
        ]
        grouped = group_matches_by_sweep(pd.DataFrame(rows))
        self.assertEqual(grouped["event_id"].nunique(), 2)


if __name__ == "__main__":
    unittest.main()
