"""F01-05 historical rule guard: a sweep alone cannot reverse reviewed bias."""

from fede_context_rules import can_descend_for_execution


def review_bias(*, prior_bias, event, clear_4h, clear_medium_context):
    """Apply the historical Day 22 and Day 37 negative criteria only.

    The caller supplies source-reviewed labels. Day 22 14:42-15:17 preserves
    the established Daily direction after a sweep without opposite structure
    break. Day 37 14:14-14:35 stops descent when the 4H context is unclear.
    An opposite break triggers review; it never sets a new bias here.
    This is not a definitive 2026 rule, an entry filter or a signal.
    """
    if prior_bias not in {"bullish", "bearish", "unresolved"}:
        raise ValueError("unsupported reviewed bias")
    if event not in {"sweep_without_opposite_break", "opposite_break", "unresolved"}:
        raise ValueError("unsupported evidence label")
    clear = can_descend_for_execution(clear_4h, clear_medium_context)
    preserved = (
        prior_bias if event == "sweep_without_opposite_break"
        and prior_bias != "unresolved" else None
    )
    return {
        "source_version": "historical_bootcamp_2025",
        "preserved_reviewed_bias": preserved,
        "requires_new_bias_review": preserved is None,
        "lower_timeframe_review_allowed": clear,
        "automated_bias_flip": False,
        "trade_signal": False,
    }
