import unittest
from datetime import datetime, timedelta, timezone

from exclusive_portfolio_replay import (
    EXPECTED_SOURCE_SHA256, MODELS, Trade, _group_by_entry, build_report,
    load_trades, pairwise_overlap_counts, priority_sensitivity, replay_exclusive,
    trade_metrics,
)


T0 = datetime(2026, 6, 1, 13, 30, tzinfo=timezone.utc)


def trade(model, entry_minute, exit_minute, pnl, signal_minute=None):
    signal_minute = entry_minute - 1 if signal_minute is None else signal_minute
    signal = T0 + timedelta(minutes=signal_minute)
    entry = T0 + timedelta(minutes=entry_minute)
    exit_bar = T0 + timedelta(minutes=exit_minute)
    return Trade(model, "2026-06-01", signal, entry, exit_bar,
                 exit_bar + timedelta(minutes=1), 1, float(pnl), "test")


class ExclusivePortfolioTests(unittest.TestCase):
    def test_real_frozen_ledger_loads_and_reconciles(self):
        report, digest, trades = load_trades()
        self.assertEqual(report["sessions"], 132)
        self.assertEqual(len(digest), 64)
        self.assertEqual(len(trades), 2126)
        self.assertEqual(set(t.model for t in trades), set(MODELS))

    def test_real_source_model_ledgers_have_no_internal_overlaps(self):
        _, _, trades = load_trades()
        for model in MODELS:
            own = sorted((t for t in trades if t.model == model), key=lambda t: t.entry)
            for left, right in zip(own, own[1:]):
                self.assertGreaterEqual(right.entry, left.exit_exclusive)

    def test_selected_portfolio_has_no_overlapping_positions(self):
        _, _, trades = load_trades()
        selected = replay_exclusive(trades)["selected"]
        for left, right in zip(selected, selected[1:]):
            self.assertGreaterEqual(right.entry, left.exit_exclusive)

    def test_frozen_source_digest_is_pinned(self):
        _, digest, _ = load_trades()
        self.assertEqual(digest, EXPECTED_SOURCE_SHA256)

    def test_report_counts_all_sessions_and_documents_negative_months(self):
        report, digest, trades = load_trades()
        result = build_report(report, digest, trades)
        policy = result["neutral_exclusive_policy"]
        self.assertEqual(policy["total_sessions"], 132)
        self.assertEqual(policy["positive_sessions"] + policy["negative_sessions"] + policy["flat_sessions"], 132)
        self.assertEqual(len(policy["negative_months"]), 7)
        self.assertEqual(policy["positive_months"], [])
        self.assertEqual(policy["metrics"]["selected_by_model"]["C_rejection_context"], 0)
        self.assertEqual(result["fixed_priority_sensitivity_120"]["positive_net_permutations"], 0)

    def test_exit_bar_is_included_in_occupancy(self):
        item = trade(MODELS[0], 1, 1, 10)
        self.assertEqual(item.exit_exclusive, item.exit_bar_start + timedelta(minutes=1))

    def test_candidate_overlapping_open_position_is_skipped(self):
        first = trade(MODELS[0], 1, 4, 10)
        second = trade(MODELS[1], 3, 5, 20)
        result = replay_exclusive([first, second])
        self.assertEqual(result["metrics"]["selected_trades"], 1)
        self.assertEqual(result["metrics"]["skipped_while_position_open"], 1)
        self.assertEqual(result["selected"], [first])

    def test_entry_exactly_at_prior_exit_bar_end_is_allowed(self):
        first = trade(MODELS[0], 1, 4, 10)
        second = trade(MODELS[1], 5, 6, 20)
        result = replay_exclusive([first, second])
        self.assertEqual(result["metrics"]["selected_trades"], 2)

    def test_exact_simultaneous_entry_tie_rejects_all_in_neutral_policy(self):
        first = trade(MODELS[0], 1, 2, 10)
        second = trade(MODELS[1], 1, 3, 20)
        result = replay_exclusive([first, second], reject_simultaneous_ties=True)
        self.assertEqual(result["metrics"]["selected_trades"], 0)
        self.assertEqual(result["metrics"]["simultaneous_entry_tie_groups"], 1)
        self.assertEqual(result["metrics"]["skipped_trades"], 2)

    def test_priority_policy_chooses_only_predeclared_winner_for_tie(self):
        first = trade(MODELS[0], 1, 2, 10)
        second = trade(MODELS[1], 1, 3, 20)
        order = (MODELS[1], MODELS[0], *MODELS[2:])
        result = replay_exclusive([first, second], order, reject_simultaneous_ties=False)
        self.assertEqual(result["selected"], [second])
        self.assertEqual(result["metrics"]["skipped_trades"], 1)

    def test_tie_during_open_position_is_classified_as_open_position_conflict(self):
        active = trade(MODELS[0], 1, 5, 10)
        tied_a = trade(MODELS[1], 3, 6, 20)
        tied_b = trade(MODELS[2], 3, 7, 30)
        result = replay_exclusive([active, tied_a, tied_b])
        self.assertEqual(result["metrics"]["skipped_while_position_open"], 2)
        self.assertEqual(result["metrics"]["simultaneous_entry_tie_groups"], 0)

    def test_priority_order_must_be_a_permutation_of_models(self):
        with self.assertRaises(ValueError):
            replay_exclusive([], (MODELS[0],), reject_simultaneous_ties=False)

    def test_metrics_use_trade_level_profit_factor_and_closed_drawdown(self):
        rows = [
            trade(MODELS[0], 1, 1, 10),
            trade(MODELS[0], 3, 3, -5),
            trade(MODELS[0], 5, 5, 2),
        ]
        result = trade_metrics(rows)
        self.assertEqual(result["profit_factor"], 2.4)
        self.assertEqual(result["net_usd"], 7.0)
        self.assertEqual(result["max_closed_trade_drawdown_usd"], 5.0)
        self.assertEqual(result["max_consecutive_losses"], 1)

    def test_pairwise_overlap_detects_cross_model_conflicts(self):
        rows = [
            trade(MODELS[0], 1, 4, 10),
            trade(MODELS[1], 3, 5, 10),
            trade(MODELS[2], 6, 7, 10),
        ]
        overlap = pairwise_overlap_counts(rows)
        self.assertEqual(overlap[MODELS[0]][MODELS[1]], 1)
        self.assertEqual(overlap[MODELS[0]][MODELS[2]], 0)

    def test_all_120_priority_orders_are_tested_without_selecting_one(self):
        rows = [
            trade(MODELS[0], 1, 2, 10),
            trade(MODELS[1], 1, 3, -5),
            trade(MODELS[2], 5, 5, 7),
        ]
        result = priority_sensitivity(rows)
        self.assertEqual(result["permutations_tested"], 120)
        self.assertEqual(len(result["all_orders"]), 120)
        self.assertIn("no priority order is selected", result["warning"])

    def test_entry_groups_are_sorted_and_deterministic(self):
        rows = [
            trade(MODELS[1], 3, 4, 10),
            trade(MODELS[0], 1, 2, 10),
            trade(MODELS[2], 1, 3, 10),
        ]
        groups = _group_by_entry(rows)
        self.assertEqual(len(groups), 2)
        self.assertEqual(groups[0][0], T0 + timedelta(minutes=1))
        self.assertEqual(len(groups[0][1]), 2)


if __name__ == "__main__":
    unittest.main()
