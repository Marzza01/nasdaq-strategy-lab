import unittest,tempfile
from pathlib import Path
import pandas as pd
from fede_nt_historical_tick_intake474 import parse,audit,plan,START,END,hash_file
class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)/"MNQ 09-26.Last.txt";self.b=self.p.with_name("baseline.csv")
        t=pd.date_range(START,END,freq="30s",inclusive="left")
        self.p.write_text("".join(x.strftime("%Y%m%d %H%M%S")+" 0000001;100.25;2\n" for x in t),encoding="utf-8")
        pd.DataFrame([dict(timestamp=x.isoformat(),open=100.25,high=100.25,low=100.25,close=100.25,volume=4) for x in t[::2]]).to_csv(self.b,index=False)
        self.q=dict(symbol="MNQU6",provider="synthetic",permission_ref="synthetic",delivery_ref="synthetic",clock_basis="platform_tick_clock_unknown",format="100ns",input_sha256=hash_file(self.p),start=START.isoformat(),end=END.isoformat(),declared_rows=360)
    def test_exact_prefix(self):
        r=audit(self.p,self.q,self.b);self.assertTrue(r["geometry_prefix_available"]);self.assertEqual(r["coverage"]["15"]["prefix_observed"],230);self.assertEqual(r["minute_reconciliation"]["exact_ohlcv_minutes"],180);self.assertFalse(r["provider_authenticated"])
    def test_gap_and_hash(self):
        lines=self.p.read_text().splitlines();self.p.write_text("\n".join(lines[1:])+"\n")
        with self.assertRaisesRegex(ValueError,"hash"):audit(self.p,self.q,self.b)
        self.q.update(input_sha256=hash_file(self.p),declared_rows=359)
        self.assertFalse(audit(self.p,self.q,self.b)["geometry_prefix_available"])
    def test_equal_and_order(self):
        self.p.write_text("20260820 120000;100.25;1\n20260820 120000;100.50;2\n")
        x=parse(self.p,"second");self.assertEqual(list(x.price),[401,402]);self.assertEqual(x.index.duplicated().sum(),1)
        self.p.write_text("20260820 120001;100.25;1\n20260820 120000;100.50;2\n")
        with self.assertRaises(ValueError):parse(self.p,"second")
    def test_plan(self):
        self.assertEqual([x["inside_documented_90_day_replay_limit"] for x in plan()["source_dates"]],[False,False,False,True]);self.assertFalse(plan()["new_data_acquired"])
