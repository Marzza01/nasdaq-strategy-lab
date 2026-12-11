"""Expanded current-session context; only called with validated history parts."""
from datetime import datetime,timedelta
from fede_2026_bound_context_review import digest
from fede_b2026_bracket_replay import Bar
from fede_historical_geometry import events
from fede_historical_context import liquidity
from fede_2026_model_review_contract import (stamp,opening_liquidity_geometry,opening_poi_geometry,
    m1_ifvg_chronology,m1_joint_opening_sequence,m1_approach_geometry)

MIN=timedelta(minutes=1)

def rebase(*,current_session,minute_prefix,cut,candidate,chronology):
    """Rebase indices without changing original observer identity."""
    bars=[Bar(x["timestamp"],x["open"],x["high"],x["low"],x["close"]) for x in current_session]
    offset=len(bars)-len(minute_prefix)
    if offset<0 or not minute_prefix or bars[offset:]!=list(minute_prefix):
        raise ValueError("Expanded prefix suffix mismatch")
    if bars[-1].start+MIN!=cut or any(b.start!=bars[0].start+i*MIN for i,b in enumerate(bars)):
        raise ValueError("Expanded prefix chronology mismatch")
    i=candidate["identity"]
    if digest(i)!=candidate["record_id"]:raise ValueError("Original candidate identity mismatch")
    ev=events(bars,60);idx=i["gap_index"]+offset
    gap=next((g for g in ev if g["kind"]=="fvg_formed" and g["reference_index"]==idx),None)
    original=candidate["gap"]
    if gap is None or gap!=dict(original,index=original["index"]+offset,reference_index=original["reference_index"]+offset):
        raise ValueError("Expanded gap identity mismatch")
    rebased=dict(candidate,identity=dict(i,gap_index=idx),gap=gap)
    expanded_chrono=m1_ifvg_chronology(bars=bars,cut=cut,candidate=rebased)
    if expanded_chrono!=chronology:raise ValueError("Expanded IFVG chronology mismatch")
    return bars,rebased,offset,ev


def project(*,current_session,minute_prefix,cut,candidate,chronology,history_sha256,history_available_at):
    """Rebase indices for research only; retain original candidate and gap identity."""
    bars,rebased,offset,ev=rebase(current_session=current_session,minute_prefix=minute_prefix,
        cut=cut,candidate=candidate,chronology=chronology)
    i=candidate["identity"];idx=rebased["identity"]["gap_index"]
    known=stamp(datetime.fromisoformat(history_available_at))
    if not minute_prefix[0].start<=known<=cut:raise ValueError("Expanded history unavailable at decision")
    opening=opening_liquidity_geometry(cut=cut,completed_bars=len(bars),side=i["side"],
        context={"liquidity_refs":liquidity(bars,ev)},gap_index=idx)
    poi=opening_poi_geometry(bars=bars,cut=cut,side=i["side"],opening_refs=opening)
    joint=m1_joint_opening_sequence(bars=bars,cut=cut,candidate=rebased,opening=opening,poi=poi,chronology=chronology)
    approach=m1_approach_geometry(bars=bars,cut=cut,candidate=rebased,opening=opening)
    availability={}
    for key in ("first_wick","first_strict_close"):
        t=chronology[key+"_observed_at"]
        availability[key]=None if t is None else known<=stamp(datetime.fromisoformat(t))
    return dict(record_id=candidate["record_id"],history_sha256=history_sha256,
        cut=cut.isoformat(),history_available_at=known.isoformat(),
        origin=bars[0].start.isoformat(),observer_origin=minute_prefix[0].start.isoformat(),
        prepended_minutes=offset,expanded_minutes=len(bars),expanded_gap_index=idx,
        original_gap_index=i["gap_index"],reference_indices_relative_to_expanded_origin=True,
        history_declared_available_at_trigger=availability,
        earlier_geometry_is_retrospective_if_history_unavailable=True,
        opening_liquidity=opening,opening_poi=poi,opening_sequence=joint,approach_path=approach,
        source_selection_confirmed=False,provider_authenticated=False,execution_authorized=False)
