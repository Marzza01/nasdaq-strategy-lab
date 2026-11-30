import copy
import unittest

from cross_model_portfolio_audit import (
    MODEL_KEYS,
    PORTFOLIO_WEIGHTS,
    build_audit,
)


def synthetic_report():
    rows = {
        "A_migration_breakout": [
            {"date": "2026-01-05", "trades": 2, "net_usd": 10},
            {"date": "2026-01-06", "trades": 1, "net_usd": -5},
            {"date": "2026-02-02", "trades": 0, "net_usd": 0},
        ],
        "A_value_rejection": [
            {"date": "2026-01-05", "trades": 1, "net_usd": -4},
            {"date": "2026-01-06", "trades": 2, "net_usd": 8},
            {"date": "2026-02-02", "trades": 1, "net_usd": -2},
        ],
        "B_refined_baseline": [
            {"date": "2026-01-05", "trades": 1, "net_usd": 3},
            {"date": "2026-01-06", "trades": 1, "net_usd": -3},
            {"date": "2026-02-02", "trades": 1, "net_usd": 3},
        ],
        "C_migration_context": [
            {"date": "2026-01-05", "trades": 0, "net_usd": 0},
            {"date": "2026-01-06", "trades": 1, "net_usd": 2},
            {"date": "2026-02-02", "trades": 1, "net_usd": -2},
        ],
        "C_rejection_context": [
            {"date": "2026-01-05", "trades": 1, "net_usd": 1},
            {"date": "2026-01-06", "trades": 0, "net_usd": 0},
            {"date": "2026-02-02", "trades": 1, "net_usd": 1},
        ],
    }
    return {
        "sessions": 3,
        "status": "synthetic_test_only",
        "chronology": "synthetic",
        "execution": {"instrument": "MNQ"},
        "session_results": rows,
    }


class CrossModelPortfolioAuditTests(unittest.TestCase):
    def test_fixed_portfolio_weights_cover_models_and_sum_to_one(self):
        for weights in PORTFOLIO_WEIGHTS.values():
            self.assertEqual(set(weights), set(MODEL_KEYS))
            self.assertAlmostEqual(sum(weights.values()), 1.0)

    def test_equal_sleeve_daily_pnl_is_weighted_model_sum(self):
        audit = build_audit(synthetic_report())
        first = audit["daily_rows"][0]
        expected = sum(first[f"{model}_net_usd"] * 0.2 for model in MODEL_KEYS)
        self.assertAlmostEqual(first["equal_five_sleeves_net_usd"], expected)

    def test_equal_family_weights_are_one_third_per_family(self):
        weights = PORTFOLIO_WEIGHTS["equal_A_B_C_families"]
        self.assertAlmostEqual(weights["A_migration_breakout"] + weights["A_value_rejection"], 1 / 3)
        self.assertAlmostEqual(weights["B_refined_baseline"], 1 / 3)
        self.assertAlmostEqual(weights["C_migration_context"] + weights["C_rejection_context"], 1 / 3)

    def test_rejects_duplicate_session_dates(self):
        report = synthetic_report()
        report["session_results"]["A_migration_breakout"].append(
            {"date": "2026-01-05", "trades": 0, "net_usd": 0}
        )
        with self.assertRaisesRegex(ValueError, "duplicate session date"):
            build_audit(report)

    def test_rejects_misaligned_model_dates(self):
        report = synthetic_report()
        report["session_results"]["C_rejection_context"].pop()
        with self.assertRaisesRegex(ValueError, "session dates do not align"):
            build_audit(report)

    def test_rejects_missing_model(self):
        report = synthetic_report()
        del report["session_results"]["B_refined_baseline"]
        with self.assertRaisesRegex(ValueError, "missing models"):
            build_audit(report)

    def test_cost_stress_is_monotonically_non_increasing(self):
        audit = build_audit(synthetic_report())
        stress = audit["portfolio_metrics"]["equal_five_sleeves"]["additional_cost_sensitivity_net_usd"]
        values = [stress[key] for key in ("0.00", "1.00", "2.00", "5.00")]
        self.assertEqual(values, sorted(values, reverse=True))

    def test_monthly_pnl_reconciles_to_portfolio_total(self):
        audit = build_audit(synthetic_report())
        total = sum(row["equal_five_sleeves_net_usd"] for row in audit["daily_rows"])
        monthly = sum(
            row["portfolios"]["equal_five_sleeves"]
            for row in audit["monthly_net_usd"].values()
        )
        self.assertAlmostEqual(total, monthly)

    def test_source_report_is_not_mutated(self):
        report = synthetic_report()
        original = copy.deepcopy(report)
        build_audit(report)
        self.assertEqual(report, original)

    def test_constant_series_correlation_is_null(self):
        report = synthetic_report()
        for model in MODEL_KEYS:
            report["session_results"][model] = [
                {"date": "2026-01-05", "trades": 0, "net_usd": 0},
                {"date": "2026-01-06", "trades": 0, "net_usd": 0},
                {"date": "2026-02-02", "trades": 0, "net_usd": 0},
            ]
        audit = build_audit(report)
        self.assertIsNone(audit["daily_pnl_correlation"][MODEL_KEYS[0]][MODEL_KEYS[1]])


if __name__ == "__main__":
    unittest.main()
