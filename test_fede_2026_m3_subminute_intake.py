import csv,json,tempfile,unittest
from pathlib import Path
import pandas as pd
from fede_2026_m3_subminute_intake import START,CUT,END,audit_csv,read_normalized,aggregate,build,PUBLIC

class IntakeTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name)
        self.source=self.root/"raw.csv";self.baseline=self.root/"base.csv"
    def make(self,seconds=30,slots=None,missing=(),offset=0,volume=10):
        count=int((CUT-START).total_seconds())//seconds if slots is None else slots
        with self.source.open("w",newline="") as f:
            w=csv.writer(f);w.writerow(["timestamp","raw_symbol","open","high","low","close","volume"])
            for i in range(count):
                if i not in missing:w.writerow([(START+pd.Timedelta(seconds=i*seconds)).isoformat(),"MNQU6",100,101,99,100.25,volume])
        with self.baseline.open("w",newline="") as f:
            w=csv.writer(f);w.writerow(["timestamp","open","high","low","close","volume"])
            for i in range(115):
                w.writerow([(START+pd.Timedelta(minutes=i)).isoformat(),100+offset,101+offset,99+offset,100.25+offset,volume*60//seconds])
    def run_audit(self,seconds=30):
        return audit_csv(path=self.source,symbol="MNQU6",seconds=seconds,provider="synthetic",delivery_ref="fixture",baseline=self.baseline)
    def test_exact_prefix_30s_and_no_authorization(self):
        self.make()
        r=self.run_audit()
        self.assertTrue(r["strict_prefix_geometry_available"])
        self.assertEqual(r["fully_observed_30s_prefix_buckets"],230)
        self.assertEqual(r["minute_reconciliation"]["exact_ohlcv_prefix_minutes"],115)
        self.assertFalse(r["source_trigger_adjudicated"]);self.assertFalse(r["execution_authorized"])
    def test_ten_second_aggregation(self):
        self.make(10)
        self.assertTrue(self.run_audit(10)["strict_prefix_geometry_available"])
    def test_one_second_aggregation(self):
        self.make(1)
        self.assertTrue(self.run_audit(1)["strict_prefix_geometry_available"])
    def test_sparse_no_imputation(self):
        self.make(10,missing=(1,2,3))
        r=self.run_audit(10)
        self.assertEqual(r["observed_input_rows"],687)
        self.assertEqual(r["fully_observed_30s_prefix_buckets"],228)
        self.assertFalse(r["strict_prefix_geometry_available"])
        self.assertTrue(r["missing_input_slots_not_imputed"])
    def test_price_basis_mismatch_not_adjusted(self):
        self.make(offset=1)
        r=self.run_audit()
        self.assertEqual(r["minute_reconciliation"]["exact_ohlc_minutes"],0)
        self.assertFalse(r["strict_prefix_geometry_available"])
        self.assertFalse(r["minute_reconciliation"]["offset_applied"])
    def test_empty_file(self):
        self.make(slots=0)
        r=self.run_audit()
        self.assertEqual(r["observed_30s_buckets"],0)
        self.assertFalse(r["strict_prefix_geometry_available"])
    def test_wrong_contract_and_duplicate(self):
        self.make(slots=2)
        with self.assertRaisesRegex(ValueError,"contract"):read_normalized(self.source,"NQU6",30)
        lines=self.source.read_text().splitlines()
        self.source.write_text(chr(10).join(lines+[lines[-1]])+chr(10))
        with self.assertRaisesRegex(ValueError,"Duplicate"):self.run_audit()
    def test_invalid_raw_fields(self):
        self.make(slots=1)
        text=self.source.read_text()
        for modified in (text.replace("100,101","100.01,101"),text.replace(",10"+chr(10),",0"+chr(10)),text.replace("12:00:00+00:00","12:00:01+00:00"),text.replace("+00:00","")):
            self.source.write_text(modified)
            with self.assertRaises(ValueError):self.run_audit()
    def test_actual_inventory(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["overlapping_inventory_files"],0)
        self.assertFalse(r["new_dataset_downloaded"])
