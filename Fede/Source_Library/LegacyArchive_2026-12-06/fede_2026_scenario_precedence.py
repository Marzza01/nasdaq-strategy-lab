"""Source-ordered precedence gate for Fede's definitive 2026 M1/M2/M3 scenarios."""
from __future__ import annotations


def evaluate_2026_scenario_precedence(
    m1_valid_entry: bool | None,
    m2_valid_entry: bool | None,
    m3_candidate_present: bool | None,
) -> dict:
    """Apply only the source-stated fallback order; inputs must be manually reviewed.

    M1 has first opportunity. M2 is considered only when M1 did not produce a
    valid entry. M3 is considered only when neither M1 nor M2 produced one.
    This is a case-ordering gate, not an entry validator or trade signal.
    """
    values = {
        "m1_valid_entry": m1_valid_entry,
        "m2_valid_entry": m2_valid_entry,
        "m3_candidate_present": m3_candidate_present,
    }
    if any(value is not None and type(value) is not bool for value in values.values()):
        raise TypeError("scenario precedence inputs must be booleans or None")

    selected = None
    status = "manual_review_required"
    reason = None
    m3_fallback_satisfied = False

    if m1_valid_entry is None:
        reason = "M1 status unresolved; later scenarios cannot be prioritized"
    elif m1_valid_entry:
        selected = "M1"
        status = "m1_first_opportunity_manual_case_review"
        reason = "M1 produced a valid entry; M2/M3 fallback is not considered"
    elif m2_valid_entry is None:
        reason = "M1 had no valid entry, but M2 status is unresolved"
    elif m2_valid_entry:
        selected = "M2"
        status = "m2_after_m1_no_entry_manual_case_review"
        reason = "M2 produced a valid entry after M1 produced none; M3 fallback is not considered"
    elif m3_candidate_present is None:
        reason = "M1 and M2 produced no valid entry, but M3 candidate status is unresolved"
    elif m3_candidate_present:
        selected = "M3"
        status = "m3_fallback_candidate_manual_case_review"
        reason = "M3 candidate is considered only after both M1 and M2 produced no valid entry"
        m3_fallback_satisfied = True
    else:
        status = "no_valid_scenario_candidate"
        reason = "M1 and M2 produced no valid entry and no M3 candidate was identified"

    return {
        "version": "Fede_definitive_2026",
        "status": status,
        "selected_scenario_for_manual_review": selected,
        "inputs_are_manual_adjudications": True,
        "m3_fallback_condition_satisfied": m3_fallback_satisfied,
        "reason": reason,
        "execution_authorized": False,
        "trade_signal": False,
        "backtest_trade": False,
        "live_order": False,
    }

