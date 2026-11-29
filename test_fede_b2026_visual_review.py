import unittest
import xml.etree.ElementTree as ET

import pandas as pd

from fede_b2026_visual_review import (
    ANNOTATION_FIELDS,
    build_annotation_template,
    build_htf_context_matrix,
    build_multitimeframe_clusters,
    _daily_weekly_bars_as_of,
    build_event_svg,
    enrich_event_timing,
    load_source_frames,
    select_visual_review_events,
    _htf_bars_as_of,
    EVENTS,
    OUT,
)


class FedeB2026VisualReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = pd.read_parquet(EVENTS)
        _, cls.candidate_frames, cls.htf_frames, cls.daily = load_source_frames()
        cls.enriched = enrich_event_timing(cls.events, cls.candidate_frames)
        cls.selected = select_visual_review_events(cls.enriched)

    def test_all_41_events_have_creation_and_inversion_times(self):
        self.assertEqual(len(self.enriched), 41)
        self.assertTrue(self.enriched["ifvg_created_at"].notna().all())
        self.assertTrue(self.enriched["ifvg_inversion_available_at"].notna().all())
        self.assertTrue((self.enriched["minutes_sweep_to_ifvg_inversion"] > 0).all())

    def test_creation_timing_buckets_reconcile(self):
        counts = self.enriched["ifvg_creation_timing_bucket"].value_counts().to_dict()
        self.assertEqual(counts.get("created_after_sweep"), 16)
        self.assertEqual(counts.get("0_to_15m_before_sweep"), 14)
        self.assertEqual(counts.get("15_to_60m_before_sweep"), 3)
        self.assertEqual(counts.get("over_60m_before_sweep"), 8)
        self.assertEqual(sum(counts.values()), 41)

    def test_visual_review_selection_includes_geometry_and_all_old_ifvgs(self):
        self.assertEqual(len(self.selected), 25)
        expected = self.enriched.loc[
            (self.enriched["visual_review_priority"] != "standard_review")
            | self.enriched["ifvg_created_more_than_60m_before_sweep"]
            | self.enriched["multi_timeframe_sweep_confirmed"],
            "event_id",
        ]
        self.assertEqual(set(self.selected["event_id"]), set(expected))

    def test_multitimeframe_sweep_clusters_reconcile(self):
        clusters = build_multitimeframe_clusters(self.enriched)
        multi = clusters.loc[clusters['multi_timeframe_confirmation']]
        self.assertEqual(len(clusters), 28)
        self.assertEqual(len(multi), 9)
        self.assertEqual(int(multi['ifvg_event_count'].sum()), 22)
        self.assertEqual(multi['timeframe_count'].value_counts().to_dict(), {2: 5, 3: 4})
        self.assertEqual(multi['multi_timeframe_age_profile'].value_counts().to_dict(), {
            'all_created_after_or_within_15m': 4,
            'mixed_fresh_and_old': 2,
            'all_ifvg_older_than_60m': 2,
            'all_created_within_60m': 1,
        })

    def test_all_events_in_multitimeframe_groups_are_selected(self):
        multi_ids = set(self.enriched.loc[self.enriched['multi_timeframe_sweep_confirmed'], 'event_id'])
        selected_ids = set(self.selected['event_id'])
        self.assertTrue(multi_ids.issubset(selected_ids))
        self.assertEqual(len(multi_ids), 22)

    def test_no_maximum_ifvg_age_is_used_as_an_exclusion_rule(self):
        old = self.enriched.loc[self.enriched["ifvg_created_more_than_60m_before_sweep"]]
        selected_ids = set(self.selected["event_id"])
        self.assertEqual(len(old), 8)
        self.assertTrue(set(old["event_id"]).issubset(selected_ids))

    def test_htf_panels_never_use_bars_after_ifvg_availability(self):
        for _, event in self.selected.iterrows():
            as_of = pd.Timestamp(event["ifvg_available_at"])
            for timeframe, count in ((240, 7), (60, 8), (15, 10)):
                bars = _htf_bars_as_of(event, self.htf_frames, timeframe, count)
                self.assertLessEqual(len(bars), count)
                self.assertTrue(all(bar["bucket_end"] <= as_of for bar in bars))

    def test_annotation_template_keeps_all_strategy_labels_blank(self):
        template = build_annotation_template(self.selected)
        self.assertEqual(len(template), 25)
        for field in ANNOTATION_FIELDS:
            self.assertTrue((template[field] == "").all(), field)
        self.assertTrue((template["reviewer"] == "").all())
        self.assertTrue((template["source_video_timestamp"] == "").all())

    def test_all_selected_svg_charts_are_well_formed(self):
        for _, event in self.selected.iterrows():
            svg = build_event_svg(event, self.candidate_frames, self.htf_frames, self.daily)
            root = ET.fromstring(svg)
            self.assertTrue(root.tag.endswith("svg"))
            chart_text = "".join(root.itertext())
            self.assertIn("Daily Bias: SIN ANOTAR", chart_text)
            self.assertIn("Contexto Semanal", chart_text)
            self.assertIn("Contexto Diario", chart_text)

    def test_generated_gallery_contains_every_selected_chart(self):
        gallery = OUT / "index.html"
        self.assertTrue(gallery.is_file())
        html = gallery.read_text(encoding="utf-8")
        self.assertIn("Motivo de revision", html)
        self.assertIn("Confirmaciones IFVG multi-TF", html)
        for _, event in self.selected.iterrows():
            filename = str(event["event_id"]).replace("|", "__").replace(":", "-") + ".svg"
            self.assertTrue((OUT / "charts" / filename).is_file(), filename)
            self.assertIn(filename, html)

    def test_weekly_and_daily_context_panels_are_completed_and_pre_event(self):
        for _, event in self.selected.iterrows():
            context = _daily_weekly_bars_as_of(event, self.daily)
            as_of = pd.Timestamp(event['ifvg_available_at'])
            event_date = pd.Timestamp(str(event['trading_date'])).date()
            self.assertLessEqual(len(context['weekly']), 6)
            self.assertLessEqual(len(context['daily']), 12)
            self.assertTrue(all(bar['bucket_end'] <= as_of for bar in context['weekly'] + context['daily']))
            self.assertTrue(all(bar['bucket_end'].date() < event_date for bar in context['daily']))
            current_week = self.daily.loc[
                self.daily['trading_date'].astype(str) == str(event['trading_date']), 'week_key'
            ].iloc[0]
            self.assertTrue(all(bar['week_key'] < current_week for bar in context['weekly']))

    def test_htf_context_matrix_contains_three_completed_bars_per_timeframe(self):
        matrix = build_htf_context_matrix(self.selected, self.htf_frames, self.daily)
        self.assertEqual(len(matrix), 25)
        for timeframe in ('4h', '1h', '15m'):
            self.assertTrue((matrix[f'{timeframe}_completed_bars_available'] >= 1).all())
            for index in range(1, 4):
                end_col = f'{timeframe}_bar_{index}_end'
                for _, row in matrix.loc[matrix[end_col].notna()].iterrows():
                    self.assertLessEqual(pd.Timestamp(row[end_col]), pd.Timestamp(row['context_as_of_ifvg_available_at']))

    def test_htf_context_matrix_is_descriptive_not_a_bias_classifier(self):
        matrix = build_htf_context_matrix(self.selected, self.htf_frames, self.daily)
        self.assertTrue((matrix['daily_bias_annotation'] == '').all())
        self.assertTrue((matrix['higher_timeframe_clarity_annotation'] == '').all())
        self.assertIn('prev_day_direction_ohlc_only', matrix.columns)
        self.assertIn('4h_latest_direction_ohlc_only', matrix.columns)

    def test_summary_explicitly_reports_no_signals(self):
        import json
        summary = json.loads((OUT / "fede_b2026_visual_review_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["automated_trade_signals"], 0)
        self.assertEqual(summary["daily_bias_annotations"], 0)
        self.assertEqual(summary["htf_future_bars_selected"], 0)
        self.assertEqual(summary["topdown_context_panels"], ["weekly", "daily", "4h", "1h", "15m"])
        self.assertTrue((OUT / "fede_b2026_htf_context_matrix_25.csv").is_file())
        self.assertTrue((OUT / "fede_b2026_multitimeframe_sweep_clusters_28.csv").is_file())


if __name__ == "__main__":
    unittest.main()
