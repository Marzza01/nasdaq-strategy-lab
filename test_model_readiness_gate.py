import unittest
from model_readiness_gate import build_readiness_report


def fixture_reports():
    cross = {
        "sessions": 132,
        "model_metrics": {
            "A_migration_breakout": {"trade_equivalents": 827, "net_usd": -4526, "session_profit_factor": 0.477, "positive_sessions": 50},
            "A_value_rejection": {"trade_equivalents": 699, "net_usd": -2929, "session_profit_factor": 0.567, "positive_sessions": 52},
            "B_refined_baseline": {"trade_equivalents": 518, "net_usd": -5145.5, "session_profit_factor": 0.348, "positive_sessions": 44},
            "C_migration_context": {"trade_equivalents": 61, "net_usd": -485.5, "session_profit_factor": 0.627, "positive_sessions": 19},
            "C_rejection_context": {"trade_equivalents": 21, "net_usd": 18, "session_profit_factor": 1.043, "positive_sessions": 9},
        },
    }
    hybrid = {"models": {
        "C_migration_context": {
            "metrics": {"trades": 61, "wins": 22, "losses": 39, "net_usd": -485.5, "profit_factor": 0.703602, "win_rate_pct": 36.07, "break_even_additional_cost_per_trade_usd": -7.959},
            "months_with_profit": 2, "months_with_loss": 5, "top_two_positive_months_share_pct": 100.0,
        },
        "C_rejection_context": {
            "metrics": {"trades": 21, "wins": 9, "losses": 12, "net_usd": 18, "profit_factor": 1.035714, "win_rate_pct": 42.86, "break_even_additional_cost_per_trade_usd": 0.8571},
            "months_with_profit": 3, "months_with_loss": 4, "top_two_positive_months_share_pct": 91.92,
        },
    }}
    fabio = {
        "files_scanned": 2, "valid_filename_dates": ["2026-11-09"],
        "distinct_iso_weeks": ["202646"], "valid_same_contract_pairs": 1,
        "multiweek_orderflow_research_ready": False,
    }
    fede_replay = {
        "input_rows": 423, "ready_specs": 0, "scenarios_executed": 0,
        "historical_replay_executed": False, "data_quality": {"status": "PASS", "rows": 181440},
    }
    fede_boundary = {
        "cases": 7, "boundary_alignment_pass": 7,
        "manual_adjudications": 0, "historical_replay_executed": False,
    }
    return cross, hybrid, fabio, fede_replay, fede_boundary


class ModelReadinessGateTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture_reports()

    def test_no_proxy_is_promoted_when_in_sample_net_is_negative(self):
        report = build_readiness_report(*self.data)
        self.assertEqual(report["status"], "research_only_no_model_promoted")
        self.assertFalse(report["promotion_eligible"])
        self.assertFalse(report["live_trading_authorized"])
        for model in report["ohlcv_proxy_models"]:
            if model["net_usd"] < 0:
                self.assertFalse(model["promotion_eligible"])
                self.assertEqual(model["status"], "blocked_negative_in_sample_net")

    def test_small_positive_mixto_variant_fails_sample_and_cost_screens(self):
        report = build_readiness_report(*self.data)
        model = next(x for x in report["hybrid_mixto_variants"] if x["name"] == "C_rejection_context")
        self.assertEqual(model["trades"], 21)
        self.assertEqual(model["net_usd"], 18.0)
        self.assertEqual(model["net_after_hypothetical_additional_cost_usd"], -3.0)
        self.assertEqual(model["status"], "research_only_small_sample_and_cost_sensitive")
        self.assertFalse(model["promotion_eligible"])
        self.assertIn("below_internal_minimum_trade_count", model["blockers"])
        self.assertIn("non_positive_after_hypothetical_cost_stress", model["blockers"])

    def test_negative_mixto_variant_remains_blocked(self):
        report = build_readiness_report(*self.data)
        model = next(x for x in report["hybrid_mixto_variants"] if x["name"] == "C_migration_context")
        self.assertEqual(model["status"], "blocked_negative_in_sample_net")
        self.assertEqual(model["net_after_hypothetical_additional_cost_usd"], -546.5)

    def test_fede_boundary_pass_is_not_manual_adjudication(self):
        report = build_readiness_report(*self.data)
        fede = report["fede_b2026"]
        self.assertEqual(fede["minute_boundary_alignment_pass"], 7)
        self.assertEqual(fede["manual_adjudications"], 0)
        self.assertEqual(fede["status"], "blocked_pending_manual_adjudication_and_numeric_specs")
        self.assertFalse(fede["promotion_eligible"])

    def test_fabio_one_session_does_not_pass_multiweek_gate(self):
        report = build_readiness_report(*self.data)
        fabio = report["fabio_orderflow"]
        self.assertEqual(fabio["valid_dated_sessions"], 1)
        self.assertEqual(fabio["distinct_iso_weeks"], 1)
        self.assertEqual(fabio["status"], "blocked_insufficient_multiweek_tick_history")
        self.assertFalse(fabio["promotion_eligible"])

    def test_cost_stress_is_configurable_and_non_negative(self):
        report = build_readiness_report(*self.data, additional_cost_per_trade_usd=0.5)
        model = next(x for x in report["hybrid_mixto_variants"] if x["name"] == "C_rejection_context")
        self.assertEqual(model["net_after_hypothetical_additional_cost_usd"], 7.5)
        with self.assertRaises(ValueError):
            build_readiness_report(*self.data, additional_cost_per_trade_usd=-0.01)

    def test_missing_evidence_fails_closed(self):
        cross, hybrid, fabio, fede_replay, fede_boundary = self.data
        del fede_boundary["manual_adjudications"]
        with self.assertRaises(ValueError):
            build_readiness_report(cross, hybrid, fabio, fede_replay, fede_boundary)


if __name__ == "__main__":
    unittest.main()
