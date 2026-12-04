import unittest

import pandas as pd

from fede_b2026_ob_breaker_lifecycle_audit import (
    build_audit,
    classify_zone_lifecycle,
    write_report,
    SUMMARY_MD,
)


class ZoneLifecycleClassificationTests(unittest.TestCase):
    def test_untouched_zone_is_not_invalidated(self):
        self.assertEqual(
            classify_zone_lifecycle({
                "first_touch_available": None,
                "first_strict_opposite_close_available": None,
                "first_later_overlap_available": None,
            }),
            "untouched_through_decision",
        )

    def test_touch_without_strict_opposite_close_is_distinct(self):
        self.assertEqual(
            classify_zone_lifecycle({
                "first_touch_available": "2026-10-07T10:26:00-04:00",
                "first_strict_opposite_close_available": None,
                "first_later_overlap_available": None,
            }),
            "touched_no_strict_opposite_close",
        )

    def test_close_then_later_overlap_is_only_a_geometric_observation(self):
        self.assertEqual(
            classify_zone_lifecycle({
                "first_touch_available": "2026-10-07T10:26:00-04:00",
                "first_strict_opposite_close_available": "2026-10-07T10:27:00-04:00",
                "first_later_overlap_available": "2026-10-07T10:28:00-04:00",
            }),
            "strict_opposite_close_then_later_overlap",
        )

    def test_same_bar_overlap_is_not_called_a_retest(self):
        self.assertEqual(
            classify_zone_lifecycle({
                "first_touch_available": "2026-10-07T10:26:00-04:00",
                "first_strict_opposite_close_available": "2026-10-07T10:27:00-04:00",
                "first_later_overlap_available": "2026-10-07T10:27:00-04:00",
            }),
            "same_bar_overlap_ambiguous",
        )

    def test_close_without_later_overlap_is_separate(self):
        self.assertEqual(
            classify_zone_lifecycle({
                "first_touch_available": "2026-10-07T10:26:00-04:00",
                "first_strict_opposite_close_available": "2026-10-07T10:27:00-04:00",
                "first_later_overlap_available": None,
            }),
            "strict_opposite_close_no_later_overlap",
        )


class SourceLifecycleInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.zones, cls.anchors, cls.summary = build_audit()

    def test_six_primary_sweeps_are_not_inflated_by_alternative_variant(self):
        self.assertEqual(self.summary["unique_sweep_groups"], 6)
        self.assertEqual(self.summary["primary_event_variants"], 6)
        self.assertEqual(self.summary["unique_event_variants"], 7)
        self.assertEqual(self.summary["primary_zone_geometry_rows"], 36)
        self.assertEqual(self.summary["alternative_zone_geometry_rows"], 6)
        self.assertEqual(len(self.zones), 42)

    def test_primary_zone_lifecycle_counts_are_reproducible(self):
        self.assertEqual(
            self.summary["primary_zone_lifecycle_counts"],
            {
                "strict_opposite_close_then_later_overlap": 24,
                "touched_no_strict_opposite_close": 9,
                "untouched_through_decision": 3,
            },
        )

    def test_anchor_alternatives_are_kept_separate(self):
        self.assertEqual(len(self.anchors), 56)
        self.assertEqual(self.summary["primary_anchor_variant_rows"], 48)
        self.assertEqual(
            self.summary["primary_anchor_status_counts"],
            {
                "level_unavailable": 1,
                "no_postfreeze_close_beyond_by_decision": 22,
                "postfreeze_close_beyond": 25,
            },
        )
        missing = self.anchors.loc[self.anchors.anchor_status.eq("level_unavailable")]
        self.assertEqual(len(missing), 1)
        self.assertTrue(missing.anchor_level.isna().all())

    def test_lifecycle_timestamps_are_causal_and_ordered(self):
        for row in self.zones.itertuples():
            available = pd.Timestamp(row.candidate_available_et)
            decision = pd.Timestamp(row.decision_et)
            invalid = (
                pd.Timestamp(row.first_strict_opposite_close_available_et)
                if pd.notna(row.first_strict_opposite_close_available_et) else None
            )
            retest = (
                pd.Timestamp(row.first_later_overlap_available_et)
                if pd.notna(row.first_later_overlap_available_et) else None
            )
            if invalid is not None:
                self.assertGreaterEqual(invalid, available)
                self.assertLessEqual(invalid, decision)
            if retest is not None:
                self.assertGreaterEqual(retest, available)
                self.assertLessEqual(retest, decision)
                self.assertIsNotNone(invalid)
                self.assertGreaterEqual(retest, invalid)

    def test_no_ob_breaker_or_trade_labels_are_generated(self):
        write_report()
        report=SUMMARY_MD.read_text(encoding="utf-8")
        self.assertIn("New primary-caption evidence (Days 18, 31, 38 and 44",report)
        self.assertIn("cross-source keyword audit of all 50",report)
        self.assertIn("Days 31, 38, 44",report)
        self.assertIn("The Day 34 captions",report)
        self.assertEqual(self.summary["source_caption_scan"]["bootcamp_caption_sources_scanned"],50)
        self.assertEqual(self.summary["source_caption_scan"]["total_caption_cues"],65814)
        self.assertEqual(self.summary["source_caption_scan"]["breaker_keyword_cue_hits"],15)
        self.assertEqual(self.summary["source_caption_scan"]["lessons_with_hits"],[31,38,44])
        self.assertIn("Additional IFVG and current-strategy source cross-check",report)
        self.assertIn("Formation, invalidation, retest and expiry remain PENDING",report)
        self.assertEqual(self.summary["source_ob_adjudications"], 0)
        self.assertEqual(self.summary["source_breaker_adjudications"], 0)
        self.assertEqual(self.summary["source_cisd_anchor_adjudications"], 0)
        self.assertEqual(self.summary["trade_signals"], 0)
        self.assertEqual(self.summary["backtest_trades"], 0)
        self.assertEqual(self.summary["live_orders"], 0)
        self.assertTrue(self.zones.source_ob_adjudication.isna().all())
        self.assertTrue(self.zones.source_breaker_adjudication.isna().all())
        self.assertTrue((~self.zones.eligible_for_trade_signal).all())


if __name__ == "__main__":
    unittest.main()
