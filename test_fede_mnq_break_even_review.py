import unittest
from fractions import Fraction as F
from itertools import product
from fede_mnq_break_even_review import review
from fede_mnq_position_economics import project


def inputs(**kw):
    return dict(dict(side=1, entry_ticks=400, remaining_contracts=2, closed_net=F(7,3),
                     unallocated_entry_fee=F(2,3), reported_stop_ticks=400,
                     exit_fee_per_contract=F(3,4), exit_slippage_ticks=1), **kw)


class BreakEvenTests(unittest.TestCase):
    def test_exact_minimum_grid(self):
        for side,n,fee,credit,slip in product((-1,1),(1,2,5),(F(0),F(1,3),F(3,4)),(F(-5,7),F(0),F(8,3),F(30)),(0,1,3)):
            q=inputs(side=side,remaining_contracts=n,exit_fee_per_contract=fee,closed_net=credit,exit_slippage_ticks=slip)
            r=review(**q)
            self.assertEqual(r['reported_projection'],project(**q))
            for key,field in (('residual','residual_net_at_stop_usd_exact'),('whole_trade','combined_net_at_stop_usd_exact')):
                c=r[key];stop=c['comparator_stop_ticks'];self.assertIsNotNone(stop)
                self.assertGreaterEqual(F(c['modeled_net_usd_exact']),0)
                p=project(**dict(q,reported_stop_ticks=stop-side))
                self.assertLess(F(p[field]),0)
                self.assertEqual(c['exact_zero'],F(c['modeled_net_usd_exact'])==0)
            self.assertFalse(r['execution_authorized']);self.assertFalse(r['realized_profit_releases_budget'])
    def test_flat_and_positive_price_boundaries(self):
        r=review(**inputs(remaining_contracts=0,unallocated_entry_fee=F(0),reported_stop_ticks=None))
        self.assertIsNone(r['residual']);self.assertIsNone(r['whole_trade'])
        r=review(**inputs(side=1,entry_ticks=2,reported_stop_ticks=2,closed_net=F(100),exit_slippage_ticks=3))
        self.assertEqual(r['whole_trade']['comparator_stop_ticks'],4)
        self.assertEqual(r['reported_projection']['projection_status'],'nonpositive_modeled_fill_unavailable')
        r=review(**inputs(side=-1,entry_ticks=2,reported_stop_ticks=2,closed_net=F(-100)))
        self.assertIsNone(r['whole_trade']['comparator_stop_ticks'])
        self.assertEqual(r['whole_trade']['status'],'no_positive_price_comparator')
    def test_invalid_inputs(self):
        for key,value in (('side',True),('entry_ticks',0),('remaining_contracts',-1),('closed_net',0.1),('unallocated_entry_fee',F(-1)),('reported_stop_ticks',None),('exit_fee_per_contract',F(-1)),('exit_slippage_ticks',True)):
            with self.subTest(key=key),self.assertRaises(ValueError):review(**inputs(**{key:value}))

if __name__=='__main__':unittest.main()
