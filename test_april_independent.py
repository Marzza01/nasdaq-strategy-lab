import unittest
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import backtest as engine
import mnq_multiday as multi
from april_independent import (
    localize_marketparquet_timestamp, load_sessions, run_models, trade_metrics,
    flatten_trades,
)


class AprilIndependentAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sessions, cls.digest = load_sessions()
        cls.results = run_models(cls.sessions)

    def test_dst_conversion_uses_new_york_rules(self):
        summer = localize_marketparquet_timestamp(datetime(2026, 4, 6, 9, 30))
        winter = localize_marketparquet_timestamp(datetime(2026, 11, 9, 9, 30))
        self.assertEqual(summer, datetime(2026, 4, 6, 13, 30, tzinfo=timezone.utc))
        self.assertEqual(winter, datetime(2026, 11, 9, 14, 30, tzinfo=timezone.utc))

    def test_rejects_timezone_aware_source_timestamp(self):
        with self.assertRaisesRegex(ValueError, "naive"):
            localize_marketparquet_timestamp(datetime(2026, 4, 6, 9, 30, tzinfo=timezone.utc))

    def test_five_sessions_have_complete_120_bar_windows(self):
        self.assertEqual(list(self.sessions), [
            "2026-04-06", "2026-04-07", "2026-04-08", "2026-04-09", "2026-04-10"
        ])
        for bars in self.sessions.values():
            self.assertEqual(len(bars), 120)
            local = bars[0]["t"].astimezone(ZoneInfo("America/New_York"))
            self.assertEqual((local.hour, local.minute), (9, 30))

    def test_ohlcv_does_not_generate_orderflow_component(self):
        for bars in self.sessions.values():
            self.assertTrue(all(row[0] == 0 for row in engine.signals(bars)))

    def test_baseline_and_refined_are_causal_on_every_prefix(self):
        for bars in self.sessions.values():
            baseline = engine.signals(bars)
            refined = multi.refined(bars)
            for end in range(1, len(bars) + 1):
                self.assertEqual(engine.signals(bars[:end]), baseline[:end])
                self.assertEqual(multi.refined(bars[:end]), refined[:end])

    def test_trade_ledgers_are_next_bar_and_non_overlapping(self):
        for rows in self.results.values():
            for row in rows:
                previous_exit = None
                for trade in row["ledger"]:
                    signal = datetime.fromisoformat(trade["signal"])
                    entry = datetime.fromisoformat(trade["entry"])
                    exit_ = datetime.fromisoformat(trade["exit"])
                    self.assertEqual((entry - signal).total_seconds(), 60)
                    self.assertLessEqual(entry, exit_)
                    if previous_exit is not None:
                        self.assertGreater(signal, previous_exit)
                    previous_exit = exit_

    def test_existing_april_report_matches_refactored_runner(self):
        import json
        from pathlib import Path
        original = json.loads((Path(__file__).resolve().parent / "reports" / "april_independent.json").read_text())
        expected = {
            "baseline": "baseline_ifvg_invalidation",
            "sweep_inversion_retest": "sweep_inversion_retest",
        }
        for old, new in expected.items():
            actual = self.results[new]
            self.assertEqual(sum(x["trades"] for x in actual), original["summary"][old]["trades"])
            self.assertEqual(sum(x["wins"] for x in actual), original["summary"][old]["wins"])
            self.assertAlmostEqual(sum(x["net_usd"] for x in actual), original["summary"][old]["net_usd"], places=2)

    def test_refined_proxy_comparison_matches_132_session_source_report(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parent
        audit = json.loads((root / "reports" / "april_independent_audit.json").read_text(encoding="utf-8"))
        development = json.loads((root / "reports" / "amt_ohlcv_multiday_132.json").read_text(encoding="utf-8"))
        comparison = audit["cross_sample_comparison_same_refined_proxy"]
        april = comparison["april_2026_04_06_to_10"]
        later = comparison["development_2026_05_26_to_11_25"]
        self.assertEqual(april["trades"], sum(row["trades"] for row in self.results["sweep_inversion_retest"]))
        self.assertEqual(later["trades"], development["summary"]["B_refined_baseline"]["trades"])
        self.assertEqual(later["net_usd"], development["summary"]["B_refined_baseline"]["net_usd"])
        self.assertIn("not out-of-sample", comparison["interpretation"])

    def test_result_models_are_b_proxy_not_complete_fede(self):
        self.assertEqual(set(self.results), {"baseline_ifvg_invalidation", "sweep_inversion_retest"})

    def test_metrics_calculate_pf_drawdown_and_streak(self):
        metrics = trade_metrics([
            {"net": 10, "side": 1, "reason": "target"},
            {"net": -5, "side": -1, "reason": "stop"},
            {"net": -5, "side": -1, "reason": "stop"},
            {"net": 20, "side": 1, "reason": "target"},
        ])
        self.assertEqual(metrics["profit_factor"], 3.0)
        self.assertEqual(metrics["max_drawdown_closed_usd"], 10.0)
        self.assertEqual(metrics["max_consecutive_losses"], 2)
        self.assertEqual(metrics["long_net_usd"], 30.0)
        self.assertEqual(metrics["short_net_usd"], -10.0)

    def test_one_dollar_extra_cost_reduces_net_by_one_dollar_per_trade(self):
        base = run_models(self.sessions, cost=1.50, verify_causality=False)
        stressed = run_models(self.sessions, cost=2.50, verify_causality=False)
        for model in base:
            base_trades = flatten_trades(base[model])
            stressed_trades = flatten_trades(stressed[model])
            self.assertEqual(len(base_trades), len(stressed_trades))
            self.assertAlmostEqual(
                sum(t["net"] for t in stressed_trades),
                sum(t["net"] for t in base_trades) - len(base_trades),
                places=2,
            )


if __name__ == "__main__":
    unittest.main()
