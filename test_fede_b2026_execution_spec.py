import csv
import tempfile
import unittest
from unittest.mock import patch
from datetime import datetime, timedelta
from pathlib import Path

from fede_b2026_execution_spec import (
    REVIEW_FIELDS, size_mnq, cost_sensitivity, generate_template,
    validate_execution_row, validate_rows,
)

class ExecutionSpecTests(unittest.TestCase):
    def setUp(self):
        self.ifvg_patch = patch(
            'fede_b2026_execution_spec.IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026', True
        )
        self.ifvg_patch.start()
        self.addCleanup(self.ifvg_patch.stop)

    def valid_row(self):
        candidate=datetime.fromisoformat("2026-11-09T10:58:00-05:00")
        return {
            "event_id":"2026-11-09|ny_am_0930_1100|case-1","candidate_timestamp":candidate.isoformat(),
            "review_status":"adjudicated_valid","opportunity_model":"manipulation","trade_direction":"long","risk_percent":"0.5",
            "target_type_verified":"PDH","source_entry_trigger":"IFVG body close","source_stop_reference":"creator candle extreme",
            "source_break_even_rule":"manual intermediate swing","source_take_profit_rule":"nearest external liquidity",
            "source_video_timestamp":"14:05","reviewer_notes":"Chart reviewed; evidence recorded.",
            "entry_mode":"next_bar_open_assumption","entry_timestamp":(candidate+timedelta(minutes=1)).isoformat(),
            "entry_price":"100.00","stop_reference":"ifvg_creator_candle_extreme","stop_price":"99.00",
            "target_reference":"PDH","target_price":"102.00","break_even_mode":"disabled",
            "break_even_trigger_timestamp":"","break_even_trigger_price":"","account_equity_usd":"10000",
            "commission_round_trip_usd":"1.50","slippage_ticks_per_side":"1","execution_status":"ready_for_scenario_replay",
        }

    def test_sizing_includes_round_trip_costs(self):
        r=size_mnq(100,99,10000,0.5,1.5,1)
        self.assertEqual(r["risk_budget_usd"],50)
        self.assertEqual(r["estimated_risk_per_contract_usd"],4.5)
        self.assertEqual(r["contracts"],11)
        self.assertEqual(r["estimated_total_risk_usd"],49.5)

    def test_unresolved_ifvg_rule_blocks_execution_spec(self):
        with patch('fede_b2026_execution_spec.IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026', False):
            result = validate_execution_row(self.valid_row())
        self.assertEqual(result['status'], 'blocked_invalid_execution_spec')
        self.assertIn('ifvg_definition_unresolved_for_2026', result['errors'][0])

    def test_valid_spec_is_not_a_backtest(self):
        r=validate_execution_row(self.valid_row())
        self.assertEqual(r["status"],"spec_validated_for_scenario_replay")
        self.assertFalse(r["historical_replay_executed"])
        self.assertEqual(r["entry_mode_classification"],"research_assumption_not_source_rule")

    def test_unresolved_asia_window_is_blocked_from_execution_spec(self):
        row = self.valid_row()
        candidate = datetime.fromisoformat("2026-11-09T08:58:00-05:00")
        row["event_id"] = "2026-11-09|asia_0800_0930|case-1"
        row["candidate_timestamp"] = candidate.isoformat()
        row["entry_timestamp"] = (candidate + timedelta(minutes=1)).isoformat()
        result = validate_execution_row(row)
        self.assertEqual(result["status"], "blocked_invalid_execution_spec")
        self.assertIn("asia_window_unresolved", result["errors"][0])

    def test_source_close_entry_requires_same_timestamp(self):
        row=self.valid_row()
        row["entry_mode"]="inversion_close"
        row["entry_timestamp"]=row["candidate_timestamp"]
        self.assertEqual(validate_execution_row(row)["status"],"spec_validated_for_scenario_replay")

    def test_retest_must_be_later_than_candidate(self):
        row=self.valid_row()
        row["entry_mode"]="retest"
        row["entry_timestamp"]=row["candidate_timestamp"]
        self.assertIn("retest must occur after",validate_execution_row(row)["errors"][0])

    def test_model_3_retracement_is_source_known_but_blocked(self):
        row=self.valid_row()
        row["opportunity_model"]="retracement"
        error=validate_execution_row(row)["errors"][0]
        self.assertIn("source-described as a fallback",error)
        self.assertIn("low sweep, POI reaction and IFVG",error)
        self.assertIn("direction relative to Daily Bias remain unadjudicated",error)

    def test_unknown_model_remains_blocked(self):
        row=self.valid_row()
        row["opportunity_model"]="pullback"
        self.assertIn("must be manipulation or continuation",validate_execution_row(row)["errors"][0])

    def test_target_must_match_adjudicated_target_type(self):
        row=self.valid_row()
        row["target_reference"]="Session_Pivot"
        self.assertIn("must match",validate_execution_row(row)["errors"][0])

    def test_manual_break_even_is_explicit_and_bounded(self):
        row=self.valid_row()
        row["entry_mode"]="inversion_close"
        row["entry_timestamp"]=row["candidate_timestamp"]
        row["break_even_mode"]="first_intermediate_swing_manual"
        row["break_even_trigger_timestamp"]="2026-11-09T10:59:00-05:00"
        row["break_even_trigger_price"]="101.00"
        self.assertEqual(validate_execution_row(row)["status"],"spec_validated_for_scenario_replay")
        row["break_even_trigger_price"]="102.00"
        self.assertIn("between entry and target",validate_execution_row(row)["errors"][0])

    def test_break_even_cannot_use_next_trading_date(self):
        row=self.valid_row()
        row["break_even_mode"]="first_intermediate_swing_manual"
        row["break_even_trigger_timestamp"]="2026-11-10T10:00:00-05:00"
        row["break_even_trigger_price"]="101.00"
        self.assertIn("same window",validate_execution_row(row)["errors"][0])

    def test_cost_sensitivity_requires_explicit_inputs(self):
        grid=cost_sensitivity(self.valid_row(),[1.5,3.0],[1,2])
        self.assertEqual(len(grid),4)
        self.assertGreaterEqual(grid[0]["contracts"],grid[-1]["contracts"])
        with self.assertRaises(ValueError):
            cost_sensitivity(self.valid_row(),[],[1])

    def test_one_trade_per_session_is_enforced(self):
        a=self.valid_row()
        b=dict(a)
        b["event_id"]="2026-11-09|ny_am_0930_1100|case-2"
        result=validate_rows([a,b])
        self.assertEqual(result["status"],"invalid")
        self.assertTrue(any("one-trade-per-session" in e for e in result["errors"]))

    def test_template_preserves_evidence_and_does_not_invent_prices(self):
        source_row={"event_id":"2026-11-09|ny_am_0930_1100|case-1","candidate_timestamp":"2026-11-09T10:58:00-05:00",
            "review_status":"","source_video_timestamp":"","reviewer_notes":"","entry_trigger":"","stop_reference":"",
            "break_even_rule":"","take_profit_rule":"","trading_date":"2026-11-09","window":"ny_am_0930_1100",
            "priority_bucket":"first_candidate","sweep_level_price":"100.00","fvg_lower":"99.00","chart_path":"charts/case.svg"}
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/"source.csv"
            output=Path(tmp)/"execution.csv"
            with source.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=list(source_row)); w.writeheader(); w.writerow(source_row)
            summary=generate_template(source,output)
            with output.open(newline="",encoding="utf-8-sig") as f:
                reader=csv.DictReader(f); row=next(reader); headers=reader.fieldnames
            self.assertEqual(summary["source_event_rows"],1)
            self.assertEqual(row["execution_status"],"blocked_review_pending")
            self.assertEqual(row["source_stop_reference"],"")
            self.assertEqual(row["trading_date"],"2026-11-09")
            self.assertEqual(row["priority_bucket"],"first_candidate")
            self.assertEqual(row["sweep_level_price"],"100.00")
            self.assertEqual(row["entry_price"],"")
            self.assertEqual(row["commission_round_trip_usd"],"")
            self.assertIn("source_entry_trigger",headers)
            self.assertIn("source_break_even_rule",headers)
            self.assertIn("source_take_profit_rule",headers)
            self.assertGreater(len(headers),len(source_row))

    def test_manual_adjudications_merge_without_overwriting_event_metadata(self):
        source_row={"event_id":"2026-11-09|ny_am_0930_1100|case-1","candidate_timestamp":"2026-11-09T10:58:00-05:00",
            "review_status":"","source_video_timestamp":"","reviewer_notes":"","entry_trigger":"","stop_reference":"",
            "break_even_rule":"","take_profit_rule":"","trading_date":"2026-11-09","window":"ny_am_0930_1100",
            "priority_bucket":"first_candidate","queue_event_id":"case-1","chart_path":"charts/case.svg"}
        annotation={field:"" for field in REVIEW_FIELDS}
        annotation.update({"event_id":source_row["event_id"],"candidate_timestamp":source_row["candidate_timestamp"],
            "queue_event_id":"case-1","chart_path":"charts/case.svg","review_status":"adjudicated_valid",
            "opportunity_model":"manipulation","trade_direction":"long","risk_percent":"0.5",
            "entry_trigger":"IFVG body close","stop_reference":"creator candle low","break_even_rule":"disabled",
            "take_profit_rule":"nearest external liquidity","source_video_timestamp":"14:05",
            "reviewer_confidence":"high","reviewer_notes":"Reviewed against source video."})
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/"source.csv"; adjudications=Path(tmp)/"adjudications.csv"; output=Path(tmp)/"execution.csv"
            with source.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=list(source_row)); w.writeheader(); w.writerow(source_row)
            with adjudications.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=["event_id","candidate_timestamp","queue_event_id","chart_path"]+REVIEW_FIELDS)
                w.writeheader(); w.writerow(annotation)
            summary=generate_template(source,output,adjudications)
            with output.open(newline="",encoding="utf-8-sig") as f:
                row=next(csv.DictReader(f))
            self.assertEqual(summary["adjudication_rows_imported"],1)
            self.assertEqual(row["review_status"],"adjudicated_valid")
            self.assertEqual(row["source_stop_reference"],"creator candle low")
            self.assertEqual(row["source_entry_trigger"],"IFVG body close")
            self.assertEqual(row["source_take_profit_rule"],"nearest external liquidity")
            self.assertEqual(row["priority_bucket"],"first_candidate")
            self.assertEqual(row["execution_status"],"pending_manual_execution_spec")
            self.assertEqual(row["entry_price"],"")

    def test_adjudication_import_rejects_immutable_timestamp_change(self):
        source_row={"event_id":"2026-11-09|ny_am_0930_1100|case-1","candidate_timestamp":"2026-11-09T10:58:00-05:00",
            "review_status":"","source_video_timestamp":"","reviewer_notes":"","entry_trigger":"","stop_reference":"",
            "break_even_rule":"","take_profit_rule":"","queue_event_id":"case-1","chart_path":"charts/case.svg"}
        annotation={field:"" for field in REVIEW_FIELDS}
        annotation.update({"event_id":source_row["event_id"],"candidate_timestamp":"2026-11-09T10:59:00-05:00",
            "queue_event_id":"case-1","chart_path":"charts/case.svg"})
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/"source.csv"; adjudications=Path(tmp)/"adjudications.csv"; output=Path(tmp)/"execution.csv"
            with source.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=list(source_row)); w.writeheader(); w.writerow(source_row)
            with adjudications.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=["event_id","candidate_timestamp","queue_event_id","chart_path"]+REVIEW_FIELDS)
                w.writeheader(); w.writerow(annotation)
            with self.assertRaisesRegex(ValueError,"immutable candidate_timestamp"):
                generate_template(source,output,adjudications)

    def test_adjudication_import_rejects_unknown_and_duplicate_ids(self):
        source_row={"event_id":"2026-11-09|ny_am_0930_1100|case-1","candidate_timestamp":"2026-11-09T10:58:00-05:00",
            "review_status":"","source_video_timestamp":"","reviewer_notes":"","entry_trigger":"","stop_reference":"",
            "break_even_rule":"","take_profit_rule":""}
        annotation={field:"" for field in REVIEW_FIELDS}
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/"source.csv"; adjudications=Path(tmp)/"adjudications.csv"; output=Path(tmp)/"execution.csv"
            with source.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=list(source_row)); w.writeheader(); w.writerow(source_row)
            with adjudications.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=["event_id"]+REVIEW_FIELDS); w.writeheader()
                w.writerow({**annotation,"event_id":"unknown"})
            with self.assertRaisesRegex(ValueError,"unknown adjudication event ID"):
                generate_template(source,output,adjudications)
            with adjudications.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=["event_id"]+REVIEW_FIELDS); w.writeheader()
                w.writerow({**annotation,"event_id":source_row["event_id"]})
                w.writerow({**annotation,"event_id":source_row["event_id"]})
            with self.assertRaisesRegex(ValueError,"duplicate adjudication event ID"):
                generate_template(source,output,adjudications)

    def test_risk_range_and_tick_alignment_are_mandatory(self):
        with self.assertRaises(ValueError):
            size_mnq(100,99,10000,0.8,1.5,1)
        with self.assertRaises(ValueError):
            size_mnq(100,99.1,10000,0.5,1.5,1)

if __name__=="__main__":
    unittest.main()
