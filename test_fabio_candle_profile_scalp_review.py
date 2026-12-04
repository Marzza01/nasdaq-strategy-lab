import unittest
import pandas as pd
from fabio_candle_profile_scalp_review import audit

class FabioCandleProfileScalpReviewTests(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame({
            "date": ["2026-11-09"] * 5,
            "bucket": pd.date_range("2026-11-09 09:30", periods=5, freq="min", tz="America/New_York"),
            "open": [100, 100, 99, 100, 101], "high": [103, 103, 103, 103, 103],
            "low": [97, 97, 97, 97, 97], "close": [100, 100.5, 98.5, 101, 100.5],
            "delta": [0, 4, 5, 6, -2], "poc": [100, 99.75, 99.5, 100, 99.75],
            "val": [99, 98.75, 98.5, 99, 98.75], "vah": [101, 100.75, 100.5, 101, 100.75],
            "available_at": pd.date_range("2026-11-09 09:31", periods=5, freq="min", tz="America/New_York"),
            "complete_minute_coverage": [True] * 5,
        })

    def test_green_candle_against_lower_value_is_explicit_skip(self):
        out, summary = audit(self.fixture(), 1)
        row = out.iloc[1]
        self.assertEqual(row.area_state, "down")
        self.assertEqual(row.candle_direction, 1)
        self.assertEqual(row.source_alignment_state, "skip_value_candle_conflict")
        self.assertFalse(row.candidate_for_manual_review)
        self.assertEqual(summary["value_candle_conflict_skip"], 1)

    def test_red_candle_with_lower_value_and_aligned_delta_is_manual_review_candidate(self):
        frame = self.fixture()
        frame.loc[2, "delta"] = -5
        out, summary = audit(frame, 1)
        row = out.iloc[2]
        self.assertEqual(row.source_alignment_state, "value_candle_delta_aligned_manual_review")
        self.assertTrue(row.candidate_for_manual_review)
        self.assertEqual(row.delta_context, "aligned")
        self.assertTrue(row.strict_area_candle_delta_alignment)
        self.assertGreaterEqual(summary["manual_review_candidates_three_way"], 1)

    def test_delta_conflict_after_value_candle_alignment_is_skipped(self):
        out, summary = audit(self.fixture(), 1)
        row = out.iloc[2]
        self.assertEqual(row.source_alignment_state, "skip_delta_value_conflict")
        self.assertTrue(row.value_candle_aligned)
        self.assertFalse(row.candidate_for_manual_review)
        self.assertEqual(row.delta_context, "opposed")
        self.assertEqual(summary["delta_conflict_after_value_candle_alignment"], 1)

    def test_delta_neutral_does_not_pass_three_way_alignment(self):
        frame = self.fixture()
        frame.loc[2, "delta"] = 0
        out, _ = audit(frame, 1)
        self.assertEqual(out.iloc[2].source_alignment_state, "delta_neutral_manual_review_required")
        self.assertFalse(out.iloc[2].candidate_for_manual_review)

    def test_mixed_value_area_migration_is_not_classified_directionally(self):
        frame = self.fixture()
        frame.loc[1, "val"] = 98.5
        frame.loc[1, "vah"] = 101.25
        out, _ = audit(frame, 1)
        self.assertEqual(out.iloc[1].area_state, "mixed")
        self.assertEqual(out.iloc[1].source_alignment_state, "mixed_value_area_migration")
        self.assertFalse(out.iloc[1].candidate_for_manual_review)

    def test_green_candle_with_higher_value_is_manual_review_candidate(self):
        out, _ = audit(self.fixture(), 1)
        row = out.iloc[3]
        self.assertEqual(row.area_state, "up")
        self.assertEqual(row.candle_direction, 1)
        self.assertTrue(row.candidate_for_manual_review)
        self.assertEqual(row.source_alignment_state, "value_candle_delta_aligned_manual_review")

    def test_flat_candle_is_not_directional_candidate(self):
        frame = self.fixture()
        frame.loc[1, ["open", "close"]] = [100, 100]
        frame.loc[1, ["high", "low"]] = [103, 97]
        out, _ = audit(frame, 1)
        self.assertEqual(out.iloc[1].source_alignment_state, "neutral_candle")
        self.assertFalse(out.iloc[1].candidate_for_manual_review)

    def test_cross_session_pair_is_not_compared(self):
        frame = self.fixture().iloc[:3].copy()
        frame.loc[2, "date"] = "2026-11-10"
        frame.loc[2, "bucket"] = pd.Timestamp("2026-11-10 09:30", tz="America/New_York")
        frame.loc[2, "available_at"] = pd.Timestamp("2026-11-10 09:31", tz="America/New_York")
        out, summary = audit(frame, 1)
        self.assertEqual(out.iloc[2].pair_status, "cross_session_boundary")
        self.assertEqual(summary["excluded_cross_session_pairs"], 1)
        self.assertFalse(out.iloc[2].candidate_for_manual_review)

    def test_timestamp_gap_is_not_bridged(self):
        frame = self.fixture()
        frame.loc[2, "bucket"] = pd.Timestamp("2026-11-09 09:33", tz="America/New_York")
        frame.loc[2, "available_at"] = pd.Timestamp("2026-11-09 09:34", tz="America/New_York")
        frame.loc[3, "bucket"] = pd.Timestamp("2026-11-09 09:34", tz="America/New_York")
        frame.loc[3, "available_at"] = pd.Timestamp("2026-11-09 09:35", tz="America/New_York")
        frame.loc[4, "bucket"] = pd.Timestamp("2026-11-09 09:35", tz="America/New_York")
        frame.loc[4, "available_at"] = pd.Timestamp("2026-11-09 09:36", tz="America/New_York")
        out, summary = audit(frame, 1)
        self.assertEqual(out.iloc[2].pair_status, "timestamp_gap")
        self.assertEqual(summary["excluded_timestamp_gap_pairs"], 1)

    def test_incomplete_candle_pair_is_excluded(self):
        frame = self.fixture()
        frame.loc[1, "complete_minute_coverage"] = False
        out, summary = audit(frame, 1)
        self.assertEqual(out.iloc[1].pair_status, "incomplete_minute_coverage")
        self.assertEqual(summary["excluded_incomplete_pairs"], 2)

    def test_unordered_input_is_rejected(self):
        frame = self.fixture().iloc[[0, 2, 1, 3, 4]].reset_index(drop=True)
        with self.assertRaisesRegex(ValueError, "ordered unique candle buckets"):
            audit(frame, 1)

    def test_prefix_invariance(self):
        frame = self.fixture()
        short, _ = audit(frame.iloc[:4], 1)
        full, _ = audit(frame, 1)
        pd.testing.assert_frame_equal(short, full.iloc[:4].reset_index(drop=True))

    def test_availability_and_profile_geometry_are_validated(self):
        frame = self.fixture()
        frame.loc[1, "available_at"] += pd.Timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError, "available_at must equal"):
            audit(frame, 1)
        frame = self.fixture()
        frame.loc[1, "val"] = 102
        with self.assertRaisesRegex(ValueError, "invalid OHLC or candle-profile geometry"):
            audit(frame, 1)

    def test_rejects_es_transfer_and_unsupported_timeframe(self):
        with self.assertRaisesRegex(ValueError, "NQ-specific"):
            audit(self.fixture(), 1, instrument="ESZ6")
        with self.assertRaisesRegex(ValueError, "timeframe must be 1 or 5"):
            audit(self.fixture(), 3)

if __name__ == "__main__":
    unittest.main()

