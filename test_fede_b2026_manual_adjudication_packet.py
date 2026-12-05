import unittest
import pandas as pd

from fede_b2026_manual_adjudication_packet import build_packet


def inputs():
    chronology = pd.DataFrame([
        {
            "sweep_group_id": "2026-09-25|prev_day_high|30827.5|09:30",
            "event_id": "event-5m",
            "trading_date": "2026-09-25",
            "ifvg_timeframe_minutes": 5,
            "review_rank": 3,
            "candidate_window": "ny_am_0930_1100",
            "candidate_trade_direction": "short",
            "penetration_window": "outside_strategy_windows",
            "chronology_class": "cross_window_or_outside_penetration",
            "same_window_sequence": False,
            "penetration_available_at_et": "2026-09-25T01:32:00-04:00",
            "reclaim_available_at_et": "2026-09-25T09:30:00-04:00",
            "penetration_to_reclaim_minutes": 478,
            "same_bar_penetration_reclaim": False,
            "ifvg_available_at_et": "2026-09-25T10:05:00-04:00",
            "level_name": "prev_day_high",
            "level_price": 30827.5,
            "candidate_target_name_proxy": "prev_day_low",
            "candidate_target_price_proxy": 30370.75,
        },
        {
            "sweep_group_id": "2026-09-25|prev_day_high|30827.5|09:30",
            "event_id": "event-15m",
            "trading_date": "2026-09-25",
            "ifvg_timeframe_minutes": 15,
            "review_rank": 3,
            "candidate_window": "ny_am_0930_1100",
            "candidate_trade_direction": "short",
            "penetration_window": "outside_strategy_windows",
            "chronology_class": "cross_window_or_outside_penetration",
            "same_window_sequence": False,
            "penetration_available_at_et": "2026-09-25T01:32:00-04:00",
            "reclaim_available_at_et": "2026-09-25T09:30:00-04:00",
            "penetration_to_reclaim_minutes": 478,
            "same_bar_penetration_reclaim": False,
            "ifvg_available_at_et": "2026-09-25T10:15:00-04:00",
            "level_name": "prev_day_high",
            "level_price": 30827.5,
            "candidate_target_name_proxy": "prev_day_low",
            "candidate_target_price_proxy": 30370.75,
        },
        {
            "sweep_group_id": "2026-10-14|prev_day_low|30591.25|08:36",
            "event_id": "event-asia",
            "trading_date": "2026-10-14",
            "ifvg_timeframe_minutes": 1,
            "review_rank": 1,
            "candidate_window": "asia_0800_0930",
            "candidate_trade_direction": "long",
            "penetration_window": "asia_0800_0930",
            "chronology_class": "same_window_same_bar_reclaim",
            "same_window_sequence": True,
            "penetration_available_at_et": "2026-10-14T08:36:00-04:00",
            "reclaim_available_at_et": "2026-10-14T08:36:00-04:00",
            "penetration_to_reclaim_minutes": 0,
            "same_bar_penetration_reclaim": True,
            "ifvg_available_at_et": "2026-10-14T08:47:00-04:00",
            "level_name": "prev_day_low",
            "level_price": 30591.25,
            "candidate_target_name_proxy": "prev_day_high",
            "candidate_target_price_proxy": 30905.5,
        },
    ])
    context = pd.DataFrame([
        {
            "sweep_group_id": "2026-09-25|prev_day_high|30827.5|09:30",
            "event_id": "event-5m",
            "chart_path": "chart-5m.svg",
            "event_time_context_status": "causal_context_and_level_mapping_complete",
            "sweep_level_matches_prior_context": True,
            "target_level_matches_prior_context": True,
            "tf_15m_bucket_end": "2026-09-25T01:30:00-04:00",
        },
        {
            "sweep_group_id": "2026-10-14|prev_day_low|30591.25|08:36",
            "event_id": "event-asia",
            "chart_path": "chart-asia.svg",
            "event_time_context_status": "causal_context_and_level_mapping_complete",
            "sweep_level_matches_prior_context": True,
            "target_level_matches_prior_context": True,
            "tf_15m_bucket_end": "2026-10-14T08:30:00-04:00",
        },
    ])
    template = pd.DataFrame([
        {"event_id": "event-5m", "candidate_timestamp": "2026-09-25T10:05:00-04:00",
         "chart_path": "old-5m.svg", "status": "created", "manual_review_required": True,
         "daily_bias": None, "review_status": None},
        {"event_id": "event-15m", "candidate_timestamp": "2026-09-25T10:15:00-04:00",
         "chart_path": "old-15m.svg", "status": "created", "manual_review_required": True,
         "daily_bias": None, "review_status": None},
        {"event_id": "event-asia", "candidate_timestamp": "2026-10-14T08:47:00-04:00",
         "chart_path": "old-asia.svg", "status": "created", "manual_review_required": True,
         "daily_bias": None, "review_status": None},
    ])
    return chronology, context, template


