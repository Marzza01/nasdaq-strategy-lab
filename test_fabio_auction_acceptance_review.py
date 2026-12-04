import json
import unittest
import pandas as pd

from fabio_auction_acceptance_review import OUT as REVIEW_CSV, review
from fabio_auction_acceptance_causal_guard import OUT, build_guard
from fabio_executed_footprint import SAMPLE


class FabioAuctionAcceptanceReviewTests(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame({
            "ts": pd.date_range("2026-11-09 14:30", periods=16, freq="min", tz="UTC"),
            "price": [100 + i * 0.25 for i in range(16)],
            "volume": [3] * 16,
            "bid_sz": [1] * 16,
            "ask_sz": [2] * 16,
            "trade_count": [1] * 16,
            "symbol": ["NQZ6"] * 16,
        })

    def test_prefix_invariance(self):
        raw = self.fixture()
        full = review(raw, "2026-11-09T14:45:00Z")
        prefix = review(raw, "2026-11-09T14:40:00Z")
        pd.testing.assert_frame_equal(prefix, full.iloc[:1].reset_index(drop=True))

    def test_volume_and_delta_partitions_reconcile(self):
        rows = review(self.fixture(), "2026-11-09T14:45:00Z")
        self.assertTrue((rows.above_volume + rows.inside_or_at_volume + rows.below_volume == rows.volume).all())
        self.assertTrue((rows.above_delta + rows.inside_or_at_delta + rows.below_delta == rows.delta).all())
        self.assertTrue((pd.to_datetime(rows.reference_available_et) < pd.to_datetime(rows.decision_et)).all())

    def test_future_ticks_do_not_change_cutoff_observations(self):
        raw = self.fixture()
        base = review(raw, "2026-11-09T14:45:00Z")
        future = pd.DataFrame({
            "ts": [pd.Timestamp("2026-11-09 14:46", tz="UTC")],
            "price": [200.0], "volume": [3], "bid_sz": [1], "ask_sz": [2],
            "trade_count": [1], "symbol": ["NQZ6"],
        })
        extended = review(pd.concat([raw, future], ignore_index=True), "2026-11-09T14:45:00Z")
        pd.testing.assert_frame_equal(base, extended)

    def test_manual_acceptance_and_regime_are_not_inferred(self):
        rows = review(self.fixture(), "2026-11-09T14:45:00Z")
        self.assertTrue(rows.acceptance_manual.eq("").all())
        self.assertTrue(rows.regime_manual.eq("").all())
        self.assertFalse(rows.eligible_for_trade_signal.any())

    def test_naive_cutoff_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "aware cutoff"):
            review(self.fixture(), "2026-11-09T14:45:00")

    def test_unsupported_timeframe_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "1m/5m timeframe"):
            review(self.fixture(), "2026-11-09T14:45:00Z", tf=2)

    def test_real_nq_archive_is_reproducible(self):
        raw = pd.read_parquet(SAMPLE / "NQZ6_2026-11-09_ticks.parquet")
        actual = review(raw, "2026-11-09T16:00:00-05:00", tf=5)
        saved = pd.read_csv(REVIEW_CSV, keep_default_na=False)
        self.assertEqual(len(actual), 77)
        pd.testing.assert_frame_equal(actual, saved, check_dtype=False)
        self.assertTrue(actual.acceptance_manual.eq("").all())
        self.assertTrue(actual.regime_manual.eq("").all())
        self.assertFalse(actual.eligible_for_trade_signal.any())

    def test_guard_keeps_acceptance_classifier_disabled(self):
        report = build_guard()
        self.assertEqual(report["status"], "causal_auction_value_observation_only_no_acceptance_classifier")
        self.assertEqual(report["sample"]["rows"], 77)
        self.assertTrue(report["observed"]["volume_partition_reconciles"])
        self.assertTrue(report["observed"]["delta_partition_reconciles"])
        self.assertTrue(report["observed"]["reference_is_prior_completed_profile"])
        self.assertTrue(report["observed"]["manual_acceptance_labels_blank"])
        self.assertFalse(report["implementation_gates"]["acceptance_classifier_enabled"])
        self.assertFalse(report["implementation_gates"]["failed_auction_classifier_enabled"])
        self.assertEqual(report["implementation_gates"]["trade_signals"], 0)

    def test_saved_guard_matches_current_source_observations(self):
        self.assertEqual(json.loads(OUT.read_text(encoding="utf-8")), build_guard())


if __name__ == "__main__":
    unittest.main()
