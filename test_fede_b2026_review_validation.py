import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile

from fede_b2026_review_validation import (
    validate_rows, review_row_to_evidence,
)
from fede_b2026_candidate import REVIEW_FIELDS, evaluate_b2026_candidate
from fede_b2026_review_schema import FIELDS


class FedeB2026ReviewValidationTests(unittest.TestCase):
    def setUp(self):
        self.ifvg_patch = patch(
            'fede_b2026_candidate.IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026', True
        )
        self.ifvg_patch.start()
        self.addCleanup(self.ifvg_patch.stop)
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "a.svg").write_text("<svg/>", encoding="utf-8")
        (self.root / "b.svg").write_text("<svg/>", encoding="utf-8")
        self.event_a = "2026-06-03|ny_am_0930_1100|prev_week_high|1m|954"
        self.event_b = "2026-06-04|ny_am_0930_1100|prev_day_high|5m|197"
        self.template = [
            {"event_id": self.event_a, "candidate_timestamp": "2026-06-03T09:55:00-04:00", "chart_path": "a.svg"},
            {"event_id": self.event_b, "candidate_timestamp": "2026-06-04T10:00:00-04:00", "chart_path": "b.svg"},
        ]
        self.rows = [dict(row, review_status="pending") for row in self.template]

    def tearDown(self):
        self.temp.cleanup()

    def valid_manipulation(self, row):
        row.update({
            "review_status": "adjudicated_valid",
            "source_video_timestamp": "00:12:30",
            "reviewer_confidence": "high",
            "reviewer_notes": "Evidencia visual contrastada con fuente primaria.",
            "daily_bias": "bullish",
            "trade_direction": "long",
            "day_conditions_good": "yes",
            "htf_clarity": "clear",
            "external_liquidity_side": "sell_side",
            "external_liquidity_level": "Prev day low",
            "internal_or_external": "external",
            "poi_type": "FVG",
            "liquidity_context_confirmed": "yes",
            "opportunity_model": "manipulation",
            "manipulation_opportunity_present": "yes",
            "manipulation_sweep_confirmed": "yes",
            "manipulation_poi_reaction_confirmed": "yes",
            "single_clear_fvg_on_path": "yes",
            "ifvg_body_close_confirmed": "yes",
            "ifvg_timeframe_minutes_verified": "1",
            "clear_liquidity_target": "yes",
            "target_type_verified": "PDH",
            "entry_trigger": "IFVG inversion body close",
            "entry_timestamp_verified": "yes",
            "stop_reference": "Beyond sweep extreme",
            "break_even_rule": "After documented first scale",
            "take_profit_rule": "Next confirmed external liquidity",
            "risk_percent": "0.5",
        })
        return row

    def invalid_no_trade(self, row):
        row.update({
            "review_status": "adjudicated_invalid",
            "source_video_timestamp": "00:18:10",
            "reviewer_confidence": "medium",
            "reviewer_notes": "No se confirma oportunidad bajo la secuencia de 2026.",
            "opportunity_model": "no_trade",
            "no_trade_reason": "No hubo reacción válida en POI.",
        })
        return row

    def test_manual_schema_maps_every_candidate_engine_review_field(self):
        mapping = {
            "daily_bias_direction": "daily_bias",
            "trade_direction": "trade_direction",
            "day_conditions_good": "day_conditions_good",
            "higher_timeframe_clear": "htf_clarity",
            "liquidity_context_confirmed": "liquidity_context_confirmed",
            "ifvg_confirmed": "ifvg_body_close_confirmed",
            "clear_liquidity_target": "clear_liquidity_target",
            "single_clear_fvg_on_path": "single_clear_fvg_on_path",
            "manipulation_opportunity_present": "manipulation_opportunity_present",
            "manipulation_sweep_confirmed": "manipulation_sweep_confirmed",
            "manipulation_poi_reaction_confirmed": "manipulation_poi_reaction_confirmed",
            "continuation_opportunity_present": "continuation_opportunity_present",
            "opening_expansion_confirmed": "opening_expansion_confirmed",
            "continuation_pullback_to_poi_confirmed": "continuation_pullback_to_poi_confirmed",
            "pullback_opportunity_present": "pullback_opportunity_present",
            "pullback_meaningful_zone_confirmed": "pullback_meaningful_zone_confirmed",
            "pullback_model_confirmation": "pullback_model_confirmation",
        }
        self.assertEqual(set(mapping), set(REVIEW_FIELDS))
        self.assertTrue(set(mapping.values()).issubset(set(FIELDS)))

    def test_blank_template_is_incomplete_and_backtest_blocked(self):
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["pending_or_unresolved"], 2)
        self.assertEqual(result["backtest_gate"], "blocked")

    def test_complete_manipulation_and_no_trade_adjudications_pass_engine_gate(self):
        self.valid_manipulation(self.rows[0])
        self.invalid_no_trade(self.rows[1])
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "complete", result["errors"])
        self.assertEqual(result["adjudicated"], 2)
        self.assertEqual(result["backtest_gate"], "pass")
        self.assertEqual(result["valid_candidates_by_window"][( "2026-06-03", "ny_am_0930_1100")], [self.event_a])

    def test_ifvg_body_close_proxy_cannot_open_gate_without_source_confirmation(self):
        self.valid_manipulation(self.rows[0])
        self.invalid_no_trade(self.rows[1])
        with patch('fede_b2026_candidate.IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026', False):
            result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result['status'], 'invalid')
        self.assertEqual(result['backtest_gate'], 'blocked')
        self.assertTrue(any('ifvg_definition_unresolved_for_2026' in error for error in result['errors']))

    def test_adjudicated_valid_asia_candidate_is_blocked_from_backtest(self):
        self.event_a = "2026-06-03|asia_0800_0930|prev_week_high|1m|954"
        self.template[0] = {
            "event_id": self.event_a,
            "candidate_timestamp": "2026-06-03T08:55:00-04:00",
            "chart_path": "a.svg",
        }
        self.rows[0] = dict(self.template[0], review_status="pending")
        self.valid_manipulation(self.rows[0])
        self.invalid_no_trade(self.rows[1])
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "invalid")
        self.assertEqual(result["backtest_gate"], "blocked")
        self.assertTrue(any("asia_window_unresolved" in error for error in result["errors"]))

    def test_all_invalid_no_trade_adjudications_do_not_open_backtest_gate(self):
        self.invalid_no_trade(self.rows[0])
        self.invalid_no_trade(self.rows[1])
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "complete", result["errors"])
        self.assertEqual(result["valid_candidates_by_window"], {})
        self.assertEqual(result["backtest_gate"], "blocked_no_valid_candidates")

    def test_completed_review_serializes_to_json(self):
        import json
        from fede_b2026_review_validation import json_report
        self.valid_manipulation(self.rows[0])
        self.invalid_no_trade(self.rows[1])
        result = validate_rows(self.rows, self.template, self.root)
        payload = json.loads(json.dumps(json_report(result)))
        self.assertEqual(payload["backtest_gate"], "pass")
        self.assertEqual(payload["valid_candidates_by_window"], [{
            "trading_date": "2026-06-03",
            "window": "ny_am_0930_1100",
            "event_ids": [self.event_a],
        }])

    def test_valid_setup_requires_all_shared_evidence_and_executable_definition(self):
        self.rows[0]["review_status"] = "adjudicated_valid"
        self.rows[0]["source_video_timestamp"] = "00:12:30"
        self.rows[0]["reviewer_confidence"] = "high"
        self.rows[0]["reviewer_notes"] = "Partial"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "invalid")
        self.assertTrue(any("entry_trigger is required" in error for error in result["errors"]))
        self.assertTrue(any("daily_bias is required" in error for error in result["errors"]))

    def test_no_trade_requires_reason_and_invalid_status(self):
        self.invalid_no_trade(self.rows[0])
        self.rows[0]["no_trade_reason"] = ""
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("no_trade_reason is required" in error for error in result["errors"]))
        self.rows[0]["no_trade_reason"] = "No setup"
        self.rows[0]["review_status"] = "adjudicated_valid"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("no_trade must be adjudicated_invalid" in error for error in result["errors"]))

    def test_invalid_enum_value_is_rejected(self):
        self.rows[0]["daily_bias"] = "maybe_up"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("invalid daily_bias" in error for error in result["errors"]))

    def test_duplicate_and_missing_events_are_rejected(self):
        self.rows[1]["event_id"] = self.event_a
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("duplicate event_id" in error for error in result["errors"]))
        self.assertTrue(any("event set mismatch" in error for error in result["errors"]))

    def test_chart_mismatch_and_missing_file_are_rejected(self):
        self.rows[0]["chart_path"] = "b.svg"
        self.template[1]["chart_path"] = "missing.svg"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("chart_path differs" in error for error in result["errors"]))
        self.assertTrue(any("chart file is missing" in error for error in result["errors"]))

    def test_unresolved_status_does_not_pass_gate(self):
        self.rows[0]["review_status"] = "needs_source"
        self.rows[1]["review_status"] = "inconclusive"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["backtest_gate"], "blocked")

    def test_continuation_requires_explicit_manipulation_absence(self):
        row = self.valid_manipulation(self.rows[0])
        row.update({
            "opportunity_model": "continuation",
            "manipulation_opportunity_present": "no",
            "manipulation_sweep_confirmed": "",
            "manipulation_poi_reaction_confirmed": "",
            "continuation_opportunity_present": "yes",
            "opening_expansion_confirmed": "yes",
            "continuation_pullback_to_poi_confirmed": "yes",
        })
        self.invalid_no_trade(self.rows[1])
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "complete", result["errors"])
        evidence = review_row_to_evidence(row)
        from fede_b2026_candidate import evaluate_b2026_candidate
        decision = evaluate_b2026_candidate(evidence)
        self.assertEqual(decision.setup, "continuation")

    def test_pullback_is_documented_but_backtest_gate_remains_blocked(self):
        row = self.valid_manipulation(self.rows[0])
        row.update({
            "opportunity_model": "pullback",
            "manipulation_opportunity_present": "no",
            "manipulation_sweep_confirmed": "",
            "manipulation_poi_reaction_confirmed": "",
            "continuation_opportunity_present": "no",
            "opening_expansion_confirmed": "",
            "continuation_pullback_to_poi_confirmed": "",
            "pullback_opportunity_present": "yes",
            "pullback_meaningful_zone_confirmed": "yes",
            "pullback_model_confirmation": "yes",
        })
        self.invalid_no_trade(self.rows[1])
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "complete", result["errors"])
        self.assertEqual(result["backtest_gate"], "blocked_underdefined_pullback_model")
        self.assertEqual(result["underdefined_pullback_candidates"], [self.event_a])

    def test_countertrend_pullback_can_be_documented_but_never_passes_backtest_gate(self):
        row = self.valid_manipulation(self.rows[0])
        row.update({
            "opportunity_model": "pullback",
            "daily_bias": "bullish",
            "trade_direction": "short",
            "manipulation_opportunity_present": "no",
            "manipulation_sweep_confirmed": "",
            "manipulation_poi_reaction_confirmed": "",
            "continuation_opportunity_present": "no",
            "opening_expansion_confirmed": "",
            "continuation_pullback_to_poi_confirmed": "",
            "pullback_opportunity_present": "yes",
            "pullback_meaningful_zone_confirmed": "yes",
            "pullback_model_confirmation": "yes",
        })
        self.invalid_no_trade(self.rows[1])
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "complete", result["errors"])
        self.assertEqual(result["backtest_gate"], "blocked_underdefined_pullback_model")
        decision = evaluate_b2026_candidate(review_row_to_evidence(row))
        self.assertEqual(decision.status, "manual_review_required")
        self.assertIn("pullback_directional_alignment_not_defined_by_source", decision.blockers)

    def test_only_one_valid_candidate_per_date_and_window(self):
        self.valid_manipulation(self.rows[0])
        self.valid_manipulation(self.rows[1])
        self.rows[1]["event_id"] = "2026-06-03|ny_am_0930_1100|prev_day_high|5m|197"
        self.rows[1]["candidate_timestamp"] = "2026-06-03T10:00:00-04:00"
        self.template[1]["event_id"] = self.rows[1]["event_id"]
        self.template[1]["candidate_timestamp"] = self.rows[1]["candidate_timestamp"]
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("one-trade-per-window" in error for error in result["errors"]))

    def test_candidate_timestamp_must_be_timezone_aware_and_in_matching_window(self):
        self.rows[0]["candidate_timestamp"] = "2026-06-03T09:55:00"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("timezone offset" in error for error in result["errors"]))
        self.rows[0]["candidate_timestamp"] = "2026-06-03T11:30:00-04:00"
        self.template[0]["candidate_timestamp"] = self.rows[0]["candidate_timestamp"]
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("outside event_id strategy window" in error for error in result["errors"]))

    def test_final_adjudication_requires_resolved_reviewer_confidence(self):
        self.invalid_no_trade(self.rows[0])
        self.rows[0]["reviewer_confidence"] = "unclear"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("reviewer_confidence cannot be unclear" in error for error in result["errors"]))

    def test_candidate_timestamp_must_match_source_manifest(self):
        self.rows[0]["candidate_timestamp"] = "2026-06-03T10:05:00-04:00"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("differs from the source event manifest" in error for error in result["errors"]))

    def test_bias_direction_and_risk_must_pass_engine(self):
        self.valid_manipulation(self.rows[0])
        self.rows[0]["trade_direction"] = "short"
        self.invalid_no_trade(self.rows[1])
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("trade_direction must align" in error for error in result["errors"]))
        self.rows[0]["trade_direction"] = "long"
        self.rows[0]["risk_percent"] = "0.8"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("risk_percent must be between" in error for error in result["errors"]))


if __name__ == "__main__":
    unittest.main()
