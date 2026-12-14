"""Exact admission tests for all M3 native-data routes, synthetic only."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import pandas as pd

from fede_2026_m3_subminute_intake import (START,CUT,END,quarter,vol,
    audit_csv,hash_file,reconcile)
from fede_m3_sparse_intake import request as sparse_request
from fede_m3_intake_handoff506 import prepare

BAD_PRICE="100.25000000000000000000000000000001"
BAD_VOLUME="4.00000000000000000000000000000001"


class ExactM3IntakeTests(unittest.TestCase):
    def setUp(self):
        d=TemporaryDirectory();self.addCleanup(d.cleanup)
        self.root=Path(d.name)
        self.raw=self.root/"raw.csv"
        self.base=self.root/"baseline.csv"
        self.tick=self.root/"Last.txt"
        self.times=pd.date_range(START,CUT,freq="30s",inclusive="left")

    def baseline(self, price="100.25", volume="4"):
        with self.base.open("w",newline="") as f:
            w=csv.writer(f);w.writerow(("timestamp","open","high","low","close","volume"))
            for t in self.times[::2]:w.writerow((t.isoformat(),price,price,price,price,volume))

    def delivery(self, route, price="100.25", volume="2"):
        common=dict(route=route,permission_ref="synthetic",provenance="synthetic_test")
        if route=="nt_last_ticks":
            self.tick.write_text("".join(t.strftime("%Y%m%d %H%M%S")+";"+price+";"+volume+"\n" for t in self.times))
            d=dict(symbol="MNQU6",provider="synthetic",permission_ref="synthetic",delivery_ref="fixture",
                   clock_basis="platform_tick_clock_unknown",format="second",input_sha256=hash_file(self.tick),
                   start=START.isoformat(),end=END.isoformat(),declared_rows=len(self.times))
            return self.tick,dict(common,delivery=d)
        with self.raw.open("w",newline="") as f:
            w=csv.writer(f);w.writerow(("timestamp","raw_symbol","open","high","low","close","volume"))
            for t in self.times:w.writerow((t.isoformat(),"MNQU6",price,price,price,price,volume))
        h=hash_file(self.raw)
        if route=="dense_csv":
            d=dict(symbol="MNQU6",seconds=30,provider="synthetic",delivery_ref="fixture",input_sha256=h)
        else:
            d=sparse_request("MNQU6");d.pop("symbols")
            d.update(symbol="MNQU6",provider="Databento",delivery_ref="fixture",normalized_sha256=h,
                original_delivery_sha256="0"*64,declared_record_count=len(self.times),unlimited_request=True)
        return self.raw,dict(common,delivery=d)

    def test_exact_parser_ignores_decimal_context_rounding(self):
        self.assertEqual(quarter("100.25"),401)
        self.assertEqual(vol("4.000"),4)
        for x in (BAD_PRICE,"100.25000000000000000000000000000000"+"1","NaN","Infinity","0.01",True):
            with self.subTest(price=x),self.assertRaises(ValueError):quarter(x)
        for x in (BAD_VOLUME,"1.000000000000000000000000000001","NaN",0,True):
            with self.subTest(volume=x),self.assertRaises(ValueError):vol(x)

    def test_all_routes_admit_exact_synthetic_prefix(self):
        self.baseline()
        for route in ("dense_csv","sparse_1s","nt_last_ticks"):
            with self.subTest(route=route):
                path,m=self.delivery(route)
                r=prepare(path,m,self.base)
                self.assertEqual(len(r["tape"]["bars"]),230)
                self.assertEqual(len(r["minute_context"]),115)
                self.assertTrue(r["prefix_volume_reconciled"])
                self.assertFalse(r["source_contract_authenticated"])
                self.assertFalse(r["execution_authorized"])

    def test_all_routes_reject_off_tick_baseline(self):
        for price in ("100.2500000001",BAD_PRICE):
            self.baseline(price=price)
            for route in ("dense_csv","sparse_1s","nt_last_ticks"):
                with self.subTest(route=route,price=price),self.assertRaises(ValueError):
                    path,m=self.delivery(route)
                    prepare(path,m,self.base)

    def test_all_routes_reject_fractional_baseline_volume(self):
        self.baseline(volume=BAD_VOLUME)
        for route in ("dense_csv","sparse_1s","nt_last_ticks"):
            with self.subTest(route=route),self.assertRaises(ValueError):
                path,m=self.delivery(route)
                prepare(path,m,self.base)

    def test_all_routes_reject_raw_price_rounded_by_old_parser(self):
        self.baseline()
        for route in ("dense_csv","sparse_1s","nt_last_ticks"):
            with self.subTest(route=route),self.assertRaises(ValueError):
                path,m=self.delivery(route,price=BAD_PRICE)
                prepare(path,m,self.base)

    def test_volume_overflow_rejected_before_aggregation(self):
        self.baseline()
        for route in ("dense_csv","sparse_1s","nt_last_ticks"):
            with self.subTest(route=route),self.assertRaisesRegex(ValueError,"Total volume"):
                path,m=self.delivery(route,volume=str(2**62))
                prepare(path,m,self.base)

    def test_dense_standalone_audit_pins_baseline_through_read(self):
        self.baseline()
        path,_=self.delivery("dense_csv")
        def changed(frame,base):
            r=reconcile(frame,base)
            self.base.write_bytes(self.base.read_bytes()+b"\n")
            return r
        with patch("fede_2026_m3_subminute_intake.reconcile",side_effect=changed):
            with self.assertRaisesRegex(ValueError,"Input changed"):
                audit_csv(path=path,symbol="MNQU6",seconds=30,provider="synthetic",
                          delivery_ref="fixture",baseline=self.base)


if __name__=="__main__":
    unittest.main()
