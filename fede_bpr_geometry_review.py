"""General BPR geometry comparator, not a Fede VPR definition or signal."""
from datetime import timedelta,timezone
from fede_2026_ifvg import detect_fvgs

def review_pair(*,bars,timeframe_minutes,as_of,first_index,second_index):
    if type(timeframe_minutes) is not int or timeframe_minutes<1:
        raise ValueError("Positive timeframe required")
    if not bars or as_of.utcoffset() is None:raise ValueError("Completed prefix required")
    step=timedelta(minutes=timeframe_minutes)
    times=[b["timestamp"] for b in bars]
    if any(t.utcoffset() is None for t in times):raise ValueError("Aware bars required")
    times=[t.astimezone(timezone.utc) for t in times]
    if times[-1]+step>as_of.astimezone(timezone.utc) or any(b-a!=step for a,b in zip(times,times[1:])):
        raise ValueError("Future or noncontiguous bars")
    if type(first_index) is not int or type(second_index) is not int or not 2<=first_index<second_index<len(bars):
        raise ValueError("Distinct chronological gap indices required")
    gaps={g.created_index:g for g in detect_fvgs(bars,timeframe_minutes)}
    if first_index not in gaps or second_index not in gaps:raise ValueError("Both FVGs must exist")
    a,b=gaps[first_index],gaps[second_index]
    lo,hi=max(a.lower,b.lower),min(a.upper,b.upper)
    overlap=a.direction!=b.direction and lo<hi
    return {"status":"opposing_fvg_overlap" if overlap else "no_positive_opposing_overlap",
        "first_gap_available_at":(times[first_index]+step).isoformat(),
        "second_gap_available_at":(times[second_index]+step).isoformat(),
        "overlap_available_at":(times[second_index]+step).isoformat() if overlap else None,
        "overlap_lower":lo if overlap else None,"overlap_upper":hi if overlap else None,
        "source_vpr_equivalence":None,"source_selection":None,"source_invalidation_rule":None,
        "source_2026_required":None,"execution_authorized":False,"trade_signal":False}
