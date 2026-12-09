import unittest
from fede_b2026_execution_spec import size_mnq, cost_sensitivity
from fede_management_cost_review import compare_break_even_costs

class ManagementCostTests(unittest.TestCase):
    def test_strict_budget_floor(self):
        self.assertEqual(size_mnq(100,99,"399.99999999","0.5",0,0)["contracts"],0)
        self.assertEqual(size_mnq(100,99,400,0.5,0,0)["contracts"],1)
        self.assertEqual(size_mnq(100,99,"399.999999999999999999","0.5",0,0)["contracts"],0)
        row={"entry_price":"100","stop_price":"99","account_equity_usd":"399.999999999999999999","risk_percent":"0.5"}
        self.assertEqual(cost_sensitivity(row,[0],[0])[0]["contracts"],0)
    def test_exact_risk_boundaries(self):
        for risk in ("0.499999999999999999","0.700000000000000001","NaN","Infinity",True):
            with self.assertRaises(ValueError):
                size_mnq(100,99,10000,risk,0,0)
    def test_fee_and_slippage_cover(self):
        for side in (-1,1):
            r=compare_break_even_costs(actual_entry_fill=100,side=side,
                 round_trip_commission_usd="1.51",exit_slippage_ticks=1,contracts=3)
            self.assertAlmostEqual(r["nominal_entry_stop_net_usd"],-6.03)
            self.assertEqual(r["minimum_favorable_offset_ticks"],5)
            self.assertEqual(r["theoretical_cost_covering_reference"],100+side*1.25)
            self.assertAlmostEqual(r["theoretical_net_usd"],1.47)
            self.assertFalse(r["stop_amendment_authorized"])
            self.assertFalse(r["execution_authorized"])
    def test_zero_cost(self):
        r=compare_break_even_costs(actual_entry_fill=100,side=1,
            round_trip_commission_usd=0,exit_slippage_ticks=0,contracts=1)
        self.assertEqual(r["minimum_favorable_offset_ticks"],0)
        self.assertEqual(r["theoretical_net_usd"],0)
    def test_invalid_costs(self):
        base=dict(actual_entry_fill=100,side=1,round_trip_commission_usd=0,exit_slippage_ticks=0,contracts=1)
        for key,val in (("side",True),("round_trip_commission_usd",-1),("exit_slippage_ticks",0.5),("contracts",0),("actual_entry_fill",100.1)):
            with self.assertRaises(ValueError):
                compare_break_even_costs(**dict(base,**{key:val}))
