import copy
import unittest
from pathlib import Path
from unittest.mock import patch

from fede_b2026_review_console import load_template
from fede_b2026_review_schema import VALID_COMMON_REQUIRED
from fede_b2026_incremental_review import evaluate_incremental_review


ROOT = Path(__file__).resolve().parent


def no_trade_row(template_row):
    row = dict(template_row)
    row.update({
        "opportunity_model": "no_trade",
        "no_trade_reason": "La revisión visual no confirma un setup válido.",
        "source_video_timestamp": "00:12:34",
        "reviewer_confidence": "medium",
        "reviewer_notes": "Adjudicación sintética de prueba; no es evidencia real.",
        "review_status": "adjudicated_invalid",
    })
    return row


def valid_manipulation_row(template_row):
    row = dict(template_row)
    row.update({
        "daily_bias": "bullish",
        "trade_direction": "long",
        "day_conditions_good": "yes",
        "htf_clarity": "clear",
        "external_liquidity_side": "buy_side",
        "external_liquidity_level": "PDH; evidencia visual sintética",
        "internal_or_external": "external",
        "poi_type": "FVG",
        "liquidity_context_confirmed": "yes",
        "opportunity_model": "manipulation",
        "manipulation_opportunity_present": "yes",
        "manipulation_sweep_confirmed": "yes",
        "manipulation_poi_reaction_confirmed": "yes",
        "single_clear_fvg_on_path": "yes",
        "ifvg_body_close_confirmed": "yes",
        "ifvg_timeframe_minutes_verified": "5",
        "clear_liquidity_target": "yes",
        "target_type_verified": "PDH",
        "entry_trigger": "Cierre de cuerpo IFVG (dato sintético)",
        "entry_timestamp_verified": "yes",
        "stop_reference": "Extremo estructural (dato sintético)",
        "break_even_rule": "No definido en esta prueba",
        "take_profit_rule": "Objetivo verificado (dato sintético)",
        "risk_percent": "0.5",
        "source_video_timestamp": "00:12:34",
        "reviewer_confidence": "high",
        "reviewer_notes": "Adjudicación sintética de prueba; no es evidencia real.",
        "review_status": "adjudicated_valid",
    })
    return row


def candidate_engine_pass():
    # Isolate chronological-priority behavior from the real 2026 source gate.
    # The real gate is tested separately and must remain blocked while IFVG is unresolved.
    return patch(
        "fede_b2026_incremental_review.validate_rows",
        return_value={"status": "complete", "errors": [], "backtest_gate": "pass"},
    )


class IncrementalFedeReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template, cls.headers = load_template()

    def test_empty_input_reports_all_cases_pending_without_errors(self):
        result = evaluate_incremental_review([], self.template, ROOT)
        self.assertEqual(result["status"], "not_started")
        self.assertEqual(result["expected_cases"], 7)
        self.assertEqual(result["pending_or_missing_cases"], 7)
        self.assertEqual(result["structural_errors"], [])
        self.assertFalse(result["historical_replay_executed"])

    def test_one_no_trade_adjudication_can_be_validated_incrementally(self):
        row = no_trade_row(self.template[0])
        result = evaluate_incremental_review([row], self.template, ROOT)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["final_adjudications"], 1)
        self.assertEqual(result["pending_or_missing_cases"], 6)
        case = result["case_results"][0]
        self.assertEqual(case["candidate_gate"], "reviewed_no_trade_or_invalid_excluded")
        self.assertEqual(result["full_cohort_backtest_gate"], "blocked_until_all_template_cases_are_final")

    def test_unique_window_valid_case_can_pass_incremental_evidence_qa_only(self):
        row = valid_manipulation_row(self.template[0])
        with candidate_engine_pass():
            result = evaluate_incremental_review([row], self.template, ROOT)
        self.assertEqual(result["structural_errors"], [])
        self.assertEqual(result["case_results"][0]["candidate_gate"], "eligible_for_incremental_research_only")
        self.assertEqual(result["execution_gate"], "blocked_missing_numeric_execution_spec")
        self.assertFalse(result["live_trading_authorized"])
    def test_real_2026_candidate_stays_blocked_by_unresolved_ifvg(self):
        row = valid_manipulation_row(self.template[0])
        result = evaluate_incremental_review([row], self.template, ROOT)
        case = result["case_results"][0]
        self.assertEqual(case["candidate_gate"], "blocked_invalid_adjudication")
        self.assertFalse(case["review_validated"])
        self.assertTrue(any(
            "ifvg_definition_unresolved_for_2026" in error
            for error in case["validation_errors"]
        ))

    def test_earlier_candidate_does_not_wait_for_later_sibling(self):
        row = valid_manipulation_row(self.template[3])
        with candidate_engine_pass():
            result = evaluate_incremental_review([row], self.template, ROOT)
        case = next(x for x in result["case_results"] if x["event_id"] == row["event_id"])
        self.assertEqual(case["candidate_gate"], "eligible_for_incremental_research_only")
        self.assertEqual(case["candidate_blockers"], [])
    def test_later_candidate_waits_for_earlier_candidate_to_be_final(self):
        row = valid_manipulation_row(self.template[4])
        with candidate_engine_pass():
            result = evaluate_incremental_review([row], self.template, ROOT)
        case = next(x for x in result["case_results"] if x["event_id"] == row["event_id"])
        self.assertEqual(case["candidate_gate"], "blocked_same_window_priority_unresolved")
        self.assertTrue(any("not_submitted" in blocker for blocker in case["candidate_blockers"]))
    def test_later_candidate_can_proceed_after_earlier_candidate_is_invalid(self):
        later = valid_manipulation_row(self.template[4])
        earlier = no_trade_row(self.template[3])
        with candidate_engine_pass():
            result = evaluate_incremental_review([later, earlier], self.template, ROOT)
        case = next(x for x in result["case_results"] if x["event_id"] == later["event_id"])
        self.assertEqual(case["candidate_gate"], "eligible_for_incremental_research_only")
    def test_exact_time_tie_requires_all_tied_candidates_final(self):
        first = dict(self.template[3])
        tied = dict(first)
        tied["event_id"] = first["event_id"] + "|synthetic_tie"
        valid = valid_manipulation_row(first)
        with candidate_engine_pass():
            result = evaluate_incremental_review([valid], [first, tied], ROOT)
        case = next(x for x in result["case_results"] if x["event_id"] == first["event_id"])
        self.assertEqual(case["candidate_gate"], "blocked_same_window_priority_unresolved")
        tied_invalid = no_trade_row(tied)
        other_pending = dict(self.template[0])
        with candidate_engine_pass():
            result = evaluate_incremental_review(
                [valid, tied_invalid], [first, tied, other_pending], ROOT
            )
        case = next(x for x in result["case_results"] if x["event_id"] == first["event_id"])
        self.assertEqual(case["candidate_gate"], "eligible_for_incremental_research_only")
    def test_same_window_candidate_can_pass_when_sibling_is_reviewed_no_trade(self):
        candidate = valid_manipulation_row(self.template[3])
        sibling = no_trade_row(self.template[4])
        with candidate_engine_pass():
            result = evaluate_incremental_review([candidate, sibling], self.template, ROOT)
        case = next(x for x in result["case_results"] if x["event_id"] == candidate["event_id"])
        self.assertEqual(case["candidate_gate"], "eligible_for_incremental_research_only")
    def test_earlier_valid_candidate_passes_and_later_candidate_is_blocked(self):
        first = valid_manipulation_row(self.template[3])
        second = valid_manipulation_row(self.template[4])
        with candidate_engine_pass():
            result = evaluate_incremental_review([first, second], self.template, ROOT)
        cases = {x["event_id"]: x for x in result["case_results"]}
        self.assertEqual(cases[first["event_id"]]["candidate_gate"], "eligible_for_incremental_research_only")
        self.assertEqual(cases[second["event_id"]]["candidate_gate"], "blocked_same_window_priority_unresolved")
        self.assertTrue(any("earlier_candidate_already_valid" in blocker
                            for blocker in cases[second["event_id"]]["candidate_blockers"]))
    def test_underdefined_pullback_never_becomes_incrementally_eligible(self):
        row = valid_manipulation_row(self.template[0])
        row.update({
            "opportunity_model": "pullback",
            "manipulation_opportunity_present": "no",
            "continuation_opportunity_present": "no",
            "pullback_opportunity_present": "yes",
            "pullback_meaningful_zone_confirmed": "yes",
            "pullback_model_confirmation": "yes",
        })
        result = evaluate_incremental_review([row], self.template, ROOT)
        self.assertEqual(result["case_results"][0]["candidate_gate"], "blocked_underdefined_pullback_model")

    def test_unknown_event_id_is_rejected(self):
        row = no_trade_row(self.template[0])
        row["event_id"] = "unknown|window|x"
        result = evaluate_incremental_review([row], self.template, ROOT)
        self.assertEqual(result["status"], "invalid")
        self.assertTrue(any("unknown event IDs" in error for error in result["structural_errors"]))

    def test_duplicate_event_id_is_rejected(self):
        row = no_trade_row(self.template[0])
        result = evaluate_incremental_review([row, dict(row)], self.template, ROOT)
        self.assertEqual(result["status"], "invalid")
        self.assertTrue(any("duplicate event IDs" in error for error in result["structural_errors"]))

    def test_complete_submission_with_invalid_row_reports_invalid_full_review(self):
        rows = [no_trade_row(row) for row in self.template]
        rows[0]["reviewer_notes"] = ""
        result = evaluate_incremental_review(rows, self.template, ROOT)
        self.assertEqual(result["status"], "invalid")
        self.assertEqual(result["full_cohort_backtest_gate"], "blocked_invalid_full_review")

    def test_source_rows_are_not_mutated(self):
        row = no_trade_row(self.template[0])
        original = copy.deepcopy(row)
        evaluate_incremental_review([row], self.template, ROOT)
        self.assertEqual(row, original)

    def test_invalid_pending_annotation_is_not_silently_ignored(self):
        row = dict(self.template[0])
        row["daily_bias"] = "sideways"
        result = evaluate_incremental_review([row], self.template, ROOT)
        self.assertEqual(result["status"], "invalid")
        self.assertTrue(any("invalid daily_bias" in error for error in result["structural_errors"]))

    def test_complete_seven_case_no_trade_review_still_needs_execution_spec(self):
        rows = [no_trade_row(row) for row in self.template]
        result = evaluate_incremental_review(rows, self.template, ROOT)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["final_adjudications"], 7)
        self.assertEqual(result["full_cohort_validation"]["status"], "complete")
        self.assertEqual(result["full_cohort_backtest_gate"], "blocked_no_valid_candidates")
        self.assertEqual(result["execution_gate"], "blocked_missing_numeric_execution_spec")
        self.assertFalse(result["historical_replay_executed"])


if __name__ == "__main__":
    unittest.main()
