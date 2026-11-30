import unittest
import pandas as pd

from fede_liquidity_cycle_variant_triage import build_triage, _priority_tier


class VariantTriageTests(unittest.TestCase):
    def _base(self, tf, available, total=False, untouched=False, notfull=False):
        return {
            "trading_date": "2026-11-02",
            "window": "ny_am_0930_1100",
            "level_name": "prev_day_high",
            "level_price": 100.0,
            "sweep_available_at": "2026-11-02T09:35:00-05:00",
            "ifvg_available_at": available,
            "ifvg_timeframe_minutes": tf,
            "fvg_path_count": 1 if total else 4,
            "fvg_path_count_untouched": 1 if untouched else 2,
            "fvg_path_count_not_fully_filled": 1 if notfull else 3,
            "exactly_one_fvg_on_path": total,
            "exactly_one_untouched_fvg_on_path": untouched,
            "exactly_one_not_fully_filled_fvg_on_path": notfull,
        }

    def _queue(self, bucket="first_candidate", variants=2):
        return pd.DataFrame([{
            "event_id": "LQ-test",
            "trading_date": "2026-11-02",
            "window": "ny_am_0930_1100",
            "sweep_level_name": "prev_day_high",
            "sweep_level_price": 100.0,
            "sweep_available_at": "2026-11-02T09:35:00-05:00",
            "priority_bucket": bucket,
            "candidate_rank_in_window": 1,
            "candidate_timeframe_minutes": 1,
            "timeframe_variant_count": variants,
            "ifvg_available_at": "2026-11-02T09:40:00-05:00",
            "minutes_sweep_to_ifvg_inversion": 5.0,
            "minutes_ifvg_created_before_sweep": 0.0,
            "candidate_target_name_proxy": "prev_day_low",
            "candidate_target_distance_points_proxy": 10.0,
            "chart_path": "charts/test.svg",
        }])

    def test_alternative_timeframe_can_supply_single_total_fvg(self):
        matches = pd.DataFrame([
            self._base(1, "2026-11-02T09:40:00-05:00", untouched=True),
            self._base(5, "2026-11-02T09:45:00-05:00", total=True, untouched=True),
        ])
        result, summary = build_triage(matches, self._queue())
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["single_total_fvg_timeframes"], "5")
        self.assertEqual(result.iloc[0]["single_untouched_fvg_timeframes"], "1,5")
        self.assertEqual(result.iloc[0]["review_tier"], "01_first_or_tied_single_total_fvg")
        self.assertEqual(summary["events_with_single_total_fvg_in_any_timeframe"], 1)

    def test_first_candidate_is_prioritized_before_later_fallback(self):
        self.assertEqual(_priority_tier(True, False, True, False),
                         "02_first_or_tied_single_untouched_proxy")
        self.assertEqual(_priority_tier(False, True, True, True),
                         "05_later_single_total_fvg")

    def test_tied_first_candidates_are_not_treated_as_later(self):
        self.assertEqual(_priority_tier(True, False, False, True),
                         "03_first_or_tied_single_not_fully_filled_proxy")

    def test_no_single_zone_proxy_stays_unqualified(self):
        self.assertEqual(_priority_tier(True, False, False, False),
                         "04_first_or_tied_no_single_zone_proxy")
        self.assertEqual(_priority_tier(False, False, False, False),
                         "08_later_no_single_zone_proxy")

    def test_multiple_timeframe_variants_remain_one_event(self):
        matches = pd.DataFrame([
            self._base(1, "2026-11-02T09:40:00-05:00", untouched=True),
            self._base(5, "2026-11-02T09:45:00-05:00", total=True, untouched=True),
            self._base(15, "2026-11-02T09:50:00-05:00", notfull=True),
        ])
        result, _ = build_triage(matches, self._queue(variants=3))
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["timeframe_variant_count"], 3)
        self.assertEqual(result.iloc[0]["single_not_fully_filled_fvg_timeframes"], "15")


if __name__ == "__main__":
    unittest.main()
