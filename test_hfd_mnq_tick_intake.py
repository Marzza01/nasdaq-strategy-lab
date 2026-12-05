import tempfile
import unittest
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from hfd_mnq_tick_intake import (
    extract_window, reconcile_10s, validate_file, validate_frame,
)


def fixture():
    return pd.DataFrame([
        {"ts": "2026-11-09T00:00:00.000000001Z", "price": 100.00,
         "volume": 2, "bid_sz": 2, "ask_sz": 0, "trade_count": 1,
         "symbol": "MNQZ6", "exchange": "CME"},
        {"ts": "2026-11-09T00:00:00.000000001Z", "price": 100.25,
         "volume": 3, "bid_sz": 0, "ask_sz": 3, "trade_count": 2,
         "symbol": "MNQZ6", "exchange": "CME"},
        {"ts": "2026-11-09T00:00:10Z", "price": 99.75,
         "volume": 4, "bid_sz": 4, "ask_sz": 0, "trade_count": 2,
         "symbol": "MNQZ6", "exchange": "CME"},
    ])


def write_ticks(path, frame=None):
    data = fixture() if frame is None else frame
    data = data.copy()
    data["ts"] = pd.to_datetime(data["ts"], utc=True, format="mixed")
    schema = pa.schema([
        ("ts", pa.timestamp("ns", tz="UTC")), ("price", pa.float64()),
        ("volume", pa.uint32()), ("bid_sz", pa.uint32()),
        ("ask_sz", pa.uint32()), ("trade_count", pa.uint32()),
        ("symbol", pa.string()), ("exchange", pa.string()),
    ])
    table = pa.Table.from_pandas(data, schema=schema, preserve_index=False)
    pq.write_table(table, path)
    return path


class HfdTickIntakeTests(unittest.TestCase):
    def test_validates_schema_and_preserves_duplicate_timestamps(self):
        result = validate_frame(fixture(), expected_symbol="MNQZ6")
        self.assertEqual(result["rows"], 3)
        self.assertEqual(result["duplicate_timestamp_rows"], 1)
        self.assertEqual(result["volume_sum"], 9)
        self.assertEqual(result["trade_count_sum"], 5)
        self.assertEqual(result["unclassified_volume"], 0)

    def test_rejects_wrong_contract(self):
        frame = fixture()
        frame.loc[1, "symbol"] = "MNQM6"
        with self.assertRaisesRegex(ValueError, "unexpected contract"):
            validate_frame(frame, expected_symbol="MNQZ6")

    def test_rejects_out_of_order_timestamps(self):
        frame = fixture().iloc[::-1].reset_index(drop=True)
        with self.assertRaisesRegex(ValueError, "nondecreasing"):
            validate_frame(frame, expected_symbol="MNQZ6")

    def test_rejects_off_tick_price(self):
        frame = fixture()
        frame.loc[1, "price"] = 100.10
        with self.assertRaisesRegex(ValueError, "tick grid"):
            validate_frame(frame, expected_symbol="MNQZ6")

    def test_rejects_side_volume_exceeding_total(self):
        frame = fixture()
        frame.loc[0, "bid_sz"] = 3
        with self.assertRaisesRegex(ValueError, "exceeds volume"):
            validate_frame(frame, expected_symbol="MNQZ6")

    def test_stream_validation_and_window_extraction(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = write_ticks(root / "source.parquet")
            result = validate_file(source, expected_symbol="MNQZ6", batch_size=1)
            self.assertEqual(result["status"], "pass")
            self.assertEqual(result["rows"], 3)
            self.assertEqual(result["duplicate_timestamp_rows"], 1)
            out = root / "window.parquet"
            extracted = extract_window(
                source, out, expected_symbol="MNQZ6",
                start="2026-11-09T00:00:00Z",
                end="2026-11-09T00:00:10Z",
                batch_size=1,
            )
            self.assertEqual(extracted["selected_rows"], 2)
            reread = pd.read_parquet(out)
            self.assertEqual(len(reread), 2)
            self.assertTrue(reread["ts"].is_monotonic_increasing)
            self.assertEqual(reread["ts"].duplicated().sum(), 1)

    def test_reconciles_10s_bars_exactly(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ticks = write_ticks(root / "ticks.parquet")
            bars = pd.DataFrame([
                {"ts": "2026-11-09T00:00:00Z", "open": 100.0, "high": 100.25,
                 "low": 100.0, "close": 100.25, "volume": 5, "trade_count": 3},
                {"ts": "2026-11-09T00:00:10Z", "open": 99.75, "high": 99.75,
                 "low": 99.75, "close": 99.75, "volume": 4, "trade_count": 2},
            ])
            bars["ts"] = pd.to_datetime(bars["ts"], utc=True, format="mixed")
            bar_path = root / "bars.parquet"
            bars.to_parquet(bar_path, index=False)
            result = reconcile_10s(
                ticks, bar_path, date="2026-11-09", expected_symbol="MNQZ6"
            )
            self.assertEqual(result["status"], "pass")
            self.assertEqual(result["matched_bars"], 2)
            self.assertTrue(all(v == 0 for v in result["field_mismatches"].values()))

    def test_detects_10s_bar_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ticks = write_ticks(root / "ticks.parquet")
            bars = pd.DataFrame([
                {"ts": "2026-11-09T00:00:00Z", "open": 100.0, "high": 101.0,
                 "low": 100.0, "close": 100.25, "volume": 5, "trade_count": 3},
                {"ts": "2026-11-09T00:00:10Z", "open": 99.75, "high": 99.75,
                 "low": 99.75, "close": 99.75, "volume": 4, "trade_count": 2},
            ])
            bars["ts"] = pd.to_datetime(bars["ts"], utc=True, format="mixed")
            bar_path = root / "bars.parquet"
            bars.to_parquet(bar_path, index=False)
            result = reconcile_10s(
                ticks, bar_path, date="2026-11-09", expected_symbol="MNQZ6"
            )
            self.assertEqual(result["status"], "fail")
            self.assertEqual(result["field_mismatches"]["high"], 1)


if __name__ == "__main__":
    unittest.main()
