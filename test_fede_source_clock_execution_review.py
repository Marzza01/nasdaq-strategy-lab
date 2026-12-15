"""Explicit source-clock numeric review stays separate from legacy replay."""
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch
from fede_b2026_execution_spec import validate_execution_row, validate_rows
from fede_b2026_scenario_replay import replay_execution_row
from test_fede_b2026_execution_spec import ExecutionSpecTests as LegacyFixture
from test_fede_b2026_scenario_replay import ScenarioReplayBridgeTests as ReplayFixture

class SourceClockExecutionTests(unittest.TestCase):
    def row(self, candidate="2026-11-10T01:00:00+00:00", window="asia_pm_2000_2130", day="2026-11-09"):
        r=LegacyFixture().valid_row()
        t=datetime.fromisoformat(candidate)
        r.update(event_id=f"{day}|{window}|case-1",ny_civil_date=day,window=window,
                 candidate_timestamp=t.isoformat(),ifvg_available_at=t.isoformat(),
                 entry_timestamp=(t+timedelta(minutes=1)).isoformat())
        return r

    def review(self,row):
        return validate_execution_row(row,clock_policy="source_2026_research")

    def test_actual_ifvg_gate_remains_closed(self):
        r=self.review(self.row())
        self.assertIn("ifvg_definition_unresolved_for_2026",r["errors"][0])
        self.assertFalse(r["execution_authorized"])
        self.assertFalse(r["backtest_trade"])
        self.assertFalse(r["historical_replay_executed"])

    @patch("fede_b2026_execution_spec.IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026",True)
    def test_synthetic_asia_pm_dst_and_ny_date(self):
        for ts,day in (("2026-11-10T01:00:00+00:00","2026-11-09"),
                       ("2026-08-20T00:00:00+00:00","2026-08-19")):
            with self.subTest(ts=ts):
                r=self.review(self.row(ts,day=day))
                self.assertEqual(r["status"],"source_clock_numeric_review_only")
                self.assertEqual(r["ny_civil_date"],day)
                self.assertEqual(r["sizing"]["contracts"],11)
                for k in ("trading_date_adjudicated","execution_authorized","backtest_trade","live_order","source_fidelity_certified"):
                    self.assertFalse(r[k])

    def test_preparation_morning_and_exclusive_end_rejected(self):
        for t in ("2026-11-09T19:45:00-05:00","2026-11-09T08:30:00-05:00","2026-11-09T21:30:00-05:00"):
            with self.subTest(t=t):
                self.assertIn("candidate timestamp/date/window mismatch",self.review(self.row(t))["errors"][0])
        self.assertIn("same session window",self.review(self.row("2026-11-09T21:29:00-05:00"))["errors"][0])
        self.assertIn("timestamp/date/window",self.review(self.row(day="2026-11-10"))["errors"][0])

    def test_legacy_relabel_and_inconsistent_identity_rejected(self):
        r=self.row()
        for updates in ({"trading_date":"2026-11-09"},{"ny_civil_date":"2026-11-10"},{"window":"ny_am_0930_1100"}):
            with self.subTest(updates=updates):
                self.assertIn("Explicit source window",self.review(dict(r,**updates))["errors"][0])
        self.assertIn("availability mismatch",self.review(dict(r,ifvg_available_at="2026-11-10T01:01:00+00:00"))["errors"][0])
        self.assertIn("known strategy window",self.review(self.row(window="asia_0800_0930"))["errors"][0])

    @patch("fede_b2026_execution_spec.IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026",True)
    def test_be_same_ny_session_and_order(self):
        r=self.row()
        r.update(break_even_mode="first_intermediate_swing_manual",break_even_trigger_price="101",
                 break_even_trigger_timestamp="2026-11-09T20:02:00-05:00")
        self.assertEqual(self.review(r)["status"],"source_clock_numeric_review_only")
        for t in ("2026-11-10T20:02:00-05:00","2026-11-09T21:30:00-05:00","2026-11-09T20:01:00-05:00"):
            self.assertIn("same window",self.review(dict(r,break_even_trigger_timestamp=t))["errors"][0])

    @patch("fede_b2026_execution_spec.IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026",True)
    def test_source_rows_never_enter_legacy_batch(self):
        for row in (self.row(),self.row("2026-11-09T10:58:00-05:00",window="ny_am_0930_1100")):
            self.assertEqual(self.review(row)["status"],"source_clock_numeric_review_only")
            self.assertEqual(validate_rows([row])["ready_specs"],0)
            self.assertEqual(replay_execution_row(row,{}, {})["status"],"blocked_invalid_execution_spec")

    @patch("fede_b2026_execution_spec.IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026",True)
    def test_legacy_ny_date_consistent_across_offset(self):
        f=ReplayFixture()
        f.setUp()
        try:
            r=f.valid_row()
            for k in ("candidate_timestamp","ifvg_available_at","entry_timestamp"):
                t=datetime.fromisoformat(r[k])
                r[k]=t.astimezone(datetime.fromisoformat("2026-11-10T00:00:00+09:00").tzinfo).isoformat()
            self.assertEqual(validate_execution_row(r)["status"],"spec_validated_for_scenario_replay")
            out=replay_execution_row(r,f.bar_index,f.session_index)
            self.assertEqual(out["status"],"simulated_bracket_scenario_only")
        finally:
            f.doCleanups()

if __name__=="__main__":
    unittest.main()
