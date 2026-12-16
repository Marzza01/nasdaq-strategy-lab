import json
from pathlib import Path
import subprocess
import sys
import unittest
import pandas as pd
from fede_2026_subminute_coverage import aggregate_complete,reconcile,prefix_count,PUBLIC,PRIVATE

def sample():
    return pd.DataFrame({"ts":pd.date_range("2026-10-01",periods=6,freq="10s",tz="UTC").astype("datetime64[ns, UTC]"),
        "open":[100,101,102,103,104,105],"high":[102,103,104,105,106,107],
        "low":[99,100,101,102,103,104],"close":[101,102,103,104,105,106],
        "volume":[1,2,3,4,5,6],"trade_count":[1]*6})

class SubminuteCoverageTests(unittest.TestCase):
    def test_in_memory_review_without_pyarrow(self):
        # A fresh process keeps installed modules and earlier tests out of this check.
        script = """
import sys
sys.path.insert(0, sys.argv[1])
sys.modules["pyarrow"] = None
from fede_2026_subminute_coverage import aggregate_complete, build, reconcile
from test_fede_2026_subminute_coverage import sample

minutes, partial = aggregate_complete(sample(), 60)
if partial or len(minutes) != 1 or not reconcile(minutes, minutes).mapped_ohlcv.iloc[0]:
    raise AssertionError("Unexpected in-memory minute reconciliation")
try:
    build()
except ModuleNotFoundError as exc:
    if exc.name not in ("pyarrow", "pyarrow.parquet", "pyarrow.compute"):
        raise
else:
    raise AssertionError("On-disk coverage audit must require PyArrow")
"""
        subprocess.run(
            [sys.executable, "-I", "-B", "-c", script, str(Path(__file__).resolve().parent)],
            check=True, timeout=30,
        )

    def test_aggregation_and_missing(self):
        a,n=aggregate_complete(sample(),30)
        self.assertEqual(n,0)
        self.assertEqual(len(a),2)
        self.assertEqual(a.iloc[0][["open","high","low","close","volume","trade_count"]].tolist(),[100,104,99,103,6,3])
        self.assertEqual(a.iloc[0].available_at,a.index[0]+pd.Timedelta(seconds=30))
        b,n=aggregate_complete(sample().drop(index=1),30)
        self.assertEqual((len(b),n),(1,1))
        self.assertEqual(b.index[0],a.index[1])
        self.assertEqual(prefix_count(b.index,a.index[0],2,30),1)

    def test_invalid_grid_duplicate_and_ohlc(self):
        for f in (sample().iloc[[0,0,1,2]],sample().iloc[::-1],sample().assign(ts=sample().ts+pd.Timedelta(seconds=1)),sample().assign(high=1)):
            with self.assertRaises(ValueError): aggregate_complete(f,30)

    def test_reconciliation(self):
        m,_=aggregate_complete(sample(),60)
        one=m[["open","high","low","close","volume"]].copy()
        self.assertTrue(reconcile(m,one).mapped_ohlcv.iloc[0])
        one["volume"]+=1
        self.assertFalse(reconcile(m,one).mapped_ohlcv.iloc[0])
        one["close"]+=.25
        self.assertFalse(reconcile(m,one).mapped.iloc[0])

    def test_persisted_coverage_invariants(self):
        r=json.loads(PUBLIC.read_text(encoding="utf-8"))
        self.assertEqual((r["10s_rows"],r["30s_complete"],r["30s_partial_discarded"]),(519825,173207,105))
        self.assertEqual((r["matched_complete_minutes"],r["mapped_ohlcv_minutes"]),(85102,82370))
        a=r["asia_counts"]
        self.assertEqual((a["dates"],a["inversions"],a["dates_complete_30s_prefix"],a["dates_complete_30s_operating_window"]),(132,2573,55,62))
        self.assertEqual((a["inversions_with_complete_prefix_30s"],a["inversions_with_mapped_ohlcv_prefix"]),(1082,942))
        for d in r["asia_by_date"]:
            self.assertLessEqual(d["prefix_mapped_ohlcv_minutes"]*2,d["prefix_30s"])
            self.assertLessEqual(d["inversions_with_mapped_ohlcv_prefix"],d["inversions_with_complete_prefix_30s"])
        self.assertTrue(all(x["30s_bars_0915_1100"]==0 and not x["tick_file_range_overlaps_window"] for x in r["source_examples"].values()))
        h=pd.read_parquet(PRIVATE)
        self.assertEqual(len(h),r["30s_complete"])
        self.assertTrue(h.index.is_unique and h.index.is_monotonic_increasing)
        self.assertTrue((h.available_at==h.index+pd.Timedelta(seconds=30)).all())
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
        self.assertFalse(r["source_trigger_adjudicated"])
