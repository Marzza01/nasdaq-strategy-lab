import unittest

import pandas as pd

from fede_daily_bias_review import (
    ANNOTATION_FIELDS,
    build_daily_bias_review_manifest,
    summarize_daily_bias_manifest,
    validate_daily_bias_review,
)


def sample_inputs():
    daily = pd.DataFrame([
        {
            "trading_date": "2026-11-02",
            "prev_day_open": 100.0,
            "prev_day_close_position": 0.8,
            "prev_day_direction": 1,
            "prev_week_open": 95.0,
            "prev_week_direction": 1,
        }
    ])
    rows = []
    for window, cutoff, m15, m60, m240 in [
        ("asia_0800_0930", "2026-11-02T08:00:00-05:00",
         "2026-11-02T08:00:00-05:00", "2026-11-02T08:00:00-05:00", "2026-11-02T06:00:00-05:00"),
        ("ny_am_0930_1100", "2026-11-02T09:30:00-05:00",
         "2026-11-02T09:30:00-05:00", "2026-11-02T09:00:00-05:00", "2026-11-02T06:00:00-05:00"),
    ]:
        row = {
            "trading_date": "2026-11-02",
            "window": window,
            "context_available_at": cutoff,
            "prev_day_high": 106.0,
            "prev_day_low": 96.0,
            "prev_day_close": 104.0,
            "prev_day_complete": True,
            "prev_week_high": 110.0,
            "prev_week_low": 90.0,
            "prev_week_close": 105.0,
            "prev_week_complete": True,
        }
        for tf, end in ((15, m15), (60, m60), (240, m240)):
            row.update({
                f"last_{tf}m_bucket_end": end,
                f"last_{tf}m_open": 100.0,
                f"last_{tf}m_high": 105.0,
                f"last_{tf}m_low": 99.0,
                f"last_{tf}m_close": 104.0,
            })
        rows.append(row)
    return daily, pd.DataFrame(rows)


def valid_review(**overrides):
    record = {
        "prewindow_context_status": "complete",
        "weekly_context_annotation": "bearish",
        "daily_structure_annotation": "bullish",
        "h4_structure_annotation": "bullish",
        "h1_structure_annotation": "bullish",
        "htf_clarity_annotation": "clear",
        "liquidity_side_annotation": "buy_side",
        "liquidity_level_annotation": "PDH 106.0; external swing high",
        "poi_type_annotation": "FVG",
        "poi_reaction_annotation": "bullish",
        "order_flow_annotation": "bullish",
        "daily_bias_annotation": "bullish",
        "bias_rationale": "Daily and 4H structure align; reaction and order flow support the selected direction.",
        "source_timestamp": "Day 22 10:00-16:00; chart review 2026-11-02 09:30 ET",
        "reviewer_confidence": "high",
    }
    record.update(overrides)
    return record


class DailyBiasManifestTests(unittest.TestCase):
    def test_builds_two_blank_causal_rows_and_never_labels_bias(self):
        daily, snapshots = sample_inputs()
        manifest = build_daily_bias_review_manifest(daily, snapshots)
        self.assertEqual(len(manifest), 2)
        self.assertEqual(set(manifest["prewindow_context_status"]), {"complete"})
        self.assertTrue((manifest["bias_label_status"] == "not_classified").all())
        for field in ANNOTATION_FIELDS:
            self.assertTrue((manifest[field] == "").all())
        self.assertEqual(set(manifest["prev_day_candle_direction_ohlc_only"]), {"bullish"})
        self.assertEqual(set(manifest["prev_week_candle_direction_ohlc_only"]), {"bullish"})
        self.assertEqual(set(manifest["last_240m_candle_direction_ohlc_only"]), {"bullish"})
        self.assertAlmostEqual(manifest.iloc[0]["last_240m_close_position_ohlc_only"], 5 / 6)

    def test_missing_previous_week_is_reported_not_backfilled(self):
        daily, snapshots = sample_inputs()
        snapshots.loc[0, "prev_week_complete"] = False
        manifest = build_daily_bias_review_manifest(daily, snapshots)
        row = manifest.loc[manifest["window"] == "asia_0800_0930"].iloc[0]
        self.assertEqual(row["prewindow_context_status"], "incomplete")
        self.assertIn("prev_week_complete", row["prewindow_context_missing_fields"])

    def test_false_text_does_not_certify_context(self):
        daily, snapshots = sample_inputs()
        snapshots["prev_week_complete"] = snapshots["prev_week_complete"].astype(object)
        snapshots.loc[0,"prev_week_complete"] = "False"
        result = build_daily_bias_review_manifest(daily,snapshots).iloc[0]
        self.assertEqual(result["prewindow_context_status"],"incomplete")

    def test_missing_htf_price_is_incomplete(self):
        daily,snapshots=sample_inputs()
        snapshots.loc[0,"last_60m_high"]=float("nan")
        result=build_daily_bias_review_manifest(daily,snapshots).iloc[0]
        self.assertEqual(result["prewindow_context_status"],"incomplete")
        self.assertIn("last_60m_context",result["prewindow_context_missing_fields"])

    def test_inconsistent_prior_range_is_incomplete(self):
        daily,snapshots=sample_inputs()
        snapshots.loc[0,"prev_day_high"]=99
        result=build_daily_bias_review_manifest(daily,snapshots).iloc[0]
        self.assertEqual(result["prewindow_context_status"],"incomplete")

    def test_rejects_missing_strategy_window(self):
        for missing in (None, float("nan"), pd.NA, pd.NaT):
            for row in (0, 1):
                with self.subTest(missing=repr(missing), row=row):
                    daily, snapshots = sample_inputs()
                    snapshots.loc[row, "window"] = missing
                    with self.assertRaisesRegex(ValueError, "strategy window cannot be missing"):
                        build_daily_bias_review_manifest(daily, snapshots)

    def test_rejects_duplicate_date_window(self):
        daily, snapshots = sample_inputs()
        duplicate = pd.concat([snapshots, snapshots.iloc[[0]]], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "duplicate trading_date/window"):
            build_daily_bias_review_manifest(daily, duplicate)

    def test_rejects_naive_cutoff(self):
        daily, snapshots = sample_inputs()
        snapshots.loc[0, "context_available_at"] = "2026-11-02 08:00:00"
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            build_daily_bias_review_manifest(daily, snapshots)

    def test_rejects_naive_htf_timestamp(self):
        daily, snapshots = sample_inputs()
        snapshots.loc[0, "last_15m_bucket_end"] = "2026-11-02 08:00:00"
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            build_daily_bias_review_manifest(daily, snapshots)

    def test_rejects_future_htf_snapshot(self):
        daily, snapshots = sample_inputs()
        snapshots.loc[0, "last_15m_bucket_end"] = "2026-11-02T08:01:00-05:00"
        with self.assertRaisesRegex(ValueError, "future HTF data leakage"):
            build_daily_bias_review_manifest(daily, snapshots)

    def test_summary_explicitly_reports_zero_bias_labels_and_signals(self):
        daily, snapshots = sample_inputs()
        manifest = build_daily_bias_review_manifest(daily, snapshots)
        summary = summarize_daily_bias_manifest(manifest)
        self.assertEqual(summary["rows"], 2)
        self.assertEqual(summary["automatic_bias_labels"], 0)
        self.assertEqual(summary["trade_signals"], 0)
        self.assertEqual(summary["backtest_trades"], 0)
        self.assertEqual(summary["bias_annotations_completed"], 0)


