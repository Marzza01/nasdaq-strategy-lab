import csv
import tempfile
import unittest
from unittest.mock import patch
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

from fede_b2026_scenario_replay import (
    build_market_index, load_market_data, replay_execution_row, run_scenarios,
)


class ScenarioReplayBridgeTests(unittest.TestCase):
    def setUp(self):
        self.ifvg_patch = patch(
            'fede_b2026_execution_spec.IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026', True
        )
        self.ifvg_patch.start()
        self.addCleanup(self.ifvg_patch.stop)
        self.day = "2026-11-09"
        self.window = "ny_am_0930_1100"
        self.candidate = datetime.fromisoformat("2026-11-09T09:58:00-05:00")
        self.entry = self.candidate + timedelta(minutes=1)
        self.frame = self.make_market_frame()
        self.bar_index, self.session_index, self.index_report = build_market_index(self.frame)

    def make_market_frame(self):
        start = datetime.fromisoformat("2026-11-09T09:29:00-05:00")
        rows = []
        for i in range(91):
            ts = start + timedelta(minutes=i)
            rows.append({
                "timestamp_local": ts,
                "open": 100.0,
                "high": 100.5,
                "low": 99.5,
                "close": 100.0,
                "volume": 100,
            })
        return pd.DataFrame(rows)

    def valid_row(self):
        return {
            "event_id": f"{self.day}|{self.window}|case-1",
            "trading_date": self.day,
            "window": self.window,
            "candidate_timestamp": self.candidate.isoformat(),
            "ifvg_available_at": self.candidate.isoformat(),
            "review_status": "adjudicated_valid",
            "opportunity_model": "manipulation",
            "trade_direction": "long",
            "risk_percent": "0.5",
            "target_type_verified": "PDH",
            "source_entry_trigger": "IFVG body close",
            "source_stop_reference": "creator candle low",
            "source_break_even_rule": "disabled",
            "source_take_profit_rule": "nearest external liquidity",
            "source_video_timestamp": "14:05",
            "reviewer_notes": "Manually adjudicated with source evidence.",
            "entry_mode": "next_bar_open_assumption",
            "entry_timestamp": self.entry.isoformat(),
            "entry_price": "100.00",
            "stop_reference": "ifvg_creator_candle_extreme",
            "stop_price": "99.00",
            "target_reference": "PDH",
            "target_price": "101.00",
            "break_even_mode": "disabled",
            "break_even_trigger_timestamp": "",
            "break_even_trigger_price": "",
            "account_equity_usd": "10000",
            "commission_round_trip_usd": "1.50",
            "slippage_ticks_per_side": "1",
            "execution_status": "ready_for_scenario_replay",
        }

    def test_index_has_complete_ninety_minute_window(self):
        bars = self.session_index[(self.day, "ny_am")]
        self.assertEqual(len(bars), 90)
        self.assertEqual(bars[0].start, datetime.fromisoformat("2026-11-09T09:30:00-05:00"))
        self.assertEqual(bars[-1].start, datetime.fromisoformat("2026-11-09T10:59:00-05:00"))
        self.assertEqual(self.index_report["complete_strategy_windows"], 1)

    def test_unresolved_ifvg_definition_blocks_replay(self):
        row = self.valid_row()
        with patch('fede_b2026_execution_spec.IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026', False):
            result = replay_execution_row(row, self.bar_index, self.session_index)
        self.assertEqual(result['status'], 'blocked_invalid_execution_spec')
        self.assertIn('ifvg_definition_unresolved_for_2026', result['errors'][0])
        self.assertFalse(result['historical_replay_executed'])

    def test_unresolved_asia_candidate_is_blocked_before_replay(self):
        row = self.valid_row()
        candidate = datetime.fromisoformat("2026-11-09T08:58:00-05:00")
        row["event_id"] = f"{self.day}|asia_0800_0930|case-1"
        row["window"] = "asia_0800_0930"
        row["candidate_timestamp"] = candidate.isoformat()
        row["ifvg_available_at"] = candidate.isoformat()
        row["entry_timestamp"] = (candidate + timedelta(minutes=1)).isoformat()
        result = replay_execution_row(row, self.bar_index, self.session_index)
        self.assertEqual(result["status"], "blocked_invalid_execution_spec")
        self.assertIn("asia_window_unresolved", result["errors"][0])
        self.assertFalse(result["historical_replay_executed"])

    def test_next_bar_open_scenario_uses_verified_bar_open(self):
        # The next minute bar reaches the target.
        target_bar = self.entry + timedelta(minutes=1)
        old = self.bar_index[target_bar]
        self.bar_index[target_bar] = type(old)(old.start, old.open, 101.25, old.low, 101.0)
        bars = self.session_index[(self.day, "ny_am")]
        self.session_index[(self.day, "ny_am")] = [
            self.bar_index[b.start] for b in bars
        ]
        result = replay_execution_row(self.valid_row(), self.bar_index, self.session_index)
        self.assertEqual(result["status"], "simulated_bracket_scenario_only")
        self.assertEqual(result["entry_reference_source"], "next_1m_bar_open_verified_research_assumption")
        self.assertEqual(result["entry_reference_price"], 100.0)
        self.assertEqual(result["entry_price"], 100.25)
        self.assertEqual(result["reason"], "target")
        self.assertEqual(result["contracts"], 11)
        self.assertEqual(result["risk_budget_usd"], 50.0)
        self.assertEqual(result["estimated_risk_per_contract_usd"], 4.5)
        self.assertEqual(result["estimated_total_risk_usd"], 49.5)
        self.assertEqual(result["unused_risk_budget_usd"], 0.5)
        self.assertEqual(result["commission_per_contract_usd"], 1.5)
        self.assertEqual(result["commission_round_trip_usd"], 16.5)
        self.assertEqual(result["net_usd"], -5.5)
        self.assertTrue(result["historical_replay_executed"])
        self.assertFalse(result["live_trading_authorized"])

    def test_next_bar_open_price_mismatch_blocks(self):
        row = self.valid_row()
        row["entry_price"] = "100.25"
        result = replay_execution_row(row, self.bar_index, self.session_index)
        self.assertEqual(result["status"], "blocked_market_or_entry_evidence")
        self.assertIn("does not match the next 1m bar open", result["errors"][0])

    def test_inversion_close_uses_prior_bar_close_then_checks_opening_gap(self):
        row = self.valid_row()
        row["entry_mode"] = "inversion_close"
        row["entry_timestamp"] = self.candidate.isoformat()
        row["entry_price"] = "100.00"
        # The first post-entry bar gaps above target. Entry remains the prior close.
        old = self.bar_index[self.candidate]
        self.bar_index[self.candidate] = type(old)(old.start, 101.25, 101.5, 101.0, 101.25)
        self.session_index[(self.day, "ny_am")] = [
            self.bar_index[b.start] for b in self.session_index[(self.day, "ny_am")]
        ]
        result = replay_execution_row(row, self.bar_index, self.session_index)
        self.assertEqual(result["entry_reference_source"], "prior_1m_close_verified")
        self.assertEqual(result["entry_reference_price"], 100.0)
        self.assertEqual(result["reason"], "target_gap")
        self.assertEqual(result["exit_price"], 100.75)

    def test_inversion_close_price_mismatch_blocks(self):
        row = self.valid_row()
        row["entry_mode"] = "inversion_close"
        row["entry_timestamp"] = self.candidate.isoformat()
        row["entry_price"] = "100.25"
        result = replay_execution_row(row, self.bar_index, self.session_index)
        self.assertEqual(result["status"], "blocked_market_or_entry_evidence")
        self.assertIn("does not match the prior 1m close", result["errors"][0])

    def test_retest_only_accepts_verified_minute_boundary_price(self):
        row = self.valid_row()
        row["entry_mode"] = "retest"
        row["entry_timestamp"] = (self.candidate + timedelta(minutes=2)).isoformat()
        row["entry_price"] = "100.00"
        result = replay_execution_row(row, self.bar_index, self.session_index)
        self.assertTrue(result["entry_reference_source"].startswith("retest_boundary_verified"))

        row["entry_price"] = "100.25"
        blocked = replay_execution_row(row, self.bar_index, self.session_index)
        self.assertEqual(blocked["status"], "blocked_market_or_entry_evidence")
        self.assertIn("tick/10-second", blocked["errors"][0])

    def test_manual_break_even_is_forward_applied_on_next_bar(self):
        row = self.valid_row()
        row["target_price"] = "102.00"
        row["break_even_mode"] = "first_intermediate_swing_manual"
        row["break_even_trigger_timestamp"] = (self.entry + timedelta(minutes=1)).isoformat()
        row["break_even_trigger_price"] = "100.75"
        trigger_ts = self.entry + timedelta(minutes=1)
        old = self.bar_index[trigger_ts]
        self.bar_index[trigger_ts] = type(old)(old.start, 100.0, 100.75, 99.75, 100.5)
        stop_ts = trigger_ts + timedelta(minutes=1)
        old = self.bar_index[stop_ts]
        self.bar_index[stop_ts] = type(old)(old.start, 100.5, 100.75, 100.0, 100.25)
        self.session_index[(self.day, "ny_am")] = [
            self.bar_index[b.start] for b in self.session_index[(self.day, "ny_am")]
        ]
        result = replay_execution_row(row, self.bar_index, self.session_index)
        self.assertEqual(result["reason"], "break_even_stop")
        self.assertTrue(result["break_even_activated"])
        self.assertEqual(result["break_even_activation_at"], stop_ts.isoformat())
        self.assertLess(result["net_usd"], 0)

    def test_incomplete_window_blocks_without_repairing_missing_bar(self):
        damaged = self.frame[self.frame.timestamp_local != datetime.fromisoformat("2026-11-09T10:00:00-05:00")]
        bar_index, session_index, report = build_market_index(damaged)
        self.assertNotIn((self.day, "ny_am"), session_index)
        self.assertTrue(any(item["window"] == "ny_am" for item in report["incomplete_strategy_windows"]))
        result = replay_execution_row(self.valid_row(), bar_index, session_index)
        self.assertEqual(result["status"], "blocked_market_or_entry_evidence")
        self.assertIn("complete 90-minute", result["errors"][0])

    def test_same_window_conflicts_block_all_candidates(self):
        a = self.valid_row()
        b = dict(a)
        b["event_id"] = f"{self.day}|{self.window}|case-2"
        result = run_scenarios([a, b], self.bar_index, self.session_index)
        self.assertEqual(result["scenarios_executed"], 0)
        self.assertEqual(result["result_status_counts"], {"blocked_one_trade_per_window_conflict": 2})

    def test_no_ready_specs_does_not_run_historical_replay(self):
        row = self.valid_row()
        row["execution_status"] = "pending_manual_execution_spec"
        result = run_scenarios([row], self.bar_index, self.session_index)
        self.assertEqual(result["status"], "blocked_no_ready_execution_specs")
        self.assertFalse(result["historical_replay_executed"])

    def test_duplicate_event_ids_abort_batch(self):
        row = self.valid_row()
        result = run_scenarios([row, dict(row)], self.bar_index, self.session_index)
        self.assertEqual(result["status"], "invalid_duplicate_event_ids")
        self.assertEqual(result["scenarios_executed"], 0)

    def test_market_csv_loader_validates_ohlcv_and_tick_grid(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mnq.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=["timestamp", "open", "high", "low", "close", "volume"])
                writer.writeheader()
                writer.writerow({
                    "timestamp": "2026-11-09T14:30:00+00:00",
                    "open": "100", "high": "100.5", "low": "99.5", "close": "100", "volume": "10",
                })
            frame, report = load_market_data(path)
            self.assertEqual(report["status"], "PASS")
            self.assertEqual(report["rows"], 1)
            self.assertEqual(str(frame.timestamp_local.iloc[0].tz), "America/New_York")


    def test_market_csv_loader_rejects_empty_nonfinite_and_nonpositive_data(self):
        header = "timestamp,open,high,low,close,volume\n"
        stamp = "2026-11-09T14:30:00+00:00,"
        cases = [
            ("", "no bars"),
            (stamp + "100,100.5,99.5,100,inf\n", "nonfinite OHLCV"),
            (stamp + "100,inf,99.5,100,10\n", "nonfinite OHLCV"),
            (stamp + "100,100.5,99.5,100,-inf\n", "nonfinite OHLCV"),
            (stamp + "0,0,0,0,10\n", "nonpositive prices"),
            (stamp + "-100,-99.5,-100.5,-100,10\n", "nonpositive prices"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mnq.csv"
            for row, expected in cases:
                with self.subTest(row=row):
                    path.write_text(header + row, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, expected):
                        load_market_data(path)


    def test_direct_market_index_rejects_invalid_prices_and_geometry(self):
        base = self.frame.iloc[[0]].copy()
        cases = [
            ({"open": 0.0, "high": 0.0, "low": 0.0, "close": 0.0}, "positive"),
            ({"high": float("inf")}, "finite"),
            ({"open": 100.1}, "aligned"),
            ({"high": 99.0}, "OHLC geometry"),
        ]
        for changes, message in cases:
            with self.subTest(changes=changes):
                damaged = base.assign(**changes)
                with self.assertRaisesRegex(ValueError, message):
                    build_market_index(damaged)

    def test_market_index_rejects_subminute_and_missing_timestamps(self):
        base = self.frame.iloc[[0]].copy()
        stamp = pd.Timestamp("2026-11-09T14:30:00Z")
        for invalid in (stamp + pd.Timedelta(1, unit="ns"), stamp + pd.Timedelta(seconds=1), pd.NaT):
            with self.subTest(timestamp=invalid):
                with self.assertRaisesRegex(ValueError, "minute-aligned"):
                    build_market_index(base.assign(timestamp_local=invalid))

    def test_market_csv_loader_rejects_subminute_timestamps(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mnq.csv"
            for stamp in ("2026-11-09T14:30:01Z", "2026-11-09T14:30:00.000000001Z"):
                with self.subTest(timestamp=stamp):
                    path.write_text(
                        "timestamp,open,high,low,close,volume\n" + stamp + ",100,100.5,99.5,100,10\n",
                        encoding="utf-8",
                    )
                    with self.assertRaisesRegex(ValueError, "minute-aligned"):
                        load_market_data(path)


if __name__ == "__main__":
    unittest.main()
