"""Source-bounded Fabio VSA effort/result observations.

This is a descriptive feature module, not a reproduction of Deep-M Effort,
NASDAQ Effort, Deep Trades, or any proprietary DeepCharts calculation.
No trading signals or orders are generated.
"""
from __future__ import annotations

from math import isfinite
from numbers import Real


def _number(name: str, value: Real) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(f"{name} must be a real number")
    result = float(value)
    if not isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result


def classify_effort_result(
    volume: Real,
    reference_volume: Real,
    price_change_ticks: Real,
    *,
    high_effort_ratio: Real,
    low_effort_ratio: Real,
    weak_result_ticks: Real,
    strong_result_ticks: Real,
) -> dict:
    """Classify only the two qualitative VSA relationships described by Fabio.

    All thresholds are mandatory caller inputs. They are research parameters,
    not thresholds attributed to Fabio or DeepCharts.
    """
    volume = _number("volume", volume)
    reference_volume = _number("reference_volume", reference_volume)
    price_change_ticks = _number("price_change_ticks", price_change_ticks)
    high_effort_ratio = _number("high_effort_ratio", high_effort_ratio)
    low_effort_ratio = _number("low_effort_ratio", low_effort_ratio)
    weak_result_ticks = _number("weak_result_ticks", weak_result_ticks)
    strong_result_ticks = _number("strong_result_ticks", strong_result_ticks)

    if volume < 0:
        raise ValueError("volume must be non-negative")
    if reference_volume <= 0:
        raise ValueError("reference_volume must be positive")
    if high_effort_ratio <= 1:
        raise ValueError("high_effort_ratio must be greater than 1")
    if not 0 < low_effort_ratio < 1:
        raise ValueError("low_effort_ratio must be between 0 and 1")
    if weak_result_ticks < 0 or strong_result_ticks <= weak_result_ticks:
        raise ValueError("strong_result_ticks must exceed non-negative weak_result_ticks")

    effort_ratio = volume / reference_volume
    result_ticks = abs(price_change_ticks)
    direction = 1 if price_change_ticks > 0 else (-1 if price_change_ticks < 0 else 0)

    if effort_ratio >= high_effort_ratio and result_ticks <= weak_result_ticks:
        observation = "high_effort_weak_result"
        interpretation = "potential_absorption_or_decision_area"
    elif effort_ratio <= low_effort_ratio and result_ticks >= strong_result_ticks:
        observation = "low_effort_strong_result"
        interpretation = "path_of_least_resistance_candidate"
    else:
        observation = "unclassified_effort_result"
        interpretation = "no_source_defined_conclusion"

    return {
        "volume_effort_ratio": effort_ratio,
        "absolute_price_result_ticks": result_ticks,
        "price_result_direction": direction,
        "observation": observation,
        "interpretation": interpretation,
        "thresholds": {
            "high_effort_ratio": high_effort_ratio,
            "low_effort_ratio": low_effort_ratio,
            "weak_result_ticks": weak_result_ticks,
            "strong_result_ticks": strong_result_ticks,
        },
        "threshold_origin": "caller_supplied_research_parameters_not_Fabio_rules",
        "passive_absorption_proven": False,
        "deep_m_effort_reproduction": False,
        "trade_signal": False,
    }


def evaluate_context_gate(
    *,
    poi_preframed: bool,
    bias_aligned: bool,
    retest_confirmed: bool,
    within_timing_window: bool,
) -> dict:
    """Return manual-review eligibility under Fabio's stated context filters."""
    values = {
        "poi_preframed": poi_preframed,
        "bias_aligned": bias_aligned,
        "retest_confirmed": retest_confirmed,
        "within_timing_window": within_timing_window,
    }
    if any(type(value) is not bool for value in values.values()):
        raise TypeError("all context gate inputs must be booleans")
    blocked = [name for name, passed in values.items() if not passed]
    return {
        "manual_review_eligible": not blocked,
        "blocked_reasons": blocked,
        "execution_authorized": False,
        "trade_signal": False,
    }


