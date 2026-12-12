import unittest
from copy import deepcopy
from datetime import datetime
from fede_m1_offline_risk_audit377 import audit
from fede_m1_offline_bracket import _plan_and_replay,economics
from fede_2026_source_schedule import NY
from fede_2026_bound_context_review import digest
TERMS=dict(equity_usd="10000",risk_percent="0.5",commission_round_trip_usd="1.50",slippage_ticks_per_side=1)
class Risk377Tests(unittest.TestCase):
    def case(self):
        return _plan_and_replay(cut=datetime(2026,11,24,20,17,tzinfo=NY),side=-1,close_ticks=400,stop_ticks=500,target_ticks=350,terms=economics(**TERMS),bars=[])
    def test_exact_rejection(self):
        a=audit(self.case(),[],TERMS)
        self.assertEqual(a["shortfall_usd_exact"],"5/2")
        self.assertEqual(a["structural_rr_exact"],"1/2")
        self.assertFalse(a["opening_evaluated"])
    def test_reject_tampered_terms_and_execution(self):
        r=self.case();bad=deepcopy(r);bad["plan"]["equity_usd_exact"]="20000";bad["plan_sha256"]=digest(bad["plan"])
        with self.assertRaises(ValueError):audit(bad,[],TERMS)
        bad=deepcopy(r);bad["scenario"]={}
        with self.assertRaises(ValueError):audit(bad,[],TERMS)
