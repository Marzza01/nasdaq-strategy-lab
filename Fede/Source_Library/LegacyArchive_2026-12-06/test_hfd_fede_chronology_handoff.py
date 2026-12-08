"""End-to-end regression for feed-order evidence, not trade adjudication."""
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from fede_b2026_tick_chronology import review_minute
from hfd_mnq_tick_intake import extract_window, reconcile_10s
from test_hfd_mnq_tick_intake import write_ticks


class HfdChronologyHandoffTests(unittest.TestCase):
    def test_identical_bars_do_not_determine_order_of_equal_timestamp_updates(self):
        start = pd.Timestamp("2026-11-09T00:00:00Z")
        tied = start + pd.Timedelta(nanoseconds=1)
        end = start + pd.Timedelta(minutes=1)
        outcomes = []
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bars = root / "bars.parquet"
            pd.DataFrame([dict(ts=start, open=99.75, high=100.25,
                               low=99.50, close=100.0, volume=4,
                               trade_count=4)]).to_parquet(bars, index=False)
            for index, middle in enumerate(((100.25, 99.50), (99.50, 100.25))):
                with self.subTest(middle=middle):
                    frame = pd.DataFrame([
                        dict(ts=stamp, price=price, volume=1, bid_sz=1,
                             ask_sz=0, trade_count=1, symbol="MNQZ6", exchange="CME")
                        for stamp, price in zip(
                            (start, tied, tied, start + pd.Timedelta(seconds=9)),
                            (99.75, *middle, 100.0),
                        )
                    ])
                    source = write_ticks(root / f"source-{index}.parquet", frame)
                    out = root / f"window-{index}.parquet"
                    extracted = extract_window(
                        source, out, expected_symbol="MNQZ6",
                        start=start.isoformat(), end=end.isoformat(), batch_size=1,
                    )
                    self.assertEqual(extracted["selected_rows"], 4)
                    audit = reconcile_10s(out, bars, date="2026-11-09",
                                          expected_symbol="MNQZ6")
                    self.assertEqual(audit["status"], "pass")
                    self.assertEqual(audit["matched_bars"], 1)
                    ticks = pd.read_parquet(out)
                    self.assertEqual(ticks["price"].tolist(), [99.75, *middle, 100.0])
                    self.assertEqual(ticks["ts"].iloc[1], tied)
                    result = review_minute(
                        trades=ticks[["ts", "price"]].itertuples(index=False, name=None),
                        start=start, level=100.0, side="high",
                        expected_ohlc=(99.75, 100.25, 99.50, 100.0),
                    )
                    self.assertEqual(result["penetration"], tied)
                    self.assertFalse(result["close_inside"])
                    self.assertIsNone(result["close_confirmed_at"])
                    self.assertFalse(result["manual_model_adjudication"])
                    self.assertFalse(result["trade_signal"])
                    outcomes.append(result["first_return_inside"])
        self.assertEqual(outcomes, [tied, None])


if __name__ == "__main__":
    unittest.main()
