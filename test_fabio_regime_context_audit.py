import unittest

import pandas as pd

from fabio_regime_context_audit import build_session_metrics, compare_periods


class FabioRegimeContextTests(unittest.TestCase):
    def fixture(self):
        rows = [
            # Earlier session: range 3 points.
            ("2026-01-02T14:30:00Z", "2026-01-02", 100.0, 101.0, 99.0, 100.5, 10),
            ("2026-01-02T14:31:00Z", "2026-01-02", 100.5, 102.0, 100.0, 100.5, 11),
            ("2026-01-02T14:32:00Z", "2026-01-02", 100.5, 101.0, 100.0, 100.25, 12),
            # Later sessions have smaller ranges.
            ("2026-01-03T14:30:00Z", "2026-01-03", 100.0, 100.5, 99.5, 100.0, 13),
            ("2026-01-03T14:31:00Z", "2026-01-03", 100.0, 100.25, 99.75, 100.0, 14),
            ("2026-01-03T14:32:00Z", "2026-01-03", 100.0, 100.5, 99.75, 100.25, 15),
            ("2026-01-04T14:30:00Z", "2026-01-04", 100.25, 100.75, 100.0, 100.5, 16),
            ("2026-01-04T14:31:00Z", "2026-01-04", 100.5, 100.75, 100.25, 100.5, 17),
            ("2026-01-04T14:32:00Z", "2026-01-04", 100.5, 100.75, 100.0, 100.25, 18),
        ]
        return pd.DataFrame(rows, columns=[
            "timestamp", "session", "open", "high", "low", "close", "volume"
        ])

    def test_session_range_realized_volatility_and_efficiency(self):
        metrics = build_session_metrics(self.fixture(), expected_bars=3)
        first = metrics.iloc[0]
        self.assertEqual(first.range_points, 3.0)
        self.assertAlmostEqual(first.range_pct_of_open, 3.0)
        self.assertGreater(first.realized_volatility_pct, 0)
        self.assertAlmostEqual(first.directional_efficiency, 0.25 / 3.0)

    def test_incomplete_session_rejected(self):
        frame = self.fixture().iloc[:-1].copy()
        with self.assertRaisesRegex(ValueError, "expected 3 bars"):
            build_session_metrics(frame, expected_bars=3)

    def test_duplicate_timestamps_rejected(self):
        frame = self.fixture()
        frame.loc[2, "timestamp"] = frame.loc[0, "timestamp"]
        with self.assertRaisesRegex(ValueError, "duplicate timestamps"):
            build_session_metrics(frame, expected_bars=3)

    def test_period_comparison_is_descriptive_and_deterministic(self):
        metrics = build_session_metrics(self.fixture(), expected_bars=3)
        a = compare_periods(metrics, "2026-01-03", bootstrap_runs=500, seed=42)
        b = compare_periods(metrics, "2026-01-03", bootstrap_runs=500, seed=42)
        self.assertEqual(a, b)
        self.assertEqual(a["earlier_period"]["sessions"], 1)
        self.assertEqual(a["later_period"]["sessions"], 2)
        self.assertLess(
            a["metrics"]["range_pct_of_open"]["later_over_earlier"]["median_ratio_later_over_earlier"],
            1.0,
        )
        self.assertTrue(a["no_strategy_filter_applied"])
        self.assertTrue(a["no_trade_signals_generated"])
        self.assertTrue(a["no_pnl_generated"])

    def test_empty_period_rejected(self):
        metrics = build_session_metrics(self.fixture(), expected_bars=3)
        with self.assertRaisesRegex(ValueError, "both earlier and later periods"):
            compare_periods(metrics, "2026-01-01")


if __name__ == "__main__":
    unittest.main()
