import unittest
import numpy as np
import pandas as pd
from fede_shared_session_tick_outcome439 import simulate,one_session,build
def fixture():
    cut=pd.Timestamp("2026-11-09T14:30:00Z");n=cut.value
    b=dict(model="M1",id="x",cut=cut.isoformat(),side=1,entry=1000,stop=980,target=1040,binding_sha256="fixture")
    return b,n,cut+pd.Timedelta(seconds=10)
class OutcomeTests(unittest.TestCase):
    def test_same_timestamp_stop_priority(self):
        b,n,end=fixture()
        r=simulate(b,np.array([n,n+1,n+2,n+2]),np.array([1040,1000,1040,978]),end)
        self.assertEqual(r["exit_reason"],"stop");self.assertEqual(r["net_usd"],"-27/2")
    def test_entry_gap_rejection(self):
        b,n,end=fixture()
        r=simulate(b,np.array([n+1]),np.array([1040]),end)
        self.assertEqual(r["status"],"entry_bracket_invalid")
        b["target"]=1200
        r=simulate(b,np.array([n+1]),np.array([1100]),end)
        self.assertEqual(r["status"],"entry_risk_exceeds_budget")
    def test_entry_group_no_target_credit_and_end(self):
        b,n,end=fixture()
        r=simulate(b,np.array([n+1,n+1,n+2]),np.array([1000,979,1005]),end)
        self.assertEqual(r["exit_reason"],"stop_entry_group_conservative")
        r=simulate(b,np.array([n+1,n+2,end.value]),np.array([1000,1010,1040]),end)
        self.assertEqual(r["exit_reason"],"session_end")
        self.assertEqual(r["net_usd"],"5/2")
    def test_actual_sample(self):
        r=build()
        self.assertEqual(r["eligible_hypothetical_brackets"],2)
        self.assertLessEqual(sum(x["simulated_entry_accepted"] for x in r["one_session"]),1)
        self.assertFalse(r["source_model_certified"])
        print("ACTUAL",r["independent"],r["one_session"],r["independent_totals"],r["one_session_totals"],r["outcome_sha256"],flush=True)
    def test_ties(self):
        b,n,end=fixture()
        r=simulate(b,np.array([n+1,n+2]),np.array([1000,1040]),end)
        self.assertEqual(r["net_usd"],"35/2")
        x=dict(r,id="other",model="M3")
        self.assertTrue(all(v["status"]=="same_cut_tie_unresolved" for v in one_session([x,r])))
