import unittest
from fractions import Fraction as F
from itertools import product
from fede_mnq_position_economics import project


class ResidualEconomicsTests(unittest.TestCase):
    def inputs(self):
        return dict(side=1, entry_ticks=400, remaining_contracts=2,
                    closed_net=F(7, 3), unallocated_entry_fee=F(2, 3),
                    reported_stop_ticks=400, exit_fee_per_contract=F(3, 4),
                    exit_slippage_ticks=1)

    def test_partial_at_entry_is_not_cost_neutral(self):
        for side in (-1, 1):
            r = project(**dict(self.inputs(), side=side))
            self.assertEqual(r['modeled_stop_fill_ticks'], 400-side)
            self.assertEqual(F(r['residual_net_at_stop_usd_exact']), F(-19, 6))
            self.assertEqual(F(r['combined_net_at_stop_usd_exact']), F(-5, 6))
            self.assertFalse(r['execution_authorized'])
            self.assertFalse(r['stop_amendment_authorized'])

    def test_exact_projection_grid(self):
        for side, n, offset, slip, fee, closed in product(
                (-1, 1), (1, 2, 5), (-20, 0, 20), (0, 1, 3),
                (F(0), F(1, 3), F(3, 4)), (F(-5, 7), F(0), F(8, 3))):
            q = dict(self.inputs(), side=side, remaining_contracts=n,
                     reported_stop_ticks=400+side*offset, exit_slippage_ticks=slip,
                     exit_fee_per_contract=fee, closed_net=closed)
            r = project(**q)
            expected = F(n*(offset-slip), 2)-F(2, 3)-fee*n
            self.assertEqual(F(r['residual_net_at_stop_usd_exact']), expected)
            self.assertEqual(F(r['combined_net_at_stop_usd_exact']), closed+expected)
            self.assertEqual(F(r['modeled_residual_slippage_usd_exact']), F(n*slip, 2))

    def test_flat_never_projects_stop(self):
        r = project(**dict(self.inputs(), remaining_contracts=0,
                           reported_stop_ticks=None, unallocated_entry_fee=F(0)))
        self.assertEqual(r['closed_net_usd_exact'], '7/3')
        self.assertIsNone(r['combined_net_at_stop_usd_exact'])
        self.assertEqual(r['modeled_residual_exit_fee_usd_exact'], '0')

    def test_nonpositive_modeled_fill_not_promoted(self):
        r = project(**dict(self.inputs(), reported_stop_ticks=1, exit_slippage_ticks=1))
        self.assertEqual(r['projection_status'], 'nonpositive_modeled_fill_unavailable')
        self.assertIsNone(r['residual_net_at_stop_usd_exact'])

    def test_rejects_invalid_inputs(self):
        for key, value in (('side', True), ('entry_ticks', 0), ('remaining_contracts', -1),
                           ('closed_net', 0.1), ('unallocated_entry_fee', F(-1)),
                           ('reported_stop_ticks', None), ('exit_fee_per_contract', F(-1)),
                           ('exit_slippage_ticks', True)):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                project(**dict(self.inputs(), **{key: value}))
        with self.assertRaises(ValueError):
            project(**dict(self.inputs(), remaining_contracts=0, reported_stop_ticks=None))


if __name__ == '__main__':
    unittest.main()
