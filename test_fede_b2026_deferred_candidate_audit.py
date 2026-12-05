import pandas as pd
import unittest

from fede_b2026_deferred_candidate_audit import build_report
from fede_b2026_manual_adjudication_packet import build_packet
from fede_b2026_priority_chronology_audit import build_audit


def chronology_row(event_id, timeframe, ifvg_time):
    return {
        "event_id": event_id,
        "trading_date": "2026-07-31",
        "candidate_window": "ny_am_0930_1100",
        "candidate_trade_direction": "long",
        "level_name": "prev_week_low",
        "level_price": 28212.5,
        "penetration_available_at_et": "2026-07-31T10:07:00-04:00",
        "reclaim_available_at_et": "2026-07-31T10:21:00-04:00",
        "ifvg_available_at_et": ifvg_time,
        "ifvg_timeframe_minutes": timeframe,
        "same_bar_penetration_reclaim": False,
        "fvg_created_available_at_et": "2026-07-31T10:15:00-04:00",
        "penetration_bar_close_outside": True,
        "penetration_to_reclaim_minutes": 14,
        "reclaim_to_ifvg_minutes": 9,
        "ifvg_body_close_confirmed": True,
        "candidate_target_name_proxy": "prev_day_high",
        "candidate_target_price_proxy": 28410.0,
        "fvg_path_count_geometric": 7,
        "fvg_path_count_untouched_proxy": 1,
        "fvg_path_count_not_fully_filled_proxy": 1,
    }


class DeferredCandidateAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_report()

    def test_priority_inventory_reconciles_to_six_unique_events(self):
        s = self.report["summary"]
        self.assertEqual(s["priority_index_rows"], 7)
        self.assertEqual(s["priority_unique_sweep_groups"], 6)
        self.assertEqual(s["manual_packet_unique_events"], 6)
        self.assertEqual(s["manual_packet_priority_variants"], 7)
        self.assertEqual(s["manual_decision_fields_filled"], 0)

    def test_july_31_one_minute_candidate_is_later_same_sweep_candidate(self):
        row = next(x for x in self.report["deferred_candidates"]
                   if x["candidate_event_id"].endswith("|1m|995"))
        self.assertTrue(row["same_sweep_group"])
        self.assertEqual(row["primary_event_id"], "2026-07-31|ny_am_0930_1100|prev_week_low|5m|197")
        self.assertEqual(row["candidate_event_id"], "2026-07-31|ny_am_0930_1100|prev_week_low|1m|995")
        self.assertEqual(row["primary_ifvg_available_at_et"], "2026-07-31T10:30:00-04:00")
        self.assertEqual(row["candidate_ifvg_available_at_et"], "2026-07-31T10:36:00-04:00")
        self.assertEqual(row["minutes_after_primary"], 6)
        self.assertEqual(row["primary_ifvg_timeframe_minutes"], 5)
        self.assertEqual(row["candidate_ifvg_timeframe_minutes"], 1)

    def test_geometric_priority_is_not_promoted_to_a_fede_rule(self):
        row = next(x for x in self.report["deferred_candidates"]
                   if x["candidate_event_id"].endswith("|1m|995"))
        self.assertEqual(row["candidate_visual_review_priority"], "standard_review")
        self.assertEqual(row["candidate_fvg_path_count_geometric"], 25)
        self.assertEqual(row["candidate_fvg_path_count_untouched"], 0)
        self.assertEqual(self.report["summary"]["trade_signals"], 0)
        self.assertEqual(self.report["summary"]["backtest_trades"], 0)
        self.assertFalse(self.report["summary"]["live_trading_authorized"])

    def test_priority_index_flags_earlier_and_same_time_candidates(self):
        self.assertEqual(self.report["summary"]["earlier_unselected_candidates"], 1)
        self.assertEqual(self.report["summary"]["same_time_unselected_candidates"], 1)
        self.assertEqual(self.report["summary"]["deferred_same_sweep_candidates"], 2)
        earlier = self.report["earlier_unselected_candidates"][0]
        self.assertEqual(earlier["candidate_event_id"], "2026-09-25|ny_am_0930_1100|prev_day_high|1m|930")
        self.assertEqual(earlier["minutes_after_primary"], -34)
        tied = self.report["same_time_unselected_candidates"][0]
        self.assertEqual(tied["candidate_event_id"], "2026-08-07|ny_am_0930_1100|prev_day_high|15m|63")
        self.assertEqual(tied["minutes_after_primary"], 0)
        self.assertEqual(self.report["summary"]["packet_primary_mismatches_vs_broader_earliest"], 1)
        self.assertEqual(self.report["summary"]["manual_packet_variants_needed_for_full_same_sweep_coverage"], 11)

    def test_all_four_omitted_variants_have_real_source_indexed_charts(self):
        items = (self.report["earlier_unselected_candidates"]
                 + self.report["same_time_unselected_candidates"]
                 + self.report["deferred_candidates"])
        self.assertEqual(len(items), 4)
        for item in items:
            self.assertTrue(item["candidate_chart_exists"], item["candidate_chart_path"])
            self.assertTrue(item["candidate_chart_sha256"])

    def test_primary_target_proxy_is_flagged_as_already_touched(self):
        target = self.report["july_31_primary_target_proxy"]
        self.assertTrue(target["touched_before_ifvg"])
        self.assertEqual(target["minutes_before_ifvg"], 860)
        self.assertEqual(target["first_touch_available_at_et"], "2026-07-30T18:03:00-04:00")

    def test_chronology_orders_by_ifvg_availability_before_timeframe(self):
        rows = [
            chronology_row("2026-07-31|ny_am_0930_1100|prev_week_low|5m|197", 5, "2026-07-31T10:30:00-04:00"),
            chronology_row("2026-07-31|ny_am_0930_1100|prev_week_low|1m|995", 1, "2026-07-31T10:36:00-04:00"),
        ]
        audit = build_audit({"candidate_rows": rows})
        self.assertEqual(audit.iloc[0]["ifvg_timeframe_minutes"], 5)
        self.assertEqual(audit.iloc[0]["ifvg_available_at_et"], "2026-07-31T10:30:00-04:00")

    def test_manual_packet_chooses_earliest_ifvg_not_smallest_timeframe(self):
        event5 = "2026-07-31|ny_am_0930_1100|prev_week_low|5m|197"
        event1 = "2026-07-31|ny_am_0930_1100|prev_week_low|1m|995"
        group = "2026-07-31|prev_week_low|28212.5|2026-07-31T10:21:00-04:00"
        chronology = pd.DataFrame([
            {
                "sweep_group_id": group, "event_id": event1, "trading_date": "2026-07-31",
                "ifvg_timeframe_minutes": 1, "ifvg_available_at_et": "2026-07-31T10:36:00-04:00",
                "review_rank": 2, "chronology_class": "same_window_delayed_reclaim",
                "penetration_available_at_et": "2026-07-31T10:07:00-04:00",
                "penetration_window": "ny_am_0930_1100", "same_window_sequence": True,
                "reclaim_available_at_et": "2026-07-31T10:21:00-04:00",
                "candidate_window": "ny_am_0930_1100", "candidate_trade_direction": "long",
                "level_name": "prev_week_low", "level_price": 28212.5,
                "candidate_target_name_proxy": "prev_day_high", "candidate_target_price_proxy": 28410.0,
            },
            {
                "sweep_group_id": group, "event_id": event5, "trading_date": "2026-07-31",
                "ifvg_timeframe_minutes": 5, "ifvg_available_at_et": "2026-07-31T10:30:00-04:00",
                "review_rank": 2, "chronology_class": "same_window_delayed_reclaim",
                "penetration_available_at_et": "2026-07-31T10:07:00-04:00",
                "penetration_window": "ny_am_0930_1100", "same_window_sequence": True,
                "reclaim_available_at_et": "2026-07-31T10:21:00-04:00",
                "candidate_window": "ny_am_0930_1100", "candidate_trade_direction": "long",
                "level_name": "prev_week_low", "level_price": 28212.5,
                "candidate_target_name_proxy": "prev_day_high", "candidate_target_price_proxy": 28410.0,
            },
        ])
        context = pd.DataFrame([{"sweep_group_id": group, "event_id": event5, "chart_path": "primary.svg"}])
        template = pd.DataFrame([{"event_id": event5, "chart_path": "primary.svg"}])
        result = build_packet(chronology, context, template)
        self.assertEqual(result.iloc[0]["event_id"], event5)
        self.assertEqual(result.iloc[0]["source_event_ids"].split(";")[0], event5)
        self.assertEqual(set(result.iloc[0]["source_event_ids"].split(";")), {event5, event1})


if __name__ == "__main__":
    unittest.main()
