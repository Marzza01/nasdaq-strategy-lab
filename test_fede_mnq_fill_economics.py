import unittest
from datetime import datetime, timedelta, timezone
from fractions import Fraction as F
from copy import deepcopy
from fede_day17_19_execution_review import review_fills
from fede_mnq_position_economics import project

T = datetime(2026, 8, 19, 13, 47, tzinfo=timezone.utc)


def fill(i, price, quantity, fee):
    t = T + timedelta(seconds=i)
    return dict(at=t, known_at=t, evidence_ref='synthetic', price=price,
                contracts=quantity, commission_usd=fee)


def scenario(side):
    return dict(as_of=T+timedelta(seconds=90), side=side,
                order=dict(type='market', requested_at=T, limit_price=None,
                           contracts=3, evidence_ref='synthetic'),
                entry_fill=fill(1, 100, 3, '1'),
                exit_fills=[fill(10, 100+side, 1, '0.1')])


class FillEconomicsTests(unittest.TestCase):
    def test_exact_partial_fees_and_stop_projection(self):
        for side in (-1, 1):
            q = scenario(side)
            before = deepcopy(q)
            r = review_fills(**q)
            self.assertEqual(q, before)
            a = r['exact_amounts']
            self.assertEqual(F(a['closed_net_usd']), F(47, 30))
            self.assertEqual(F(a['unallocated_entry_fee_usd']), F(2, 3))
            self.assertEqual(F(r['exit_rows'][0]['exact_amounts']['allocated_entry_fee_usd']), F(1, 3))
            self.assertEqual(r['closed_net_usd'], float(F(47, 30)))
            p = project(side=side, entry_ticks=400, remaining_contracts=r['remaining_contracts'],
                        closed_net=F(a['closed_net_usd']), unallocated_entry_fee=F(a['unallocated_entry_fee_usd']),
                        reported_stop_ticks=400, exit_fee_per_contract=F('0.1'), exit_slippage_ticks=1)
            self.assertEqual(F(p['combined_net_at_stop_usd_exact']), F(-3, 10))

    def test_all_fees_reconciled_when_flat(self):
        for side in (-1, 1):
            q = scenario(side)
            q['exit_fills'].append(fill(20, 100-side, 2, '0.2'))
            r = review_fills(**q)
            a = r['exact_amounts']
            self.assertEqual(r['remaining_contracts'], 0)
            self.assertEqual(F(a['paid_fees_usd']), F(13, 10))
            self.assertEqual(F(a['closed_allocated_fee_usd']), F(a['paid_fees_usd']))
            self.assertEqual(F(a['unallocated_entry_fee_usd']), F(0))
            self.assertEqual(F(a['closed_net_usd']), sum(F(x['exact_amounts']['net_closed_lot_usd']) for x in r['exit_rows']))
            self.assertEqual(F(a['closed_net_usd']), F(-33, 10))

    def test_no_exit_retains_entry_fee_and_no_realized_result(self):
        q = scenario(1)
        q['exit_fills'] = []
        r = review_fills(**q)
        self.assertEqual(r['exact_amounts']['unallocated_entry_fee_usd'], '1')
        self.assertEqual(r['exact_amounts']['closed_net_usd'], '0')
        self.assertFalse(r['execution_authorized'])

    def test_excess_exit_rejected(self):
        q = scenario(1)
        q['exit_fills'].append(fill(20, 100, 3, '0'))
        with self.assertRaises(ValueError):
            review_fills(**q)


if __name__ == '__main__':
    unittest.main()
