import tempfile
import unittest
from pathlib import Path
import pandas as pd
from fabio_multiday_intake import validate_tick_file,build_inventory

def write_ticks(path, symbol, start, n=4):
    ts=pd.date_range(start,periods=n,freq="s",tz="UTC")
    frame=pd.DataFrame({
        "ts":ts,"price":[100.0,100.25,100.5,100.25][:n],
        "volume":[2,3,4,2][:n],"bid_sz":[1,1,2,1][:n],
        "ask_sz":[1,2,2,1][:n],"trade_count":[1]*n,"symbol":[symbol]*n})
    frame.to_parquet(path,index=False)

class FabioMultidayIntakeTests(unittest.TestCase):
    def test_valid_dated_contract_file_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"NQZ6_2026-11-09_ticks.parquet"
            write_ticks(p,"NQZ6","2026-11-09T14:30:00Z")
            row=validate_tick_file(p)
            self.assertEqual(row["validation"],"pass")
            self.assertEqual(row["instrument"],"NQ")
            self.assertEqual(row["contract"],"Z6")
            self.assertEqual(row["rth_rows"],4)
            self.assertEqual(row["rth_delta"],1)

    def test_rejects_naive_source_timestamps(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"NQZ6_2026-11-09_ticks.parquet"
            frame=pd.DataFrame({"ts":pd.date_range("2026-11-09 14:30",periods=2,freq="s"),
                "price":[100.0,100.25],"volume":[2,2],"bid_sz":[1,1],"ask_sz":[1,1],
                "trade_count":[1,1],"symbol":["NQZ6","NQZ6"]})
            frame.to_parquet(p,index=False)
            with self.assertRaisesRegex(ValueError,"timezone-aware"):
                validate_tick_file(p)

    def test_rejects_bid_ask_volume_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"NQZ6_2026-11-09_ticks.parquet"
            write_ticks(p,"NQZ6","2026-11-09T14:30:00Z")
            d=pd.read_parquet(p);d.loc[0,"ask_sz"]=0;d.to_parquet(p,index=False)
            with self.assertRaisesRegex(ValueError,"does not reconcile"):
                validate_tick_file(p)

    def test_negative_delta_uses_signed_python_integer_arithmetic(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"NQZ6_2026-11-09_ticks.parquet"
            write_ticks(p,"NQZ6","2026-11-09T14:30:00Z")
            d=pd.read_parquet(p)
            d["bid_sz"]=d["volume"]
            d["ask_sz"]=0
            d.to_parquet(p,index=False)
            row=validate_tick_file(p)
            self.assertEqual(row["rth_delta"],-11)
            self.assertGreater(row["rth_bid_executed_volume"],row["rth_ask_executed_volume"])

    def test_rejects_fractional_contract_or_count_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"NQZ6_2026-11-09_ticks.parquet"
            write_ticks(p,"NQZ6","2026-11-09T14:30:00Z")
            d=pd.read_parquet(p);d["volume"]=d["volume"].astype(float);d.loc[0,"volume"]=2.5;d.to_parquet(p,index=False)
            with self.assertRaisesRegex(ValueError,"fractional contract/count"):
                validate_tick_file(p)

    def test_rejects_non_positive_prices(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"NQZ6_2026-11-09_ticks.parquet"
            write_ticks(p,"NQZ6","2026-11-09T14:30:00Z")
            d=pd.read_parquet(p);d.loc[0,"price"]=0;d.to_parquet(p,index=False)
            with self.assertRaisesRegex(ValueError,"non-positive trade prices"):
                validate_tick_file(p)

    def test_filename_date_coverage_excludes_other_rth_dates(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"NQZ6_2026-11-09_ticks.parquet"
            write_ticks(p,"NQZ6","2026-11-10T14:30:00Z")
            row=validate_tick_file(p)
            self.assertEqual(row["validation"],"needs_review")
            self.assertEqual(row["rth_minutes_with_prints_filename_date"],0)
            self.assertEqual(row["rth_minute_print_coverage_pct_filename_date"],0.0)
            self.assertEqual(row["rth_rows"],0)
            self.assertEqual(row["rth_contracts"],0)
            self.assertEqual(row["rth_dates"],["2026-11-10"])

    def test_rejects_filename_symbol_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"NQZ6_2026-11-09_ticks.parquet"
            write_ticks(p,"NQH7","2026-11-09T14:30:00Z")
            with self.assertRaisesRegex(ValueError,"symbol mismatch"):
                validate_tick_file(p)

    def test_pairs_nq_es_only_when_contract_codes_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            write_ticks(root/"NQZ6_2026-11-09_ticks.parquet","NQZ6","2026-11-09T14:30:00Z")
            write_ticks(root/"ESZ6_2026-11-09_ticks.parquet","ESZ6","2026-11-09T14:30:00Z")
            write_ticks(root/"NQH7_2026-11-10_ticks.parquet","NQH7","2026-11-10T14:30:00Z")
            write_ticks(root/"ESH7_2026-11-10_ticks.parquet","ESH7","2026-11-10T14:30:00Z")
            report=build_inventory(root)
            self.assertEqual(report["nq_es_pairs"],2)
            self.assertEqual(report["valid_same_contract_pairs"],2)
            self.assertTrue(report["multiple_sessions_present"])

    def test_one_day_sample_does_not_pass_multiweek_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            write_ticks(root/"NQZ6_2026-11-09_ticks.parquet","NQZ6","2026-11-09T14:30:00Z")
            write_ticks(root/"ESZ6_2026-11-09_ticks.parquet","ESZ6","2026-11-09T14:30:00Z")
            report=build_inventory(root)
            self.assertEqual(report["status"],"one_session_only_descriptive")
            self.assertFalse(report["multiweek_orderflow_research_ready"])

    def test_ignores_nonmatching_tick_filename(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"notes_ticks.parquet").write_bytes(b"not parquet and must be ignored")
            report=build_inventory(root)
            self.assertEqual(report["files_scanned"],0)
            self.assertEqual(report["ignored_tick_files"],["notes_ticks.parquet"])

if __name__=="__main__":unittest.main()
