import unittest
from datetime import datetime,timedelta
from copy import deepcopy
from fede_m1_offline_target_audit import audit
from fede_m1_offline_bracket import _plan_and_replay,economics
from fede_b2026_bracket_replay import Bar
from fede_2026_source_schedule import NY
TERMS=dict(equity_usd="10000",risk_percent="0.5",commission_round_trip_usd="1.50",slippage_ticks_per_side=1)
class TargetAuditTests(unittest.TestCase):
    def case(self,side):
        cut=datetime(2026,10,5,20,8,tzinfo=NY)
        bars=[Bar(cut+timedelta(minutes=i),100,113 if side==1 else 101,99 if side==1 else 87,100) for i in range(82)]
        r=_plan_and_replay(cut=cut,side=side,close_ticks=400,stop_ticks=400-side*75,target_ticks=400+side*50,terms=economics(**TERMS),bars=bars)
        return r,bars
    def test_both_directions(self):
        for side in (1,-1):
            r,b=self.case(side);z=audit(r,b,TERMS)
            self.assertEqual(z["net_usd"],22.5)
            self.assertEqual(z["raw_gross_usd_exact"],"25")
            self.assertEqual(z["slippage_cost_usd_exact"],"1")
            self.assertTrue(z["target_path_verified"])
    def test_stop_conflict_and_tampered_cost(self):
        r,b=self.case(1)
        b[0]=Bar(b[0].start,100,113,80,100)
        with self.assertRaises(ValueError):audit(r,b,TERMS)
        r,b=self.case(1);bad=deepcopy(r);bad["scenario"]["commission_round_trip_usd"]=0
        with self.assertRaises(ValueError):audit(bad,b,TERMS)
