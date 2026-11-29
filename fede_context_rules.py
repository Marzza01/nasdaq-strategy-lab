"""Small, source-traceable Fede rule guards; not a complete entry strategy.
The caller must supply the already identified sweep and CISD anchor.
"""
from __future__ import annotations

from math import isfinite


def cisd_confirmation(side: int, close: float, anchor_level: float, key_liquidity_swept: bool) -> int:
    """Return +1/-1 only after a key-liquidity sweep and body close beyond CISD anchor.

    The anchor itself is intentionally external: the source describes a last opposing
    candle/series and mentions close/open boundaries without a single unambiguous
    mechanical selection rule. This function does not detect swings or the anchor.
    """
    if side not in (-1, 1):
        raise ValueError("side must be -1 or 1")
    if not isinstance(key_liquidity_swept, bool):
        raise TypeError("key_liquidity_swept must be bool")
    if not key_liquidity_swept:
        return 0
    if side == 1 and close > anchor_level:
        return 1
    if side == -1 and close < anchor_level:
        return -1
    return 0


def liquidity_objective_touched(direction: int, bar_high: float, bar_low: float, objective_price: float) -> bool:
    """Detect an externally selected liquidity target touched within an OHLC bar.

    direction must already be established by a reviewed setup. This helper
    does not select the target or infer a bullish/bearish SMT mapping. OHLC
    only proves the range touched the price by bar close; it cannot timestamp
    the intrabar touch or establish the path taken.
    """
    if direction not in (-1, 1):
        raise ValueError("direction must be -1 or 1")
    try:
        high, low, target = float(bar_high), float(bar_low), float(objective_price)
    except (TypeError, ValueError) as exc:
        raise ValueError("bar_high, bar_low and objective_price must be numeric") from exc
    if not all(isfinite(value) for value in (high, low, target)):
        raise ValueError("bar_high, bar_low and objective_price must be finite")
    if low > high:
        raise ValueError("bar_low cannot exceed bar_high")
    return high >= target if direction == 1 else low <= target


def continuation_smt(smt_side: int, higher_timeframe_bias: int, objective_reached: bool = False) -> int:
    """Keep only an already-normalized SMT direction aligned with HTF continuation.

    This does not infer bullish/bearish direction from which of NQ or ES swept a
    pivot; that source-specific mapping remains under visual review.
    """
    if smt_side not in (-1, 0, 1):
        raise ValueError("smt_side must be -1, 0 or 1")
    if higher_timeframe_bias not in (-1, 0, 1):
        raise ValueError("higher_timeframe_bias must be -1, 0 or 1")
    if not isinstance(objective_reached, bool):
        raise TypeError("objective_reached must be bool")
    if objective_reached or not smt_side or not higher_timeframe_bias:
        return 0
    return smt_side if smt_side == higher_timeframe_bias else 0


def can_descend_for_execution(higher_timeframe_clear: bool, medium_timeframe_clear: bool) -> bool:
    """Do not descend into low timeframes unless higher and medium context are clear."""
    if not isinstance(higher_timeframe_clear, bool) or not isinstance(medium_timeframe_clear, bool):
        raise TypeError("clarity flags must be bool")
    return higher_timeframe_clear and medium_timeframe_clear