def classify_aggressor_reward(
    bid_volume: Real,
    ask_volume: Real,
    price_change_ticks: Real,
    *,
    balanced_effort_low: Real,
    balanced_effort_high: Real,
    dominant_effort_ratio: Real,
    min_result_ticks: Real,
) -> dict:
    """Describe which executed side was rewarded without claiming passive absorption.

    Bid/ask executions are coarse aggressive-flow proxies. They do not reveal
    resting liquidity, queue changes, iceberg replenishment or order granularity.
    Every threshold is a caller-supplied research parameter, not a Fabio rule.
    """
    bid_volume = _number("bid_volume", bid_volume)
    ask_volume = _number("ask_volume", ask_volume)
    price_change_ticks = _number("price_change_ticks", price_change_ticks)
    balanced_effort_low = _number("balanced_effort_low", balanced_effort_low)
    balanced_effort_high = _number("balanced_effort_high", balanced_effort_high)
    dominant_effort_ratio = _number("dominant_effort_ratio", dominant_effort_ratio)
    min_result_ticks = _number("min_result_ticks", min_result_ticks)

    if bid_volume < 0 or ask_volume < 0:
        raise ValueError("bid_volume and ask_volume must be non-negative")
    if not bid_volume + ask_volume > 0:
        raise ValueError("at least one executed side must have positive volume")
    if not 0 < balanced_effort_low < 1 < balanced_effort_high < dominant_effort_ratio:
        raise ValueError("balanced effort bounds must straddle 1 and remain below dominance ratio")
    if balanced_effort_low < 1 / dominant_effort_ratio:
        raise ValueError("balanced effort lower bound overlaps seller-dominance region")
    if dominant_effort_ratio <= 1:
        raise ValueError("dominant_effort_ratio must be greater than 1")
    if min_result_ticks < 0:
        raise ValueError("min_result_ticks must be non-negative")
    if not bid_volume.is_integer() or not ask_volume.is_integer():
        raise ValueError("executed volumes must be integer quantities")

    ratio = ask_volume / bid_volume if bid_volume > 0 else None
    if ratio is None or ratio >= dominant_effort_ratio:
        effort_state = "buyers_dominant"
        aggressor_direction = 1
    elif ratio <= 1 / dominant_effort_ratio:
        effort_state = "sellers_dominant"
        aggressor_direction = -1
    elif balanced_effort_low <= ratio <= balanced_effort_high:
        effort_state = "balanced"
        aggressor_direction = 0
    else:
        effort_state = "mixed"
        aggressor_direction = 0

    result_direction = 1 if price_change_ticks > 0 else (-1 if price_change_ticks < 0 else 0)
    result_ticks = abs(price_change_ticks)
    rewarded_side = None
    unrewarded_side = None
    if result_direction and result_ticks >= min_result_ticks:
        rewarded_side = "buyers" if result_direction > 0 else "sellers"
        if effort_state == "balanced":
            unrewarded_side = "sellers" if rewarded_side == "buyers" else "buyers"
            observation = "balanced_effort_result_asymmetry"
            interpretation = (
                "buyers_rewarded_sellers_not_rewarded_candidate"
                if rewarded_side == "buyers"
                else "sellers_rewarded_buyers_not_rewarded_candidate"
            )
        elif effort_state in ("buyers_dominant", "sellers_dominant"):
            if result_direction == aggressor_direction:
                observation = "dominant_aggression_rewarded"
                interpretation = "dominant_side_effort_and_result_aligned"
            else:
                unrewarded_side = "buyers" if effort_state == "buyers_dominant" else "sellers"
                observation = "dominant_aggression_not_rewarded"
                interpretation = "dominant_aggressor_not_rewarded_candidate"
        else:
            observation = "mixed_effort_directional_result"
            interpretation = "no_source_defined_side_conclusion"
    elif effort_state in ("buyers_dominant", "sellers_dominant") and result_ticks < min_result_ticks:
        observation = "dominant_aggression_weak_result"
        interpretation = "potential_absorption_or_decision_area_not_proven"
    elif effort_state == "balanced":
        observation = "balanced_effort_weak_result"
        interpretation = "no_directional_result"
    else:
        observation = "unclassified_side_effort_result"
        interpretation = "no_source_defined_side_conclusion"

    return {
        "bid_executed_volume": int(bid_volume),
        "ask_executed_volume": int(ask_volume),
        "ask_to_bid_effort_ratio": ratio,
        "effort_state": effort_state,
        "price_change_ticks": price_change_ticks,
        "price_result_direction": result_direction,
        "absolute_price_result_ticks": result_ticks,
        "rewarded_side": rewarded_side,
        "unrewarded_side_candidate": unrewarded_side,
        "observation": observation,
        "interpretation": interpretation,
        "thresholds": {
            "balanced_effort_low": balanced_effort_low,
            "balanced_effort_high": balanced_effort_high,
            "dominant_effort_ratio": dominant_effort_ratio,
            "min_result_ticks": min_result_ticks,
        },
        "threshold_origin": "caller_supplied_research_parameters_not_Fabio_rules",
        "passive_absorption_proven": False,
        "order_granularity_available": False,
        "deep_m_effort_reproduction": False,
        "trade_signal": False,
    }
