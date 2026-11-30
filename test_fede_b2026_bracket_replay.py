import unittest
from datetime import datetime, timedelta
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_b2026_bracket_replay import Bar, Bracket, replay_bracket, readiness


class BracketReplayTests(unittest.TestCase):
    def setUp(self):
        self.t = datetime.fromisoformat("2026-11-09T10:58:00-05:00")
        self.p = Bracket(self.t, 1, 98, 102, 1, 1.0)
        self.b = [
            Bar(self.t, 100, 101, 99, 100),
            Bar(self.t + timedelta(minutes=1), 100, 103, 99, 102),
        ]

    def be_path(self):
        t = datetime.fromisoformat("2026-11-09T10:57:00-05:00")
        bars = [
            Bar(t, 100, 100.5, 99.5, 100),
            Bar(t + timedelta(minutes=1), 100, 102.5, 99.5, 101.5),
            Bar(t + timedelta(minutes=2), 101.5, 102, 99.75, 100),
        ]
        plan = Bracket(t, 1, 98, 104, 1, 1.0, t + timedelta(minutes=1), 102)
        return plan, bars

    def test_target_costs_and_timestamps(self):
        r = replay_bracket(self.p, self.b)
        self.assertEqual(r["reason"], "target")
        self.assertEqual(r["entry_price"], 100.25)
        self.assertEqual(r["exit_price"], 101.75)
        self.assertEqual(r["net_usd"], 2.0)
        self.assertEqual(r["exit_bar_start"], self.b[1].start.isoformat())
        self.assertFalse(r["break_even_activated"])

    def test_same_bar_stop_first(self):
        b = [replace(self.b[0], high=103, low=97), self.b[1]]
        r = replay_bracket(self.p, b)
        self.assertTrue(r["ambiguous_stop_target"])
        self.assertEqual(r["reason"], "stop")
        self.assertEqual(r["net_usd"], -6)

    def test_stop_gap_not_filled_at_better_stop_price(self):
        b = [self.b[0], replace(self.b[1], open=97, low=96, high=103)]
        r = replay_bracket(self.p, b)
        self.assertEqual(r["reason"], "stop_gap")
        self.assertEqual(r["exit_price"], 96.75)

    def test_target_gap_no_improvement(self):
        b = [self.b[0], replace(self.b[1], open=103, high=104)]
        self.assertEqual(replay_bracket(self.p, b)["exit_price"], 101.75)

    def test_short(self):
        p = replace(self.p, side=-1, stop=102, target=98)
        b = [self.b[0], Bar(self.b[1].start, 100, 101, 97, 98)]
        self.assertEqual(replay_bracket(p, b)["net_usd"], 2)

    def test_window_close(self):
        b = [self.b[0], replace(self.b[1], high=101, close=100)]
        self.assertEqual(replay_bracket(self.p, b)["reason"], "window_close")

    def test_gap_at_entry_rejects_instead_of_moving_stop(self):
        self.assertEqual(
            replay_bracket(replace(self.p, stop=100), self.b)["status"],
            "not_filled_invalid_bracket_at_open",
        )

    def test_missing_or_prior_bar_rejected(self):
        for b in (
            [self.b[1]],
            self.b[:1],
            [replace(self.b[0], start=self.t - timedelta(minutes=1)), self.b[1]],
        ):
            with self.assertRaises(ValueError):
                replay_bracket(self.p, b)

    def test_bad_inputs(self):
        for p in (
            replace(self.p, stop=98.1),
            replace(self.p, side=0),
            replace(self.p, slippage_ticks_per_side=-1),
            replace(self.p, commission_round_trip_usd=float("nan")),
        ):
            with self.assertRaises(ValueError):
                replay_bracket(p, self.b)

    def test_absent_review_blocks(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "absent.csv"
            r = readiness(p)
            self.assertEqual(r["status"], "blocked_missing_review")
            self.assertFalse(r["historical_replay_executed"])

    def test_manual_be_activates_only_after_trigger_bar_and_exits_at_entry(self):
        plan, bars = self.be_path()
        r = replay_bracket(plan, bars)
        self.assertEqual(r["reason"], "break_even_stop")
        self.assertTrue(r["break_even_activated"])
        self.assertEqual(r["break_even_activation_at"], "2026-11-09T10:59:00-05:00")
        self.assertEqual(r["entry_price"], 100.25)
        self.assertEqual(r["exit_price"], 100.0)
        # A stop at entry is not net break-even after exit slippage and fees.
        self.assertEqual(r["gross_after_slippage_usd"], -0.5)
        self.assertEqual(r["net_usd"], -1.5)

    def test_manual_be_trigger_and_original_stop_same_bar_uses_original_stop(self):
        plan, bars = self.be_path()
        bars[1] = replace(bars[1], low=97.5)
        r = replay_bracket(plan, bars)
        self.assertEqual(r["reason"], "stop")
        self.assertFalse(r["break_even_activated"])
        self.assertTrue(r["break_even_trigger_touched_on_exit_bar"])

    def test_target_on_trigger_bar_exits_before_be_can_activate(self):
        plan, bars = self.be_path()
        plan = replace(plan, target=103)
        bars[1] = replace(bars[1], high=103.5)
        r = replay_bracket(plan, bars)
        self.assertEqual(r["reason"], "target")
        self.assertFalse(r["break_even_activated"])

    def test_manual_be_gap_is_filled_at_worse_open(self):
        plan, bars = self.be_path()
        bars[2] = replace(bars[2], open=99.75, high=100, low=99.5, close=99.75)
        r = replay_bracket(plan, bars)
        self.assertEqual(r["reason"], "break_even_gap")
        self.assertEqual(r["exit_price"], 99.5)
        self.assertTrue(r["break_even_activated"])

    def test_short_manual_be(self):
        t = datetime.fromisoformat("2026-11-09T10:57:00-05:00")
        plan = Bracket(t, -1, 102, 96, 1, 1.0, t + timedelta(minutes=1), 98)
        bars = [
            Bar(t, 100, 100.5, 99.5, 100),
            Bar(t + timedelta(minutes=1), 100, 100.5, 97.5, 98.5),
            Bar(t + timedelta(minutes=2), 98.5, 100, 98, 99.5),
        ]
        r = replay_bracket(plan, bars)
        self.assertEqual(r["reason"], "break_even_stop")
        self.assertEqual(r["entry_price"], 99.75)
        self.assertEqual(r["exit_price"], 100.0)
        self.assertEqual(r["net_usd"], -1.5)

    def test_be_trigger_not_touched_does_not_move_stop(self):
        plan, bars = self.be_path()
        bars[1] = replace(bars[1], high=101.75)
        bars[2] = replace(bars[2], high=101.5, low=99.5, close=100)
        r = replay_bracket(plan, bars)
        self.assertEqual(r["reason"], "window_close")
        self.assertFalse(r["break_even_activated"])

    def test_manual_be_requires_both_trigger_fields(self):
        plan, bars = self.be_path()
        with self.assertRaisesRegex(ValueError, "requires both"):
            replay_bracket(replace(plan, break_even_trigger_price=None), bars)
        with self.assertRaisesRegex(ValueError, "requires both"):
            replay_bracket(replace(plan, break_even_trigger_at=None), bars)

    def test_manual_be_trigger_must_be_after_entry(self):
        plan, bars = self.be_path()
        with self.assertRaisesRegex(ValueError, "after entry"):
            replay_bracket(replace(plan, break_even_trigger_at=plan.available_at), bars)

    def test_manual_be_trigger_must_be_between_entry_and_target(self):
        plan, bars = self.be_path()
        with self.assertRaisesRegex(ValueError, "between actual entry and target"):
            replay_bracket(replace(plan, break_even_trigger_price=104), bars)

    def test_manual_be_trigger_must_be_tick_aligned_and_in_same_window(self):
        plan, bars = self.be_path()
        with self.assertRaisesRegex(ValueError, "off-tick"):
            replay_bracket(replace(plan, break_even_trigger_price=102.1), bars)
        with self.assertRaisesRegex(ValueError, "same window"):
            replay_bracket(replace(plan, break_even_trigger_at=datetime.fromisoformat("2026-11-09T11:01:00-05:00")), bars)


    def test_explicit_close_reference_is_used_before_first_bar_gap(self):
        plan = replace(self.p, entry_reference_price=100.0)
        bars = [replace(self.b[0], open=103, high=104, low=102.5, close=103.5), self.b[1]]
        result = replay_bracket(plan, bars)
        self.assertEqual(result["entry_reference_price"], 100.0)
        self.assertEqual(result["entry_price"], 100.25)
        self.assertEqual(result["reason"], "target_gap")
        self.assertEqual(result["exit_price"], 101.75)

    def test_explicit_entry_reference_must_keep_bracket_valid(self):
        plan = replace(self.p, entry_reference_price=100.0, stop=100.0)
        result = replay_bracket(plan, self.b)
        self.assertEqual(result["status"], "not_filled_invalid_bracket_at_entry_reference")

    def test_default_entry_reference_remains_first_bar_open(self):
        result = replay_bracket(self.p, self.b)
        self.assertEqual(result["entry_reference_price"], 100.0)
        self.assertEqual(result["entry_price"], 100.25)

    def test_contract_multiplier_scales_gross_and_commission(self):
        plan = replace(self.p, contracts=3)
        result = replay_bracket(plan, self.b)
        self.assertEqual(result["gross_per_contract_after_slippage_usd"], 3.0)
        self.assertEqual(result["gross_after_slippage_usd"], 9.0)
        self.assertEqual(result["commission_per_contract_usd"], 1.0)
        self.assertEqual(result["commission_round_trip_usd"], 3.0)
        self.assertEqual(result["net_usd"], 6.0)

    def test_contract_count_must_be_positive_integer(self):
        for count in (0, -1, 1.5, True):
            with self.assertRaisesRegex(ValueError, "positive integer"):
                replay_bracket(replace(self.p, contracts=count), self.b)


if __name__ == "__main__":
    unittest.main()
