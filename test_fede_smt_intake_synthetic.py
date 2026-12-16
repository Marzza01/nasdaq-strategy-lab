"""Synthetic loader-to-scanner integration; no Parquet IO or market outcomes."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import unittest
from unittest.mock import patch

import pandas as pd
import fede_smt_pivot_audit as smt


class SyntheticSmtIntakeTests(unittest.TestCase):
    def check_timeframe(self, tf):
        day = "2026-08-17"
        start = datetime(2026, 8, 17, 13, 30, tzinfo=timezone.utc)
        times = [start + timedelta(minutes=tf * i) for i in range(9)]
        sources = {}
        if tf == 1:
            frame = pd.DataFrame({"timestamp_utc": [t for i, t in enumerate(times) if i != 4],
                                  "trading_date": day})
            for symbol, price in (("nq", 100), ("es", 200)):
                for field, offset in (("open", 0), ("high", 2), ("low", -2), ("close", 1)):
                    frame[f"{symbol}_{field}"] = price + offset
            sources["NQ_ES_1m_common.parquet"] = frame
        else:
            for symbol, price, incomplete in (("NQ", 100, 4), ("ES", 200, 3)):
                sources[f"{symbol}_{tf}m.parquet"] = pd.DataFrame({
                    "timestamp": times, "trading_date": day, "open": price,
                    "high": price + 2, "low": price - 2, "close": price + 1,
                    "complete": [i != incomplete for i in range(9)],
                })
        with patch.object(smt.pd, "read_parquet", side_effect=lambda p: sources[Path(p).name].copy(deep=True)):
            frame, audit = smt.load_aligned_timeframe(tf)
        self.assertEqual(len(frame), 8 if tf == 1 else 7)
        if tf != 1:
            for key in ("nq_incomplete_rows_excluded", "es_incomplete_rows_excluded", "complete_timestamp_mismatches_dropped"):
                self.assertEqual(audit[key], 1)
        segments = smt._split_contiguous(frame, tf)
        self.assertEqual([len(part) for part in segments], [4, 4] if tf == 1 else [3, 4])
        for part in segments:
            nq = smt._bars_for_segment(part, tf, "nq")
            es = smt._bars_for_segment(part, tf, "es")
            self.assertEqual(smt.scan_aligned_segment(nq, es, tf, 1, 1, day)["events"], [])
            for symbol, bars in (("NQ", nq), ("ES", es)):
                with self.subTest(symbol=symbol, timeframe=tf, start=bars[0]["t"]):
                    previous = bars[0]["h"]
                    try:
                        bars[0]["h"] = float("inf")
                        with self.assertRaisesRegex(ValueError, f"{symbol} non-finite OHLC"):
                            smt.scan_aligned_segment(nq, es, tf, 1, 1, day)
                    finally:
                        bars[0]["h"] = previous

    def test_1m(self):
        self.check_timeframe(1)

    def test_5m(self):
        self.check_timeframe(5)

    def test_15m(self):
        self.check_timeframe(15)


if __name__ == "__main__":
    unittest.main()
