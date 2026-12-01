"""Fede Day-28 single-clear-FVG path gate.
Requires a manually adjudicated liquidity target and manual visual clarity review.
It never selects liquidity, decides that a gap is visually clear, or emits a trade.
"""
from __future__ import annotations
from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import Any
from fede_2026_ifvg import detect_fvgs, fvgs_on_path

def evaluate_single_clear_fvg_path(timeframes: Mapping[int, Sequence[Mapping[str, Any]]], *,
    current_price: float | None, liquidity_target: float | None,
    as_of_indices: Mapping[int, int], visual_review: Mapping[int, bool | None]) -> dict[str, Any]:
    if current_price is None or liquidity_target is None:
        return {"status":"needs_manual_liquidity_target","eligible":False,"timeframes":[]}
    current=float(current_price); target=float(liquidity_target)
    if current == target: raise ValueError("current price and liquidity target must differ")
    if not timeframes: raise ValueError("at least one timeframe is required")
    reports=[]; eligible=[]; pending=[]
    for tf in sorted(timeframes):
        if isinstance(tf,bool) or not isinstance(tf,int) or tf<=0:
            raise ValueError("timeframe keys must be positive integers")
        bars=list(timeframes[tf])
        if not bars:
            reports.append({"timeframe_minutes":tf,"status":"no_bars","path_fvg_count":0}); continue
        if tf not in as_of_indices: raise ValueError(f"missing as_of_index for {tf}m")
        asof=as_of_indices[tf]
        if isinstance(asof,bool) or not isinstance(asof,int) or asof<0 or asof>=len(bars):
            raise ValueError(f"invalid as_of_index for {tf}m")
        fvgs=detect_fvgs(bars,timeframe_minutes=tf)
        path=fvgs_on_path(fvgs,current,target,as_of_index=asof)
        review=visual_review.get(tf)
        if review is not None and not isinstance(review,bool):
            raise TypeError(f"visual review for {tf}m must be bool or None")
        if len(path)==1 and review is True:
            status="one_gap_visually_confirmed"; eligible.append(tf)
        elif len(path)==1 and review is None:
            status="one_gap_pending_visual_review"; pending.append(tf)
        elif len(path)==1:
            status="one_gap_rejected_as_unclear"
        elif len(path)>1:
            status="multiple_gaps_change_timeframe"
        else:
            status="no_gap_on_path"
        reports.append({"timeframe_minutes":tf,"status":status,"path_fvg_count":len(path),
            "zones":[{"created_index":g.created_index,"direction":g.direction,
                      "lower":g.lower,"upper":g.upper} for g in path],
            "visual_review":review})
    if len(eligible)==1: status="single_clear_fvg_confirmed"; selected=eligible[0]
    elif len(eligible)>1: status="manual_timeframe_selection_required"; selected=None
    elif pending: status="needs_manual_visual_review"; selected=None
    else: status="blocked_no_single_clear_fvg_on_any_timeframe"; selected=None
    evidence_value = True if status == "single_clear_fvg_confirmed" else (
        False if status == "blocked_no_single_clear_fvg_on_any_timeframe" else None
    )
    return {"status":status,"eligible":len(eligible)==1,"selected_timeframe_minutes":selected,
        "single_clear_fvg_on_path_evidence":evidence_value,
        "eligible_timeframes":eligible,"pending_visual_timeframes":pending,"timeframes":reports,
        "scope":"day28_path_condition_only_not_trade_signal"}



def apply_path_gate_to_evidence(evidence: Any, path_result: Mapping[str, Any]) -> Any:
    """Copy the Day-28 path verdict into B2026Evidence without mutating the source row."""
    if not hasattr(evidence, "single_clear_fvg_on_path"):
        raise TypeError("evidence must expose single_clear_fvg_on_path")
    value=path_result.get("single_clear_fvg_on_path_evidence")
    if value not in (True,False,None):
        raise ValueError("path result lacks a valid evidence value")
    try:
        return replace(evidence,single_clear_fvg_on_path=value)
    except TypeError as exc:
        raise TypeError("evidence must be a dataclass compatible with B2026Evidence") from exc
