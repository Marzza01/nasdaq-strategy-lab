"""Trade-only importer contract, with synthetic public MBO aggregate totals."""
import csv
import tempfile
import unittest
from pathlib import Path

import pyarrow.parquet as pq
from import_databento import convert


class MboBoundaryTests(unittest.TestCase):
    def test_mixed_input_is_rejected_and_trades_reconcile(self):
        counts = [("T", "B", n) for n in (1, 1, 1, 2, 2)]
        counts += [("T", "A", n) for n in (1, 1, 2, 2, 2, 2)]
        counts.insert(1, ("F", "A", 1))
        counts += [("F", "B", 1)] * 15
        rows = [
            dict(ts_event="2026-08-24T13:30:00.000000001Z", price="29234.50",
                 size=n, side=s, action=a, sequence=1, symbol="NQU6")
            for a, s, n in counts
        ]
        self.assertEqual(sum(r["size"] for r in rows), 33)
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)

            def write(name, values):
                path = parent / name
                with path.open("w", newline="", encoding="utf-8") as out:
                    writer = csv.DictWriter(out, fieldnames=list(rows[0]))
                    writer.writeheader()
                    writer.writerows(values)
                return path

            dest = parent / "trades.parquet"
            with self.assertRaisesRegex(ValueError, "not a trade"):
                convert(write("mixed.csv", rows), dest, "NQU6")
            self.assertFalse(dest.exists())
            self.assertFalse(dest.with_suffix(".parquet.tmp").exists())
            trades = write("trades.csv", [r for r in rows if r["action"] == "T"])
            self.assertEqual(convert(trades, dest, "NQU6"), (11, 17))
            tape = pq.read_table(dest).to_pylist()
            self.assertEqual(len(tape), 11)
            self.assertEqual([t["volume"] for t in tape], [1, 1, 1, 2, 2, 1, 1, 2, 2, 2, 2])
            self.assertEqual(len({t["ts"] for t in tape}), 1)
            self.assertEqual(sum(t["volume"] for t in tape), 17)
            self.assertEqual(sum(t["ask_sz"] for t in tape), 7)
            self.assertEqual(sum(t["bid_sz"] for t in tape), 10)
