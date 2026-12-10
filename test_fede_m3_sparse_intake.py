import csv,json,tempfile,unittest
from pathlib import Path
import pandas as pd
from fede_2026_m3_subminute_intake import START,CUT,END,hash_file
from fede_m3_sparse_intake import audit,request,build,PUBLIC
class SparseTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.p=Path(d.name)/"normalized.csv";self.b=Path(d.name)/"baseline.csv"
    def fixture(self,missing_half=False,volume_delta=0,full=False):
        count=180 if full else 115
        with self.p.open("w",newline="") as f:
            w=csv.writer(f);w.writerow(["timestamp","raw_symbol","open","high","low","close","volume"])
            for i in range(count):
                for s in (0,30):
                    if missing_half and i==0 and s==30:continue
                    w.writerow([(START+pd.Timedelta(minutes=i,seconds=s)).isoformat(),"MNQU6",100,101,99,100.25,10])
        with self.b.open("w",newline="") as f:
            w=csv.writer(f);w.writerow(["timestamp","open","high","low","close","volume"])
            for i in range(count):
                w.writerow([(START+pd.Timedelta(minutes=i)).isoformat(),100,101,99,100.25,
                    (10 if missing_half and i==0 else 20)+(volume_delta if i==0 else 0)])
        r=request("MNQU6");r.pop("symbols")
        return dict(**r,symbol="MNQU6",provider="Databento",delivery_ref="synthetic fixture",
            normalized_sha256=hash_file(self.p),original_delivery_sha256="a"*64,
            declared_record_count=count*2-int(missing_half),unlimited_request=True)
    def run_audit(self,m):
        return audit(path=self.p,manifest=m,baseline=self.b)
    def test_sparse_prefix_not_dense_or_authenticated(self):
        r=self.run_audit(self.fixture())
        self.assertTrue(r["sparse_prefix_candidate_for_manual_geometry_review"])
        self.assertFalse(r["dense_prefix_geometry_available"])
        self.assertFalse(r["sparse_full_window_candidate_for_manual_geometry_review"])
        self.assertFalse(r["missing_seconds_certified_no_trade"]);self.assertFalse(r["execution_authorized"])
    def test_full_sparse(self):
        r=self.run_audit(self.fixture(full=True))
        self.assertTrue(r["sparse_full_window_candidate_for_manual_geometry_review"])
        self.assertEqual(r["window_nonempty_30s_buckets"],360)
    def test_empty_half_not_invented_even_exact_minute(self):
        r=self.run_audit(self.fixture(missing_half=True))
        self.assertEqual(r["minute_reconciliation"]["exact_ohlcv_prefix_minutes"],115)
        self.assertFalse(r["sparse_prefix_candidate_for_manual_geometry_review"])
    def test_volume_mismatch_blocks(self):
        self.assertFalse(self.run_audit(self.fixture(volume_delta=1))["sparse_prefix_candidate_for_manual_geometry_review"])
    def test_manifest_mismatch(self):
        m=self.fixture()
        for k,v in [("declared_record_count",1),("normalized_sha256","b"*64),("unlimited_request",False),("schema","ohlcv-1m"),("symbol","NQU6")]:
            with self.subTest(k=k),self.assertRaises(ValueError):self.run_audit({**m,k:v})
    def test_published_request(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertFalse(r["source_data_acquired"]);self.assertIsNone(r["quote_usd"])
        self.assertEqual(len(r["requests"]),2)
