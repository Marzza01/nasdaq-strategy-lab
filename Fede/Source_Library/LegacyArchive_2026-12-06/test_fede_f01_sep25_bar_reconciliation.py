import json
import unittest

import pandas as pd

from fede_f01_sep25_bar_reconciliation import OUT, ROOT, aggregate_minute, build


class Sep25EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.minute = pd.Timestamp("2026-09-25T05:32:00Z")
        self.bars = pd.DataFrame(
            dict(open=100.0, high=100.5, low=99.75, close=100.25, volume=2, trade_count=1),
            index=pd.date_range(self.minute, periods=6, freq="10s", name="ts"),
        )

    def test_accepts_aligned_minute(self):
        self.assertEqual(aggregate_minute(self.bars, self.minute)["volume"], 12)

    def test_rejects_shifted_complete_count(self):
        self.bars.index = self.bars.index + pd.Timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError, "unaligned"):
            aggregate_minute(self.bars, self.minute)

    def test_rejects_nonfinite_input_before_reduction(self):
        self.bars.iloc[1, self.bars.columns.get_loc("open")] = float("nan")
        with self.assertRaisesRegex(ValueError, "non-finite"):
            aggregate_minute(self.bars, self.minute)

    def test_checked_in_report_reproduces_and_preserves_window_gap(self):
        report = build()
        self.assertEqual(report, json.loads((ROOT / OUT).read_bytes()))
        for index, row in enumerate(report["rows"]):
            refs = row["references"]
            self.assertEqual(refs["sample_1m"]["mismatch_fields"], [])
            self.assertEqual(refs["window_1m"]["present"], index >= 3)
            if index >= 3:
                self.assertEqual(refs["window_1m"]["mismatch_fields"], [])
        self.assertFalse(report["interpretation"]["original_fede_replay_matched"])
