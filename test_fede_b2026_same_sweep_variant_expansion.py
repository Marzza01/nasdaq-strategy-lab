import unittest

from fede_b2026_same_sweep_variant_expansion import build_report
from fede_b2026_manual_adjudication_packet import MANUAL_DECISION_FIELDS


class SameSweepVariantExpansionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_report()

    def test_eleven_variants_reconcile_to_six_unique_liquidity_events(self):
        s = self.report["summary"]
        self.assertEqual(s["source_candidate_inventory_rows"], 41)
        self.assertEqual(s["selected_same_sweep_variant_rows"], 11)
        self.assertEqual(s["unique_sweep_groups"], 6)
        self.assertEqual(s["manual_packet_unique_events"], 6)
        self.assertEqual(s["manual_packet_variant_ids"], 11)
        self.assertEqual(s["unselected_same_sweep_variants"], 0)

    def test_september_25_one_minute_variant_becomes_earliest_primary(self):
        chronology = self.report["chronology"]
        group = chronology[
            chronology["trading_date"].astype(str).eq("2026-09-25")
            & chronology["level_name"].astype(str).eq("prev_day_high")
        ].sort_values("ifvg_available_at_et")
        self.assertEqual(
            group["event_id"].tolist(),
            [
                "2026-09-25|ny_am_0930_1100|prev_day_high|1m|930",
                "2026-09-25|ny_am_0930_1100|prev_day_high|5m|192",
                "2026-09-25|ny_am_0930_1100|prev_day_high|15m|64",
            ],
        )
        packet_row = self.report["packet"][
            self.report["packet"]["trading_date"].astype(str).eq("2026-09-25")
        ].iloc[0]
        self.assertEqual(packet_row["event_id"], group.iloc[0]["event_id"])
        self.assertEqual(packet_row["alternative_ifvg_timeframes_minutes"], "1;5;15")

    def test_september_25_one_minute_fvg_age_is_recorded_not_used_as_veto(self):
        row = self.report["chronology"][
            self.report["chronology"]["event_id"].astype(str).eq(
                "2026-09-25|ny_am_0930_1100|prev_day_high|1m|930"
            )
        ].iloc[0]
        self.assertEqual(row["fvg_created_bar_start_et"], "2026-09-25T01:31:00-04:00")
        self.assertEqual(row["fvg_created_available_at_et"], "2026-09-25T01:32:00-04:00")
        self.assertEqual(row["penetration_available_at_et"], "2026-09-25T01:32:00-04:00")
        self.assertEqual(row["reclaim_available_at_et"], "2026-09-25T09:30:00-04:00")
        self.assertEqual(row["ifvg_available_at_et"], "2026-09-25T09:31:00-04:00")
        self.assertEqual(row["fvg_age_minutes_from_bar_start"], 479.0)
        self.assertEqual(row["fvg_age_minutes_at_reclaim"], 478.0)
        self.assertEqual(row["penetration_to_reclaim_minutes"], 478.0)
        self.assertEqual(row["reclaim_to_ifvg_minutes"], 1.0)
        self.assertEqual(row["chronology_class"], "cross_window_or_outside_penetration")
        self.assertFalse(bool(row["same_window_sequence"]))

    def test_september_25_penetration_and_entry_htf_snapshots_are_causal(self):
        row = self.report["context"][
            self.report["context"]["event_id"].astype(str).eq(
                "2026-09-25|ny_am_0930_1100|prev_day_high|1m|930"
            )
        ].iloc[0]
        self.assertEqual(row["tf_15m_bucket_end"], "2026-09-25T01:30:00-04:00")
        self.assertEqual(row["tf_60m_bucket_end"], "2026-09-25T01:00:00-04:00")
        self.assertEqual(row["tf_240m_bucket_end"], "2026-09-24T22:00:00-04:00")
        self.assertEqual(row["tf_15m_entry_bucket_end"], "2026-09-25T09:30:00-04:00")
        self.assertEqual(row["tf_60m_entry_bucket_end"], "2026-09-25T09:00:00-04:00")
        self.assertEqual(row["tf_240m_entry_bucket_end"], "2026-09-25T06:00:00-04:00")
        self.assertTrue(row["all_selected_bars_precede_event"])
        self.assertTrue(row["all_entry_time_bars_precede_ifvg"])
        self.assertEqual(row["event_time_context_status"], "causal_context_and_level_mapping_complete")

    def test_august_7_five_and_fifteen_minute_ifvgs_are_an_explicit_tie(self):
        row = self.report["packet"][
            self.report["packet"]["trading_date"].astype(str).eq("2026-08-07")
        ].iloc[0]
        self.assertEqual(int(row["earliest_ifvg_tie_count"]), 2)
        self.assertEqual(
            row["earliest_ifvg_tie_event_ids"],
            "2026-08-07|ny_am_0930_1100|prev_day_high|5m|191;"
            "2026-08-07|ny_am_0930_1100|prev_day_high|15m|63",
        )
        self.assertTrue(bool(row["primary_event_is_tie_representative_only"]))
        self.assertIn("tie", row["primary_selection_basis"])

    def test_july_31_one_minute_candidate_remains_later_same_sweep_variant(self):
        group = self.report["chronology"][
            self.report["chronology"]["trading_date"].astype(str).eq("2026-07-31")
        ].sort_values("ifvg_available_at_et")
        self.assertEqual(
            group["ifvg_available_at_et"].tolist(),
            ["2026-07-31T10:30:00-04:00", "2026-07-31T10:36:00-04:00"],
        )
        self.assertEqual(group.iloc[0]["ifvg_timeframe_minutes"], 5)
        self.assertEqual(group.iloc[1]["ifvg_timeframe_minutes"], 1)

    def test_all_eleven_chart_panels_match_complete_source_bars(self):
        index = self.report["chart_index"]
        self.assertEqual(len(index), 11)
        self.assertTrue(index["chart_exists"].all())
        self.assertTrue(index["panel_counts_match_source"].all())
        self.assertTrue(index["all_panel_bars_pre_ifvg"].all())
        self.assertTrue(index["chart_sha256"].astype(str).str.len().eq(64).all())
        self.assertEqual(int(index["manually_inspected_this_run"].sum()), 11)

    def test_all_eleven_reconstructed_charts_have_manual_visual_inspection_notes(self):
        index = self.report["chart_index"]
        self.assertEqual(len(index), 11)
        self.assertTrue(index["manually_inspected_this_run"].all())
        self.assertTrue(index["visual_inspection_note"].fillna("").astype(str).str.strip().ne("").all())
        self.assertTrue(index["visual_inspection_basis"].astype(str).str.contains(
            "not original Fede source video"
        ).all())
        self.assertFalse(index["source_video_matched"].any())
        self.assertEqual(self.report["summary"]["charts_with_written_visual_notes"], 11)
        self.assertEqual(self.report["summary"]["charts_source_video_matched"], 0)

    def test_june_third_single_weekly_candle_does_not_support_weekly_bias(self):
        row = self.report["chart_index"][
            self.report["chart_index"]["trading_date"].astype(str).eq("2026-06-03")
        ].iloc[0]
        self.assertEqual(row["panel_counts"]["weekly"], 1)
        self.assertIn("una sola vela completa", row["visual_inspection_note"])

    def test_six_sample_events_are_not_misattributed_to_the_fede_source_video(self):
        packet = self.report["packet"]
        self.assertEqual(len(packet), 6)
        self.assertTrue(packet["source_video_match_status"].eq(
            "not_matched_in_reviewed_definitive_2026_video"
        ).all())
        self.assertTrue(packet["source_video_timestamp"].isna().all())
        self.assertTrue(packet["evidence_quality"].str.contains(
            "not source-video matched"
        ).all())
        self.assertEqual(self.report["summary"]["source_video_matched_events"], 0)
        self.assertEqual(self.report["summary"]["source_video_unmatched_events"], 6)

    def test_day28_body_close_proxy_is_not_claimed_as_definitive_2026_rule(self):
        summary = self.report["summary"]
        self.assertEqual(
            summary["ifvg_detector_source_version"],
            "Fede Bootcamp Day 28 / historical 2025",
        )
        self.assertFalse(summary["ifvg_rule_confirmed_for_definitive_2026"])
        self.assertEqual(
            summary["ifvg_rule_status_for_definitive_2026"],
            "unresolved_body_vs_wick",
        )
        packet = self.report["packet"]
        self.assertFalse(packet["ifvg_rule_confirmed_for_definitive_2026"].any())

    def test_manual_adjudications_remain_blank_and_trading_disabled(self):
        packet = self.report["packet"]
        populated = int(
            packet[MANUAL_DECISION_FIELDS].fillna("").astype(str).apply(
                lambda col: col.str.strip().ne("")
            ).sum().sum()
        )
        self.assertEqual(populated, 0)
        self.assertEqual(self.report["summary"]["manual_adjudications_completed"], 0)
        self.assertEqual(self.report["summary"]["trade_signals"], 0)
        self.assertEqual(self.report["summary"]["backtest_trades"], 0)
        self.assertFalse(self.report["summary"]["live_trading_authorized"])


if __name__ == "__main__":
    unittest.main()
