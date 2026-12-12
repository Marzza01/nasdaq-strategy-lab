import unittest
from copy import deepcopy
from datetime import datetime,timedelta
from fede_m1_offline_risk_audit378 import audit
from fede_m1_offline_bracket import _plan_and_replay,economics
from fede_b2026_bracket_replay import Bar
from fede_2026_source_schedule import NY
from fede_2026_bound_context_review import digest
TERMS=dict(equity_usd="10000",risk_percent="0.5",commission_round_trip_usd="1.50",slippage_ticks_per_side=1)
class Risk378Tests(unittest.TestCase):
    def case(self):
        cut=datetime(2026,11,18,20,11,tzinfo=NY)
        bars=[Bar(cut+timedelta(minutes=i),100,103,97,101) for i in range(79)]
        r=_plan_and_replay(cut=cut,side=1,close_ticks=400,stop_ticks=392,target_ticks=412,terms=economics(**TERMS),bars=bars)
        return r,bars
    def test_slippage_reconciliation(self):
        r,b=self.case();a=audit(r,b,TERMS)
        self.assertEqual(a["contracts"],7)
        self.assertEqual(a["raw_gross_usd_exact"],"-28")
        self.assertEqual(a["slippage_cost_usd_exact"],"7")
        self.assertTrue(a["stop_path_verified"])
    def test_reject_tampered_terms_and_exit(self):
        r,b=self.case();bad=deepcopy(r);bad["plan"]["equity_usd_exact"]="20000";bad["plan_sha256"]=digest(bad["plan"])
        with self.assertRaises(ValueError):audit(bad,b,TERMS)
        bad=deepcopy(r);bad["scenario"]["exit_price"]+=.25
        with self.assertRaises(ValueError):audit(bad,b,TERMS)
