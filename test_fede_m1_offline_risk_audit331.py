import unittest
from copy import deepcopy
from datetime import datetime,timedelta
from fede_m1_offline_risk_audit331 import audit
from fede_m1_offline_bracket import _plan_and_replay,economics
from fede_b2026_bracket_replay import Bar
from fede_2026_source_schedule import NY
CUT=datetime(2026,10,14,20,12,tzinfo=NY)
TERMS=dict(equity_usd="10000",risk_percent="0.5",commission_round_trip_usd="1.50",slippage_ticks_per_side=1)
class RiskAuditTests(unittest.TestCase):
    def run_case(self,stop=392):
        bars=[Bar(CUT+timedelta(minutes=i),100,103,97,101) for i in range(78)]
        r=_plan_and_replay(cut=CUT,side=1,close_ticks=400,stop_ticks=stop,target_ticks=412,terms=economics(**TERMS),bars=bars)
        return r,bars
    def test_rejected_unit_risk(self):
        r,b=self.run_case(300)
        a=audit(r,[],TERMS)
        self.assertEqual(a["contracts"],0)
        self.assertGreater(a["minimum_contract_budget_shortfall_usd"],0)
    def test_stop_and_tampering(self):
        r,b=self.run_case()
        a=audit(r,b,TERMS)
        self.assertTrue(a["stop_path_verified"])
        self.assertTrue(a["exit_bar_target_also_touched"])
        bad=deepcopy(r);bad["scenario"]["net_usd"]+=1
        with self.assertRaises(ValueError):audit(bad,b,TERMS)
        bad=deepcopy(r);bad["scenario"]["exit_price"]+=.25
        with self.assertRaises(ValueError):audit(bad,b,TERMS)
