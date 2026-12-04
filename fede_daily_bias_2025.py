"""Version-scoped historical Daily Bias rule from Fede's 2025 checklist.

This legacy rule is deliberately not promoted to the definitive 2026 model.
"""
from __future__ import annotations

from math import isfinite


H4_CONTEXT = {"bullish", "bearish", "ranging", "unclear", "unavailable"}


def _price(name: str, value) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a finite positive number")
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite positive number") from exc
    if not isfinite(number) or number <= 0:
        raise ValueError(f"{name} must be a finite positive number")
    return number


def classify_fede_2025_daily_bias(
    *,
    current_daily_close,
    previous_day_high,
    previous_day_low,
    current_daily_complete: bool,
    previous_day_complete: bool,
    h4_context: str = "unavailable",
) -> dict:
    """Apply the explicitly documented 2025 close-vs-prior-day-range rule.

    A close above prior-day high is bullish; below prior-day low is bearish.
    A close between or exactly on either boundary is non-directional. 4H
    context is reported as supplementary and never overrides the daily label.
    """
    if type(current_daily_complete) is not bool or type(previous_day_complete) is not bool:
        raise TypeError("daily completeness flags must be booleans")
    if h4_context not in H4_CONTEXT:
        raise ValueError(f"h4_context must be one of {sorted(H4_CONTEXT)}")

    if not previous_day_complete:
        return {
            "model_version": "Fede_2025_four_step_checklist",
            "status": "unavailable_previous_day_incomplete",
            "daily_bias": "unavailable",
            "h4_context": h4_context,
            "h4_context_alignment": "not_evaluated",
            "applicable_to_definitive_2026_model": False,
            "trade_signal": False,
        }
    if not current_daily_complete:
        return {
            "model_version": "Fede_2025_four_step_checklist",
            "status": "unavailable_current_daily_candle_incomplete",
            "daily_bias": "unavailable",
            "h4_context": h4_context,
            "h4_context_alignment": "not_evaluated",
            "applicable_to_definitive_2026_model": False,
            "trade_signal": False,
        }

    close = _price("current_daily_close", current_daily_close)
    prior_high = _price("previous_day_high", previous_day_high)
    prior_low = _price("previous_day_low", previous_day_low)
    if prior_low >= prior_high:
        raise ValueError("previous_day_low must be below previous_day_high")

    if close > prior_high:
        bias = "bullish"
    elif close < prior_low:
        bias = "bearish"
    else:
        bias = "neutral"

    if bias in {"bullish", "bearish"} and h4_context == bias:
        alignment = "agrees"
    elif bias in {"bullish", "bearish"} and h4_context in {"bullish", "bearish"}:
        alignment = "conflicts"
    elif bias == "neutral":
        alignment = "daily_non_directional"
    else:
        alignment = "h4_context_unavailable_or_non_directional"

    return {
        "model_version": "Fede_2025_four_step_checklist",
        "status": "historical_rule_calculated",
        "daily_bias": bias,
        "current_daily_close": close,
        "previous_day_high": prior_high,
        "previous_day_low": prior_low,
        "h4_context": h4_context,
        "h4_context_alignment": alignment,
        "h4_context_overrides_daily_bias": False,
        "applicable_to_definitive_2026_model": False,
        "trade_signal": False,
    }
