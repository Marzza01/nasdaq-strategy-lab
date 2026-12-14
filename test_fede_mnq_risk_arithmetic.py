import unittest
from fractions import Fraction as F
from itertools import product
from fede_mnq_risk_arithmetic import planned_risk, filled_initial_risk


class MNQRiskArithmeticTests(unittest.TestCase):
    def inputs(self):
        return dict(distance_ticks=4, equity=F(10000), risk_percent=F('0.5'),
                    entry_fee=F('0.75'), exit_fee=F('0.75'),
                    entry_slippage_ticks=1, exit_slippage_ticks=1)

    def test_legacy_and_position_formulas(self):
        for d, eq, pct, ef, xf, es, xs in product(
                (1, 4, 20, 80), (F(100), F('9999.99'), F(10000)),
                (F('0.5'), F('0.6'), F('0.7')), (F(0), F('0.75'), F('1.23')),
                (F(0), F('0.75')), (0, 1, 3), (0, 1, 4)):
            budget, stop, slip, unit, maximum = planned_risk(
                distance_ticks=d, equity=eq, risk_percent=pct, entry_fee=ef,
                exit_fee=xf, entry_slippage_ticks=es, exit_slippage_ticks=xs)
            old_unit = F(d + es + xs, 2) + ef + xf
            self.assertEqual((budget, stop, slip, unit, maximum),
                             (eq*pct/100, F(d, 2), F(es+xs, 2), old_unit, (eq*pct/100)//old_unit))
            self.assertLessEqual(maximum*unit, budget)
            self.assertGreater((maximum+1)*unit, budget)
            if es == xs:
                legacy_unit = F(d, 2) + es + ef + xf
                self.assertEqual(unit, legacy_unit)

    def test_boundary_and_zero_contracts(self):
        q = self.inputs()
        q.update(distance_ticks=20)
        self.assertEqual(planned_risk(**q)[-1], 4)
        q['equity'] = F('9999.999999999999999')
        self.assertEqual(planned_risk(**q)[-1], 3)
        q['equity'] = F(100)
        self.assertEqual(planned_risk(**q)[-1], 0)

    def test_actual_fill_replaces_entry_estimate(self):
        self.assertEqual(filled_initial_risk(distance_ticks=21, contracts=3,
            paid_entry_fee=F('2.25'), exit_fee=F('0.75'), exit_slippage_ticks=1), F('37.5'))
        self.assertEqual(filled_initial_risk(distance_ticks=30, contracts=3,
            paid_entry_fee=F('2.25'), exit_fee=F('0.75'), exit_slippage_ticks=1), F(51))

    def test_invalid_plans(self):
        for key, value in (('distance_ticks', 0), ('distance_ticks', True),
                           ('equity', F(0)), ('equity', 10000), ('risk_percent', F('0.701')),
                           ('entry_fee', F(-1)), ('exit_fee', F(-1)),
                           ('entry_slippage_ticks', True), ('exit_slippage_ticks', -1)):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                planned_risk(**dict(self.inputs(), **{key: value}))

    def test_invalid_fills(self):
        q = dict(distance_ticks=4, contracts=1, paid_entry_fee=F(1),
                 exit_fee=F(1), exit_slippage_ticks=0)
        for key, value in (('distance_ticks', 0), ('contracts', True), ('contracts', 0),
                           ('paid_entry_fee', F(-1)), ('exit_fee', 0.5),
                           ('exit_slippage_ticks', -1)):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                filled_initial_risk(**dict(q, **{key: value}))


if __name__ == '__main__':
    unittest.main()
