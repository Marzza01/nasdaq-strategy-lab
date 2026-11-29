import unittest

from ab_stability_audit import (
    MODELS, load_source, flatten_model, metrics, by_month, by_direction,
    build_outputs,
)


class ABStabilityAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, cls.digest = load_source()
        cls.outputs = build_outputs(cls.report)

    def test_source_is_frozen_132_session_exploratory_report(self):
        self.assertEqual(self.report["sessions"], 132)
        self.assertEqual(len(self.digest), 64)
        self.assertIn("exploratory", self.report["status"])

    def test_only_a_and_b_proxies_are_audited(self):
        self.assertEqual(MODELS, ("A_migration_breakout", "A_value_rejection", "B_refined_baseline"))

    def test_ledger_reconciles_to_source_summary(self):
        for model in MODELS:
            trades = flatten_model(self.report, model)
            self.assertEqual(len(trades), self.report["summary"][model]["trades"])
            self.assertAlmostEqual(sum(t["net"] for t in trades), self.report["summary"][model]["net_usd"])

    def test_ledger_is_chronological_and_next_bar(self):
        from datetime import datetime
        for model in MODELS:
            for session in self.report["ledgers"][model]:
                previous_exit = None
                for trade in session["ledger"]:
                    signal = datetime.fromisoformat(trade["signal"])
                    entry = datetime.fromisoformat(trade["entry"])
                    exit_ = datetime.fromisoformat(trade["exit"])
                    self.assertEqual((entry - signal).total_seconds(), 60)
                    self.assertLessEqual(entry, exit_)
                    if previous_exit is not None:
                        self.assertGreater(signal, previous_exit)
                    previous_exit = exit_

    def test_monthly_ledger_reconciles_and_directional_splits_are_complete(self):
        _, monthly, direction, monthly_direction, _, _ = self.outputs
        self.assertEqual(len(monthly), 21)
        self.assertEqual(len(direction), 6)
        self.assertEqual(len(monthly_direction), 42)
        for row in monthly:
            source = self.report["monthly"][row["month"]][row["model"]]
            self.assertEqual(row["trades"], source["trades"])
            self.assertEqual(row["net_usd"], source["net_usd"])

    def test_a_migration_is_negative_in_every_month_and_both_directions(self):
        trades = flatten_model(self.report, "A_migration_breakout")
        self.assertTrue(all(value["net_usd"] < 0 for value in by_month(trades).values()))
        self.assertLess(by_direction(trades)["long"]["net_usd"], 0)
        self.assertLess(by_direction(trades)["short"]["net_usd"], 0)

    def test_a_rejection_only_has_one_positive_month_and_both_sides_lose(self):
        trades = flatten_model(self.report, "A_value_rejection")
        positive = [month for month, value in by_month(trades).items() if value["net_usd"] > 0]
        self.assertEqual(positive, ["2026-10"])
        self.assertLess(by_direction(trades)["long"]["net_usd"], 0)
        self.assertLess(by_direction(trades)["short"]["net_usd"], 0)

    def test_b_refined_baseline_is_negative_in_every_month_and_both_directions(self):
        trades = flatten_model(self.report, "B_refined_baseline")
        self.assertTrue(all(value["net_usd"] < 0 for value in by_month(trades).values()))
        self.assertLess(by_direction(trades)["long"]["net_usd"], 0)
        self.assertLess(by_direction(trades)["short"]["net_usd"], 0)

    def test_metrics_calculate_profit_factor_drawdown_and_loss_streak(self):
        rows = [
            {"net": 10, "side": 1}, {"net": -5, "side": -1},
            {"net": -5, "side": -1}, {"net": 20, "side": 1},
        ]
        result = metrics(rows)
        self.assertEqual(result["profit_factor"], 3.0)
        self.assertEqual(result["closed_trade_drawdown_usd"], 10.0)
        self.assertEqual(result["max_consecutive_losses"], 2)

    def test_leave_one_month_out_and_cost_stress_are_reproducible(self):
        summaries, monthly, direction, monthly_direction, leave, cost = self.outputs
        self.assertEqual(len(leave), 21)
        self.assertEqual(len(cost), 15)
        for row in cost:
            base = summaries[row["model"]]["net_usd"]
            count = summaries[row["model"]]["trades"]
            self.assertAlmostEqual(row["net_usd"], base - row["extra_round_trip_cost_usd"] * count, places=2)


if __name__ == "__main__":
    unittest.main()
