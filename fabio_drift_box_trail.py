"""Evidence-bounded NQ drift-model box trailing review.

Consumes manually adjudicated box boundaries. It never detects boxes, creates
orders, simulates fills, or generalizes the long-side example to shorts.
"""
from __future__ import annotations

from datetime import datetime
from math import isfinite


def _price(name: str, value, tick_size: float) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a finite tick-aligned price")
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite tick-aligned price") from exc
    if not isfinite(result) or result <= 0:
        raise ValueError(f"{name} must be a finite positive price")
    units = result / tick_size
    if abs(units - round(units)) > 1e-8:
        raise ValueError(f"{name} is not aligned to tick_size")
    return result


def _aware_timestamp(name: str, value: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be an ISO timestamp with timezone")
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{name} must be an ISO timestamp with timezone") from exc
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise ValueError(f"{name} must be timezone-aware")
    return stamp


def evaluate_nq_drift_box_trail(
    *,
    entry_price,
    initial_stop,
    boxes: list[dict],
    decision_at: str,
    tick_size: float = 0.25,
) -> dict:
    """Review the source-described long NQ box sequence using manual box inputs.

    Source sequence: first box does not change the initial stop; the second
    box moves the stop to entry (risk-to-zero); each later box advances the
    stop below the immediately prior box. The exact box and trail geometry
    are not specified by the source, so every later trail price is supplied
    and documented by the caller.
    """
    if isinstance(tick_size, bool):
        raise ValueError("tick_size must be finite and positive")
    try:
        tick = float(tick_size)
    except (TypeError, ValueError) as exc:
        raise ValueError("tick_size must be finite and positive") from exc
    if not isfinite(tick) or tick <= 0:
        raise ValueError("tick_size must be finite and positive")

    entry = _price("entry_price", entry_price, tick)
    current_stop = _price("initial_stop", initial_stop, tick)
    if current_stop >= entry:
        raise ValueError("initial_stop must be below entry for the documented long-side review")

    decision = _aware_timestamp("decision_at", decision_at)
    if not isinstance(boxes, list):
        raise TypeError("boxes must be a list of manually reviewed box records")

    seen_ids = set()
    previous_available = None
    normalized = []
    for index, box in enumerate(boxes):
        if not isinstance(box, dict):
            raise TypeError(f"boxes[{index}] must be a dict")
        box_id = box.get("box_id")
        if not isinstance(box_id, str) or not box_id.strip() or box_id in seen_ids:
            raise ValueError(f"boxes[{index}] requires a unique non-empty box_id")
        seen_ids.add(box_id)
        available = _aware_timestamp(f"boxes[{index}].available_at", box.get("available_at"))
        if available > decision:
            raise ValueError(f"{box_id} was not available by decision_at")
        if previous_available is not None and available <= previous_available:
            raise ValueError("box availability timestamps must be strictly increasing")
        previous_available = available
        low = _price(f"{box_id}.low", box.get("low"), tick)
        high = _price(f"{box_id}.high", box.get("high"), tick)
        if low > high:
            raise ValueError(f"{box_id}.low cannot exceed high")
        normalized.append({
            "box_id": box_id,
            "available_at": available,
            "low": low,
            "high": high,
            "raw": box,
        })

    changes = []
    status = "sequence_reviewed"
    manual_review_reason = None

    for index, box in enumerate(normalized):
        count = index + 1
        before = current_stop
        if count == 1:
            rule = "first_box_no_source_defined_stop_change"
        elif count == 2:
            current_stop = max(current_stop, entry)
            rule = "second_box_moves_stop_to_entry_risk_to_zero"
        else:
            prior = normalized[index - 1]
            raw = box["raw"]
            reference_id = raw.get("trail_reference_box_id")
            proposed_raw = raw.get("trail_stop_below_prior_box")
            if reference_id is None or proposed_raw is None:
                status = "manual_trail_level_required"
                manual_review_reason = (
                    f"{box['box_id']} requires a manually reviewed trail price below "
                    f"the immediately prior box {prior['box_id']}"
                )
                break
            if reference_id != prior["box_id"]:
                raise ValueError(
                    f"{box['box_id']} trail_reference_box_id must be {prior['box_id']}"
                )
            proposed = _price(
                f"{box['box_id']}.trail_stop_below_prior_box", proposed_raw, tick
            )
            if proposed >= prior["low"]:
                raise ValueError(
                    f"{box['box_id']} proposed trail must be strictly below prior box {prior['box_id']} low"
                )
            if proposed <= current_stop:
                status = "manual_review_required"
                manual_review_reason = (
                    f"{box['box_id']} trail does not advance the existing long stop"
                )
                break
            current_stop = proposed
            rule = "later_box_trails_below_immediately_prior_box"

        changes.append({
            "box_id": box["box_id"],
            "box_number": count,
            "available_at": box["available_at"].isoformat(),
            "rule": rule,
            "stop_before": before,
            "stop_after": current_stop,
            "stop_changed": current_stop != before,
            "reference_box_id": (
                normalized[index - 1]["box_id"] if count >= 3 else None
            ),
        })

    return {
        "model": "Fabio_NQ_directional_drift_box_trailing",
        "direction_scope": "long_side_source_sequence_only",
        "status": status,
        "entry_price": entry,
        "initial_stop": _price("initial_stop", initial_stop, tick),
        "reviewed_boxes": len(normalized),
        "processed_boxes": len(changes),
        "current_stop_after_review": current_stop,
        "stop_at_or_beyond_entry": current_stop >= entry,
        "stop_changes": changes,
        "manual_review_reason": manual_review_reason,
        "partial_profit_policy": "no_partials_in_source_described_NQ_drift_model",
        "box_geometry_source_verified": False,
        "trail_buffer_source_verified": False,
        "fills_or_slippage_simulated": False,
        "trade_signal": False,
        "order_authorized": False,
    }
