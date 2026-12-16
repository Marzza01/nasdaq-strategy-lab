"""Conservative 2026 HTF context gate for Fede's three setup scenarios.

Direction labels must come from manual/source-reviewed structure annotations.
This module does not calculate market structure or generate trade signals.
"""
from __future__ import annotations

DIRECTIONS = {"bullish", "bearish", "neutral", "unclear", "unavailable"}
SCENARIOS = {"M1", "M2", "M3"}


def evaluate_2026_htf_trend_alignment(
    scenario: str,
    trend_1h: str,
    trend_4h: str,
    trend_15m: str,
) -> dict:
    """Summarize source-reviewed 1H/4H/15m trend labels without inventing bias.

    M1 and M2 are described as trend-direction scenarios. M3 is a retracement
    fallback. A 4K 20-Aug example shows a long while the speaker describes a
    more-bearish global context; this is one counter-directional illustration,
    not a universal eligibility/direction rule. The 15:31 short is a separate
    19-Aug chart. M3 therefore remains manual-review-only.
    """
    if not isinstance(scenario, str) or scenario not in SCENARIOS:
        raise ValueError("scenario must be M1, M2 or M3")

    directions = {
        "1H": trend_1h,
        "4H": trend_4h,
        "15m": trend_15m,
    }
    for timeframe, direction in directions.items():
        if not isinstance(direction, str) or direction not in DIRECTIONS:
            raise ValueError(
                f"{timeframe} direction must be one of {sorted(DIRECTIONS)}"
            )

    values = list(directions.values())
    all_directional = all(value in {"bullish", "bearish"} for value in values)
    consensus = values[0] if all_directional and len(set(values)) == 1 else None

    if all_directional and consensus:
        alignment = "aligned"
    elif all_directional:
        alignment = "mixed"
    else:
        alignment = "insufficient_or_non_directional"

    if scenario in {"M1", "M2"}:
        status = "trend_aligned" if alignment == "aligned" else "manual_review_required"
        candidate_direction = consensus
        scenario_rule = "follow_1h_4h_15m_trend"
    else:
        status = "manual_review_required"
        candidate_direction = None
        scenario_rule = "retracement_direction_not_generalized_from_single_example"

    return {
        "version": "Fede_definitive_2026",
        "status": status,
        "scenario": scenario,
        "source_reviewed_trend_annotations": directions,
        "htf_alignment": alignment,
        "htf_consensus_direction": consensus,
        "candidate_direction_for_m1_m2_context_only": (
            candidate_direction if scenario in {"M1", "M2"} else None
        ),
        "scenario_rule": scenario_rule,
        "manual_review_required": True,
        "daily_bias_pdh_pdl_formula_applied": False,
        "trade_signal": False,
    }
