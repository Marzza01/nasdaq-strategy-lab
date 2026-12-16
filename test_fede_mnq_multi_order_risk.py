import unittest
from copy import deepcopy
from datetime import timedelta
from fractions import Fraction as F
from itertools import permutations, product
from fede_mnq_multi_order_risk import review
from fede_2026_bound_context_review import digest
from test_fede_partial_entry_review import fixture, event


def order(oid, side, start, end=None, qty=1):
    q=fixture()
    q['order'].update(type='market',limit_price=None,contracts=qty)
    q['risk'].update(initial_stop=100-side*5,estimated_exit_fee_per_contract='0.5',estimated_exit_slippage_ticks=1)
    q['events']=[event(start,'entry',100,qty,'0.5')]
    if end is not None:q['events'].append(event(end,'exit',100+side*2,qty,'0.5'))
    for e in q['events']:e['fill_id']=oid+'-'+e['fill_id']
    return dict(trade_id='trade-'+oid,order_id=oid,side=side,**{k:q[k] for k in ('order','events','risk')})


def run(*orders):
    return review(as_of=fixture()['as_of'],account_scope='declared-account',orders=list(orders))


class MultiOrderRiskTests(unittest.TestCase):
    def test_sequential_overlap_and_no_netting(self):
        a=order('a',1,1,3);b=order('b',-1,4,6)
        r=run(a,b);self.assertEqual(r['peak_gross_risk_lower_usd_exact'],'23/2')
        self.assertEqual(r['sum_of_individual_peaks_usd_exact'],'23')
        self.assertEqual(r['cumulative_entry_risk_usd_exact'],'23')
        r=run(a,order('b',-1,2,6));self.assertEqual(r['peak_gross_risk_upper_usd_exact'],'23')
        self.assertEqual(r['open_gross_risk_usd_exact'],'0');self.assertFalse(r['offsetting_positions_netted'])
        self.assertIsNone(r['remaining_account_risk_budget_usd']);self.assertIsNone(r['actual_trade_count'])

    def test_same_clock_peak_bounds_exhaustive(self):
        for sides,qty in product(product((-1,1),repeat=3),(1,2,3)):
            q=[order('a',sides[0],1,3,qty),order('b',sides[1],3,5,2),order('c',sides[2],3,None,1)]
            before=deepcopy(q);r=run(*q);self.assertEqual(q,before)
            g=next(g for g in r['timeline'] if len(g['events'])==3)
            peaks=[]
            for seq in permutations(g['events']):
                x=F(g['before_usd_exact']);peak=x
                for e in seq:
                    x+=F(e['delta_usd_exact']);peak=max(peak,x)
                peaks.append(peak);self.assertEqual(x,F(g['after_usd_exact']))
            self.assertEqual(F(g['group_peak_lower_usd_exact']),min(peaks))
            self.assertEqual(F(g['group_peak_upper_usd_exact']),max(peaks))
            self.assertTrue(g['same_clock_order_unresolved'])
            self.assertEqual(r,run(*reversed(q)))
            self.assertEqual(r['review_sha256'],digest({k:v for k,v in r.items() if k!='review_sha256'}))

    def test_pending_and_retrospective(self):
        a=order('a',1,1,None);a['order']['contracts']=3
        a['events'][0]['fill']['known_at']+=timedelta(seconds=4)
        b=order('b',1,2,None);b['events']=[]
        r=run(a,b)
        self.assertEqual(r['unfilled_order_quantity'],3)
        self.assertEqual(r['open_gross_risk_usd_exact'],'23/2')
        self.assertTrue(r['retrospective_event_time_not_knowledge_time'])
        self.assertFalse(r['pending_order_risk_included']);self.assertFalse(r['account_coverage_verified'])
        self.assertFalse(r['realized_profits_credited_to_budget']);self.assertFalse(r['slot_released_by_exit'])

    def test_invalid_identity_and_inputs(self):
        a=order('a',1,1,3);b=order('b',-1,2,4)
        with self.assertRaises(ValueError):run()
        with self.assertRaises(ValueError):run(a,a)
        for key in ('trade_id','order_id'):
            q=deepcopy(b);q[key]=a[key]
            with self.assertRaises(ValueError):run(a,q)
        q=deepcopy(b);q['events'][0]['fill_id']=a['events'][0]['fill_id']
        with self.assertRaisesRegex(ValueError,'Duplicate fill'):run(a,q)
        q=deepcopy(b);q['events'][0]['fill']['contracts']=2
        with self.assertRaises(ValueError):run(a,q)
        with self.assertRaises(ValueError):review(as_of=fixture()['as_of'],account_scope='',orders=[a])

if __name__=='__main__':unittest.main()
