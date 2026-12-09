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



# Source refinement: opportunity co-occurrence is not multiple executions.
# Preserve the original boolean selector for historical reproducibility.
OPPORTUNITY_STATES = ("unresolved", "no_entry", "missed", "available")


def review_2026_session_opportunities(
    *,
    m1: str,
    m2: str,
    m3: str,
    trade_already_taken: bool | None,
    day_conditions_good: bool | None,
) -> dict:
    """Review caller-adjudicated states as of one decision instant.

    A missed opportunity is an unexecuted opportunity, not an SL or TP.
    The caller must adjudicate the states using evidence available at that
    instant; this function cannot infer their timing or market validity.
    Later setups may coexist on the same chart. A taken trade consumes the
    review budget regardless of model or outcome. A later model following
    a missed opportunity is only a manual-review candidate; the source
    does not fully specify eligibility, expiry, or same-time tie handling.
    In particular, M3 after a missed M1/M2 is not a confirmed fallback rule.
    This is not a replacement for the session/risk or execution guards.
    """
    states = {"M1": m1, "M2": m2, "M3": m3}
    if any(type(v) is not str or v not in OPPORTUNITY_STATES for v in states.values()):
        raise ValueError("Each opportunity must be unresolved, no_entry, missed or available")
    if any(v is not None and type(v) is not bool for v in (trade_already_taken, day_conditions_good)):
        raise TypeError("Session annotations must be explicit booleans or None")

    selected = None
    missed_before = []
    if trade_already_taken is True:
        status = "session_trade_budget_consumed"
    elif trade_already_taken is None:
        status = "session_trade_status_unresolved"
    elif day_conditions_good is False:
        status = "day_conditions_not_suitable"
    elif day_conditions_good is None:
        status = "day_conditions_unresolved"
    else:
        status = "no_available_opportunity"
        for model, state in states.items():
            if state == "unresolved":
                status = "earlier_opportunity_unresolved"
                break
            if state == "missed":
                missed_before.append(model)
                continue
            if state == "available":
                selected = model
                status = (
                    "manual_review_after_missed_opportunity"
                    if missed_before
                    else "manual_review_in_source_order"
                )
                break

    return {
        "version": "Fede_definitive_2026",
        "status": status,
        "opportunity_states": states,
        "trade_already_taken": trade_already_taken,
        "day_conditions_good": day_conditions_good,
        "selected_scenario_for_manual_review": selected,
        "missed_earlier_opportunities": missed_before,
        "m3_no_entry_fallback_satisfied": (
            selected == "M3" and m1 == m2 == "no_entry"
        ),
        "m3_after_missed_requires_adjudication": (
            selected == "M3" and bool(missed_before)
        ),
        "inputs_are_manual_adjudications": True,
        "chronology_verified_by_function": False,
        "execution_authorized": False,
        "trade_signal": False,
        "backtest_trade": False,
        "live_order": False,
    }