class DailyBiasAdjudicationTests(unittest.TestCase):
    def test_blank_review_requires_manual_evidence(self):
        result = validate_daily_bias_review({})
        self.assertEqual(result["status"], "needs_manual_evidence")
        self.assertFalse(result["eligible_for_trade_signal"])
        self.assertFalse(result["backtest_eligible"])

    def test_pdcc_or_candle_direction_alone_cannot_pass(self):
        record = {"daily_bias_annotation": "bullish"}
        result = validate_daily_bias_review(record)
        self.assertEqual(result["status"], "needs_manual_evidence")
        self.assertIn("h4_structure_annotation", result["blockers"])

    def test_clear_aligned_review_is_ready_only_for_candidate_review(self):
        result = validate_daily_bias_review(valid_review())
        self.assertEqual(result["status"], "ready_for_candidate_review")
        self.assertTrue(result["eligible_for_candidate_review"])
        self.assertFalse(result["eligible_for_trade_signal"])
        self.assertFalse(result["backtest_eligible"])

    def test_complete_annotations_cannot_bypass_missing_context(self):
        for status in ("incomplete","",None,"unknown"):
            result=validate_daily_bias_review(valid_review(prewindow_context_status=status))
            self.assertFalse(result["eligible_for_candidate_review"])
            self.assertEqual(result["status"],"blocked_prewindow_context_incomplete_or_unverified")

    def test_weekly_conflict_is_warning_not_automatic_veto(self):
        result = validate_daily_bias_review(valid_review(weekly_context_annotation="bearish"))
        self.assertEqual(result["status"], "ready_for_candidate_review")
        self.assertTrue(any("Weekly context conflicts" in item for item in result["warnings"]))

    def test_unclear_higher_timeframe_blocks_review(self):
        result = validate_daily_bias_review(valid_review(htf_clarity_annotation="mixed"))
        self.assertEqual(result["status"], "blocked_higher_timeframe_unclear")

    def test_daily_or_h4_h1_structure_conflict_blocks_review(self):
        for field in ("daily_structure_annotation", "h4_structure_annotation", "h1_structure_annotation"):
            with self.subTest(field=field):
                result = validate_daily_bias_review(valid_review(**{field: "bearish"}))
                self.assertEqual(result["status"], "directional_conflict")
                self.assertIn(field, result["blockers"])

    def test_poi_reaction_and_order_flow_must_support_reviewed_direction(self):
        for field in ("poi_reaction_annotation", "order_flow_annotation"):
            with self.subTest(field=field):
                result = validate_daily_bias_review(valid_review(**{field: "bearish"}))
                self.assertEqual(result["status"], "directional_conflict")
                self.assertIn(field, result["blockers"])

    def test_neutral_or_unclear_bias_never_passes(self):
        for bias in ("neutral", "unclear"):
            with self.subTest(bias=bias):
                result = validate_daily_bias_review(valid_review(daily_bias_annotation=bias))
                self.assertEqual(result["status"], "no_directional_bias")
                self.assertFalse(result["eligible_for_candidate_review"])

    def test_low_confidence_requires_second_review(self):
        result = validate_daily_bias_review(valid_review(reviewer_confidence="low"))
        self.assertEqual(result["status"], "needs_second_review")

    def test_unclear_liquidity_or_poi_does_not_pass(self):
        result = validate_daily_bias_review(valid_review(liquidity_side_annotation="unclear"))
        self.assertEqual(result["status"], "needs_liquidity_evidence")
        result = validate_daily_bias_review(valid_review(poi_type_annotation="unclear"))
        self.assertEqual(result["status"], "needs_poi_evidence")


if __name__ == "__main__":
    unittest.main()