class ManualPacketTests(unittest.TestCase):
    def test_deduplicates_alternative_timeframes_into_one_event(self):
        chronology, context, template = inputs()
        packet = build_packet(chronology, context, template)
        self.assertEqual(len(packet), 2)
        row = packet[packet["sweep_group_id"].str.startswith("2026-09-25")].iloc[0]
        self.assertEqual(row["event_id"], "event-5m")
        self.assertEqual(row["alternative_ifvg_timeframes_minutes"], "5;15")
        self.assertIn("event-15m", row["source_event_ids"])

    def test_uses_context_chart_path_and_preserves_manual_blanks(self):
        chronology, context, template = inputs()
        packet = build_packet(chronology, context, template)
        row = packet[packet["event_id"] == "event-5m"].iloc[0]
        self.assertEqual(row["chart_path"], "chart-5m.svg")
        self.assertTrue(pd.isna(row["daily_bias"]))
        self.assertTrue(pd.isna(row["review_status"]))
        self.assertTrue(row["manual_review_required"])

    def test_source_video_match_is_explicit_and_not_inferred(self):
        chronology, context, template = inputs()
        packet = build_packet(chronology, context, template)
        self.assertTrue(packet["source_video_match_status"].eq(
            "not_matched_in_reviewed_definitive_2026_video"
        ).all())
        self.assertTrue(packet["evidence_quality"].str.contains(
            "not source-video matched"
        ).all())
        self.assertTrue(packet["source_video_timestamp"].isna().all())
        self.assertTrue(packet["source_video_match_note"].str.contains(
            "none of these six independent sample events"
        ).all())
        self.assertTrue(packet["ifvg_detector_source_version"].eq(
            "Fede Bootcamp Day 28 / historical 2025"
        ).all())
        self.assertFalse(packet["ifvg_rule_confirmed_for_definitive_2026"].any())
        self.assertTrue(packet["ifvg_rule_status_for_definitive_2026"].eq(
            "unresolved_body_vs_wick"
        ).all())
        self.assertTrue(packet["ifvg_rule_source_note"].str.contains(
            "does not specify body-close versus wick-only"
        ).all())

    def test_review_order_prioritizes_same_bar_before_cross_window(self):
        chronology, context, template = inputs()
        packet = build_packet(chronology, context, template)
        self.assertEqual(packet.iloc[0]["event_id"], "event-asia")
        self.assertEqual(packet.iloc[0]["review_rank"], 1)
        self.assertEqual(packet.iloc[1]["review_rank"], 3)

    def test_context_event_id_must_match_primary_chart_event(self):
        chronology, context, template = inputs()
        context.loc[context["event_id"] == "event-5m", "event_id"] = "event-15m"
        with self.assertRaisesRegex(ValueError, "context event_id does not match primary"):
            build_packet(chronology, context, template)

    def test_alternative_timeframes_must_share_direction_and_window(self):
        chronology, context, template = inputs()
        chronology.loc[chronology["event_id"] == "event-15m", "candidate_trade_direction"] = "long"
        with self.assertRaisesRegex(ValueError, "inconsistent candidate_trade_direction"):
            build_packet(chronology, context, template)

    def test_missing_context_fails_closed(self):
        chronology, context, template = inputs()
        context = context[context["event_id"] != "event-5m"]
        with self.assertRaisesRegex(ValueError, "exactly one event-time context"):
            build_packet(chronology, context, template)

    def test_missing_primary_template_fails_closed(self):
        chronology, context, template = inputs()
        template = template[template["event_id"] != "event-5m"]
        with self.assertRaisesRegex(ValueError, "exactly one manual template"):
            build_packet(chronology, context, template)


if __name__ == "__main__":
    unittest.main()
