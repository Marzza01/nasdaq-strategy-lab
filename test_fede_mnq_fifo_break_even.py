import unittest
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from fede_mnq_fifo_break_even import review
from fede_mnq_break_even_review import review as single
from test_fede_partial_entry_review import fixture, event


class FifoBreakEvenTests(unittest.TestCase):
    def test_interleaved_fifo(self):
        q=fixture();q['reported_stop_ticks']=404;before=deepcopy(q);r=review(**q)
        self.assertEqual(q,before)
        self.assertEqual(r['lots'],[dict(fill_id='3',price_ticks=404,remaining=1,fee_per_contract_usd_exact='1/2')])
        self.assertEqual(r['closed_net_usd_exact'],'21/2')
        self.assertEqual(r['weighted_entry_ticks_exact'],'404')
        self.assertEqual(r['residual']['comparator_stop_ticks'],407)
        self.assertEqual(r['whole_trade']['comparator_stop_ticks'],386)
        self.assertFalse(r['realized_profit_releases_budget'])

    def test_multi_price_grid(self):
        for side,n,exit_qty,fee,slip in product((-1,1),(2,3,5),(0,1),('0','0.25','0.9'),(0,1,3)):
            q=fixture();q['side']=side;q['order'].update(type='market',limit_price=None,contracts=n+2)
            q['risk'].update(initial_stop=100-side*10,estimated_exit_fee_per_contract=fee,estimated_exit_slippage_ticks=slip)
            q['events']=[event(1,'entry',100,n,'1'),event(2,'entry',100+side*0.25,2,'0.5')]
            if exit_qty:q['events'].append(event(3,'exit',100+side*2,exit_qty,'0.25'))
            q['reported_stop_ticks']=400
            r=review(**q);remaining=n+2-exit_qty;basis=400*(n-exit_qty)+(400+side)*2
            paid=F(n-exit_qty,n)+F(1,2);credit=F(0) if not exit_qty else F(4)-F(1,n)-F(1,4)
            self.assertEqual(r['weighted_entry_ticks_exact'],str(F(basis,remaining)))
            for key,c in [('residual',F(0)),('whole_trade',credit)]:
                stop=r[key]['comparator_stop_ticks']
                def value(s):return F(side*(remaining*(s-side*slip)-basis),2)-paid-F(fee)*remaining+c
                self.assertGreaterEqual(value(stop),0);self.assertLess(value(stop-side),0)
                self.assertEqual(r[key]['modeled_net_usd_exact'],str(value(stop)))
            self.assertFalse(r['execution_authorized'])

    def test_single_entry_parity_and_flat(self):
        for side in (-1,1):
            q=fixture();q['side']=side;q['order'].update(type='market',limit_price=None,contracts=4)
            q['risk']['initial_stop']=100-side*5
            q['events']=[event(1,'entry',100,4,'2'),event(2,'exit',100+side*2,2,'1')]
            q['reported_stop_ticks']=400;r=review(**q)
            s=single(side=side,entry_ticks=400,remaining_contracts=2,closed_net=F(r['closed_net_usd_exact']),unallocated_entry_fee=F(1),reported_stop_ticks=400,exit_fee_per_contract=F(1,2),exit_slippage_ticks=1)
            for key in ('residual','whole_trade'):self.assertEqual(r[key]['comparator_stop_ticks'],s[key]['comparator_stop_ticks'])
            q['events'].append(event(3,'exit',100+side*3,2));q['reported_stop_ticks']=None;r=review(**q)
            self.assertIsNone(r['residual']);self.assertIsNone(r['whole_trade']);self.assertEqual(r['lots'],[])
        q=fixture();q['reported_stop_ticks']=None
        with self.assertRaises(ValueError):review(**q)
        q['events']=[];q['reported_stop_ticks']=400
        with self.assertRaises(ValueError):review(**q)

if __name__=='__main__':unittest.main()
