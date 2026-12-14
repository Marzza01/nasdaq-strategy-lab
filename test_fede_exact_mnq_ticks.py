import unittest
from decimal import Decimal
from fede_b2026_execution_spec import price_ticks, size_mnq, cost_sensitivity


class ExactMNQTickTests(unittest.TestCase):
    def test_exact_grid(self):
        for value, count in [("0.25", 1), (100, 400), (100.25, 401),
                             (Decimal("100.50"), 402), ("1.0075e2", 403)]:
            with self.subTest(value=value):
                self.assertEqual(price_ticks(value, "price"), (count / 4, count))

    def test_near_grid_values_rejected(self):
        for value in ("100.000000001", "99.999999999", "100.250000000000000001",
                      "100.249999999999999999", "0.000000001"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                price_ticks(value, "price")

    def test_invalid_prices(self):
        for value in (True, False, "0", "-0.25", "NaN", "Infinity", "99.1", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                price_ticks(value, "price")

    def test_unrepresentable_price_rejected(self):
        for value in ("9007199254740992.25", "1e400"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                price_ticks(value, "price")

    def test_sizing_rejects_non_tick_entry_or_stop(self):
        for entry, stop in (("100.000000000000000001", "99"),
                            ("100", "99.000000000000000001")):
            with self.subTest(entry=entry, stop=stop), self.assertRaises(ValueError):
                size_mnq(entry, stop, 10000, "0.5", "1.5", 1)

    def test_sensitivity_preserves_decimal_inputs(self):
        row = dict(entry_price="100.000000000000000001", stop_price="99",
                   account_equity_usd="10000", risk_percent="0.5")
        with self.assertRaises(ValueError):
            cost_sensitivity(row, [1.5], [1])

    def test_valid_sizing_unchanged(self):
        row = dict(entry_price="100.00", stop_price="99.00",
                   account_equity_usd="10000", risk_percent="0.5")
        result = cost_sensitivity(row, [1.5], [1])[0]
        self.assertEqual(result["contracts"], 11)
        self.assertEqual(result["estimated_total_risk_usd"], 49.5)
        self.assertEqual(result["stop_distance_ticks"], 4)
