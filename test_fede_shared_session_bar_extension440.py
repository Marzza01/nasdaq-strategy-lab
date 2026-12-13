import unittest
import pandas as pd
from fede_shared_session_bar_extension440 import simulate
class BarTests(unittest.TestCase):
    def test_entry_delay_and_same_bar(self):
        t=pd.Timestamp("2026-11-10T14:30:00Z")
        b=dict(model="M1",id="x",cut=t.isoformat(),binding_sha256="test",side=1,stop=980,target=1040)
        row=lambda s,o,h,l,c:dict(t=t+pd.Timedelta(seconds=s),open=o,high=h,low=l,close=c)
        r=simulate(b,[row(0,1040,1040,1040,1040),row(10,1000,1040,980,1000)])
        self.assertEqual(r["exit_reason"],"stop")
        self.assertEqual(r["net_usd"],"-25/2")
        r=simulate(b,[row(10,1000,1040,999,1000),row(20,990,1000,975,980)])
        self.assertEqual(r["exit_reason"],"stop")
        r=simulate(b,[row(10,1000,1040,999,1000),row(20,1000,1040,999,1030)])
        self.assertEqual(r["net_usd"],"35/2")
    def test_risk_recheck(self):
        t=pd.Timestamp("2026-11-10T14:30:00Z")
        b=dict(model="M1",id="x",cut=t.isoformat(),binding_sha256="test",side=-1,stop=1100,target=900)
        r=simulate(b,[dict(t=t+pd.Timedelta(seconds=10),open=990,high=1000,low=980,close=990)])
        self.assertEqual(r["status"],"entry_risk_exceeds_budget")
