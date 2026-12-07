from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from fede_b2026_10s_1m_source_reconciliation import (
    _focus_mask,
    aggregate_10s_bars,
    reconcile_frames,
    run,
)


def make_ten_second_rows() -> pd.DataFrame:
    stamps = pd.date_range(
        "2026-09-25T13:30:00Z", periods=6, freq="10s"
    )
    return pd.DataFrame(
        {
            "ts": stamps,
            "open": [100.0, 101.0, 102.0, 101.5, 101.0, 100.5],
            "high": [101.5, 102.0, 103.0, 102.0, 101.5, 101.0],
            "low": [99.5, 100.5, 101.0, 100.0, 99.75, 99.5],
            "close": [101.0, 102.0, 101.5, 101.0, 100.5, 100.0],
            "volume": [10, 11, 12, 13, 14, 15],
            "trade_count": [8, 9, 10, 11, 12, 13],
        }
    )


def make_matching_one_minute() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "timestamp_utc": [pd.Timestamp("2026-09-25T13:30:00Z")],
            "open": [100.0],
            "high": [103.0],
            "low": [99.5],
            "close": [100.0],
            "volume": [75],
        }
    )


class SourceReconciliationTests(unittest.TestCase):
    def test_exact_ohlcv_match(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        result = reconcile_frames(aggregated, make_matching_one_minute())
        self.assertTrue(bool(result.loc[0, "ten_second_grid_complete"]))
        self.assertEqual(result.loc[0, "reconciliation_status"], "exact_ohlcv_match")
        self.assertTrue(bool(result.loc[0, "match_all_ohlcv"]))

    def test_missing_ten_second_bar_is_not_filled(self) -> None:
        ten = make_ten_second_rows().drop(index=3)
        aggregated = aggregate_10s_bars(ten)
        result = reconcile_frames(aggregated, make_matching_one_minute())
        self.assertFalse(bool(result.loc[0, "ten_second_grid_complete"]))
        self.assertEqual(result.loc[0, "reconciliation_status"], "incomplete_10s_minute")

    def test_ohlcv_mismatch_is_explicit(self) -> None:
        one = make_matching_one_minute()
        one.loc[0, "close"] = 99.75
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        result = reconcile_frames(aggregated, one)
        self.assertEqual(result.loc[0, "reconciliation_status"], "ohlcv_mismatch")
        self.assertIn("close", result.loc[0, "mismatch_fields"])

    def test_missing_one_minute_bar_is_explicit(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        empty_one = make_matching_one_minute().iloc[0:0]
        result = reconcile_frames(aggregated, empty_one)
        self.assertEqual(result.loc[0, "reconciliation_status"], "missing_1m_source_bar")


    def test_missing_ten_second_minute_is_explicit(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        empty_ten = aggregated.iloc[0:0]
        result = reconcile_frames(empty_ten, make_matching_one_minute())
        self.assertEqual(
            result.loc[0, "reconciliation_status"],
            "missing_10s_source_minute",
        )

    def test_duplicate_ten_second_timestamps_are_rejected(self) -> None:
        ten = make_ten_second_rows()
        ten = pd.concat([ten, ten.iloc[[0]]], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "duplicate timestamps"):
            aggregate_10s_bars(ten)

    def test_1m_timestamp_must_be_minute_start(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        one = make_matching_one_minute()
        one.loc[0, "timestamp_utc"] += pd.Timedelta(seconds=30)
        with self.assertRaisesRegex(ValueError, "not aligned to UTC minute starts"):
            reconcile_frames(aggregated, one)

    def test_aggregated_10s_timestamp_must_be_minute_start(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        aggregated.loc[0, "minute_utc"] += pd.Timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError, "not aligned to UTC minute starts"):
            reconcile_frames(aggregated, make_matching_one_minute())

    def test_duplicate_one_minute_timestamps_are_rejected(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        one = pd.concat(
            [make_matching_one_minute(), make_matching_one_minute()],
            ignore_index=True,
        )
        with self.assertRaisesRegex(ValueError, "duplicate timestamps"):
            reconcile_frames(aggregated, one)

    def test_10s_rejects_non_numeric_ohlcv(self) -> None:
        ten = make_ten_second_rows()
        ten["close"] = ten["close"].astype(object)
        ten.loc[2, "close"] = "bad-price"
        with self.assertRaisesRegex(ValueError, "non-finite close"):
            aggregate_10s_bars(ten)

    def test_10s_rejects_infinite_ohlcv(self) -> None:
        ten = make_ten_second_rows()
        ten.loc[2, "high"] = float("inf")
        with self.assertRaisesRegex(ValueError, "non-finite high"):
            aggregate_10s_bars(ten)

    def test_10s_rejects_negative_volume(self) -> None:
        ten = make_ten_second_rows()
        ten.loc[2, "volume"] = -1
        with self.assertRaisesRegex(ValueError, "negative volume"):
            aggregate_10s_bars(ten)

    def test_10s_rejects_negative_trade_count(self) -> None:
        ten = make_ten_second_rows()
        ten.loc[2, "trade_count"] = -1
        with self.assertRaisesRegex(ValueError, "trade_count"):
            aggregate_10s_bars(ten)

    def test_10s_rejects_fractional_trade_count(self) -> None:
        ten = make_ten_second_rows()
        ten["trade_count"] = ten["trade_count"].astype(float)
        ten.loc[2, "trade_count"] = 1.5
        with self.assertRaisesRegex(ValueError, "trade_count"):
            aggregate_10s_bars(ten)

    def test_10s_rejects_inconsistent_ohlc_relationship(self) -> None:
        ten = make_ten_second_rows()
        ten.loc[2, "high"] = 100.0
        with self.assertRaisesRegex(ValueError, "inconsistent OHLC"):
            aggregate_10s_bars(ten)

    def test_1m_rejects_non_numeric_ohlcv(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        one = make_matching_one_minute()
        one["volume"] = one["volume"].astype(object)
        one.loc[0, "volume"] = "not-a-volume"
        with self.assertRaisesRegex(ValueError, "1-minute.*non-finite volume"):
            reconcile_frames(aggregated, one)

    def test_1m_rejects_negative_volume(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        one = make_matching_one_minute()
        one.loc[0, "volume"] = -1
        with self.assertRaisesRegex(ValueError, "1-minute.*negative volume"):
            reconcile_frames(aggregated, one)

    def test_1m_rejects_inconsistent_ohlc_relationship(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        one = make_matching_one_minute()
        one.loc[0, "high"] = 99.0
        with self.assertRaisesRegex(ValueError, "1-minute.*inconsistent OHLC"):
            reconcile_frames(aggregated, one)

    def test_aggregated_10s_input_is_validated_before_join(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        aggregated.loc[0, "volume"] = -1
        with self.assertRaisesRegex(ValueError, "aggregated 10-second.*negative volume"):
            reconcile_frames(aggregated, make_matching_one_minute())

    def test_1m_rejects_non_finite_price(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        one = make_matching_one_minute()
        one.loc[0, "open"] = float("nan")
        with self.assertRaisesRegex(ValueError, "1-minute.*non-finite open"):
            reconcile_frames(aggregated, one)

    def test_volume_only_mismatch_is_explicit(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        one = make_matching_one_minute()
        one.loc[0, "volume"] = 76
        result = reconcile_frames(aggregated, one)
        self.assertEqual(result.loc[0, "reconciliation_status"], "ohlcv_mismatch")
        self.assertEqual(result.loc[0, "mismatch_fields"], "volume")

    def test_10s_timezone_naive_timestamps_are_rejected(self) -> None:
        ten = make_ten_second_rows()
        ten["ts"] = ten["ts"].dt.tz_localize(None)
        with self.assertRaisesRegex(ValueError, "timezone-naive"):
            aggregate_10s_bars(ten)

    def test_1m_timezone_naive_timestamps_are_rejected(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        one = make_matching_one_minute()
        one["timestamp_utc"] = one["timestamp_utc"].dt.tz_localize(None)
        with self.assertRaisesRegex(ValueError, "timezone-naive"):
            reconcile_frames(aggregated, one)

    def test_10s_naive_iso_string_timestamps_are_rejected(self) -> None:
        ten = make_ten_second_rows()
        ten["ts"] = ten["ts"].dt.strftime("%Y-%m-%d %H:%M:%S")
        with self.assertRaisesRegex(ValueError, "timezone-naive"):
            aggregate_10s_bars(ten)

    def test_1m_naive_iso_string_timestamps_are_rejected(self) -> None:
        aggregated = aggregate_10s_bars(make_ten_second_rows())
        one = make_matching_one_minute()
        one["timestamp_utc"] = one["timestamp_utc"].dt.strftime("%Y-%m-%d %H:%M:%S")
        with self.assertRaisesRegex(ValueError, "timezone-naive"):
            reconcile_frames(aggregated, one)

    def test_explicit_offset_iso_strings_are_normalized_to_utc(self) -> None:
        ten = make_ten_second_rows()
        ten["ts"] = ten["ts"].dt.tz_convert("America/New_York").map(
            lambda stamp: stamp.isoformat()
        )
        aggregated = aggregate_10s_bars(ten)
        one = make_matching_one_minute()
        one["timestamp_utc"] = one["timestamp_utc"].map(lambda stamp: stamp.isoformat())
        result = reconcile_frames(aggregated, one)
        self.assertEqual(result.loc[0, "reconciliation_status"], "exact_ohlcv_match")

    def test_timezone_aware_et_source_joins_to_utc_minute(self) -> None:
        ten = make_ten_second_rows()
        ten["ts"] = ten["ts"].dt.tz_convert("America/New_York")
        aggregated = aggregate_10s_bars(ten)
        result = reconcile_frames(aggregated, make_matching_one_minute())
        self.assertEqual(result.loc[0, "reconciliation_status"], "exact_ohlcv_match")

    def test_offset_ten_second_grid_is_incomplete(self) -> None:
        ten = make_ten_second_rows()
        ten["ts"] = ten["ts"] + pd.Timedelta(seconds=5)
        aggregated = aggregate_10s_bars(ten)
        result = reconcile_frames(aggregated, make_matching_one_minute())
        self.assertEqual(
            result.loc[0, "reconciliation_status"],
            "incomplete_10s_minute",
        )

    def test_submicrosecond_offset_ten_second_grid_is_incomplete(self) -> None:
        ten = make_ten_second_rows()
        ten["ts"] = ten["ts"] + pd.Timedelta(1, unit="ns")
        aggregated = aggregate_10s_bars(ten)
        self.assertFalse(bool(aggregated.loc[0, "ten_second_grid_complete"]))
        result = reconcile_frames(aggregated, make_matching_one_minute())
        self.assertEqual(
            result.loc[0, "reconciliation_status"],
            "incomplete_10s_minute",
        )


    def _make_project_root(self, root: Path) -> None:
        (root / "data" / "mnq").mkdir(parents=True)
        (root / "data" / "derived" / "fede_full_session").mkdir(parents=True)
        (root / "data" / "mnq" / "cme.mnq.bars.10s.2026-09.parquet").touch()
        (root / "data" / "derived" / "fede_full_session" / "MNQ_2026_window_bars.parquet").touch()

    def test_focus_windows_include_documented_end_minutes(self) -> None:
        et = pd.to_datetime(
            [
                "2026-09-25 01:30:00-04:00",
                "2026-09-25 01:34:00-04:00",
                "2026-09-25 01:35:00-04:00",
                "2026-09-25 02:05:00-04:00",
                "2026-09-25 02:10:00-04:00",
                "2026-09-25 02:11:00-04:00",
                "2026-09-25 09:00:00-04:00",
                "2026-09-25 09:35:00-04:00",
                "2026-09-25 09:36:00-04:00",
            ],
            utc=True,
        ).tz_convert("America/New_York")
        mask = _focus_mask(pd.DataFrame({"minute_et": et}))
        self.assertEqual(
            mask.tolist(),
            [True, True, False, True, True, False, True, True, False],
        )

    def test_run_rejects_invalid_10s_timestamps(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self._make_project_root(root)
            bad_ten = make_ten_second_rows()
            bad_ten["ts"] = bad_ten["ts"].astype("object")
            bad_ten.loc[0, "ts"] = pd.NaT
            with patch(
                "fede_b2026_10s_1m_source_reconciliation.pd.read_parquet",
                side_effect=[bad_ten, make_matching_one_minute()],
            ):
                with self.assertRaisesRegex(ValueError, "10-second Parquet contains invalid timestamps"):
                    run(root)

    def test_run_rejects_invalid_1m_timestamps(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self._make_project_root(root)
            bad_one = make_matching_one_minute()
            bad_one["timestamp_utc"] = bad_one["timestamp_utc"].astype("object")
            bad_one.loc[0, "timestamp_utc"] = pd.NaT
            with patch(
                "fede_b2026_10s_1m_source_reconciliation.pd.read_parquet",
                side_effect=[make_ten_second_rows(), bad_one],
            ):
                with self.assertRaisesRegex(ValueError, "1-minute Parquet contains invalid timestamps"):
                    run(root)

    def test_run_rejects_timezone_naive_10s_parquet_timestamps(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self._make_project_root(root)
            naive_ten = make_ten_second_rows()
            naive_ten["ts"] = naive_ten["ts"].dt.tz_localize(None)
            with patch(
                "fede_b2026_10s_1m_source_reconciliation.pd.read_parquet",
                side_effect=[naive_ten, make_matching_one_minute()],
            ):
                with self.assertRaisesRegex(ValueError, "timezone-naive"):
                    run(root)

    def test_run_rejects_timezone_naive_1m_parquet_timestamps(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self._make_project_root(root)
            naive_one = make_matching_one_minute()
            naive_one["timestamp_utc"] = naive_one["timestamp_utc"].dt.tz_localize(None)
            with patch(
                "fede_b2026_10s_1m_source_reconciliation.pd.read_parquet",
                side_effect=[make_ten_second_rows(), naive_one],
            ):
                with self.assertRaisesRegex(ValueError, "timezone-naive"):
                    run(root)

    def test_run_writes_reports_under_supplied_root(self) -> None:
        with tempfile.TemporaryDirectory() as root_temp, tempfile.TemporaryDirectory() as cwd_temp:
            root = Path(root_temp)
            cwd = Path(cwd_temp)
            self._make_project_root(root)
            original_cwd = Path.cwd()
            try:
                os.chdir(cwd)
                with patch(
                    "fede_b2026_10s_1m_source_reconciliation.pd.read_parquet",
                    side_effect=[make_ten_second_rows(), make_matching_one_minute()],
                ):
                    summary = run(root)
                self.assertTrue((root / "reports").is_dir())
                self.assertFalse((cwd / "reports").exists())
                self.assertEqual(summary["status"], "OHLCV_MATCH_ON_ALL_COMMON_COMPLETE_MINUTES")
                self.assertTrue((root / "FEDE_B2026_20260925_SOURCE_RECONCILIATION_2026-12-05.md").is_file())
            finally:
                os.chdir(original_cwd)


if __name__ == "__main__":
    unittest.main()
