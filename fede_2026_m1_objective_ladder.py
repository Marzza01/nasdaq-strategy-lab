"""M1 trigger-bound distance ladder, not a source target ranking."""
from datetime import datetime,timedelta
from fede_2026_bound_context_review import digest

MIN=timedelta(minutes=1)
TRIGGERS=("first_wick_observed_at","first_strict_close_observed_at")

def build_ladder(*,record_id,cut,side,local,htf):
    if not isinstance(record_id,str) or not record_id or type(side) is not int or side not in (-1,1) or cut.utcoffset() is None:
        raise ValueError("Invalid ladder identity")
    if htf is not None and htf["cut"]!=cut.isoformat():
        # Compare clocks rather than representation of timezone.
        if datetime.fromisoformat(htf["cut"])!=cut:raise ValueError("HTF ladder cutoff mismatch")
    complete=htf is not None and htf["status"]=="completed_bar_geometry_only"
    groups={}
    def add(p,scope):
        d=p["distance_ticks"]
        if type(d) is not int or d<=0 or datetime.fromisoformat(p["available_at"])>cut:
            raise ValueError("Invalid forward reference")
        hit=p["first_directional_threshold_at"]
        if hit is not None and datetime.fromisoformat(hit)>cut:
            raise ValueError("Future threshold")
        if p["threshold_unobserved"]!=(hit is None):raise ValueError("Threshold state mismatch")
        ref=dict(scope=scope,reference_bar_start=p["reference_bar_start"],available_at=p["available_at"],
            timeframe_minutes=1 if scope=="observer_prefix" else p["timeframe_minutes"],
            widths=p["pivot_widths"] if scope=="observer_prefix" else [p["pivot_width"]],
            anchor=None if scope=="observer_prefix" else p["anchor"],
            session_scope=None if scope=="observer_prefix" else p["session_scope"],
            first_directional_threshold_at=hit,
            coverage_gap_count=None if scope=="observer_prefix" else p["unobserved_intervals_after_confirmation"])
        groups.setdefault(d,[]).append(ref)
    for p in local["point_references"]:add(p,"observer_prefix")
    if complete:
        for p in htf["point_references"]:add(p,"htf")
    levels=[]
    for d,refs in sorted(groups.items()):
        refs=sorted(refs,key=digest)
        if len({digest(r) for r in refs})!=len(refs):raise ValueError("Duplicate reference")
        levels.append(dict(level_id=digest(dict(record_id=record_id,cut=cut.isoformat(),side=side,distance_ticks=d,references=refs)),
            distance_ticks=d,references=refs,
            any_threshold_unobserved=any(r["first_directional_threshold_at"] is None for r in refs),
            all_threshold_unobserved=all(r["first_directional_threshold_at"] is None for r in refs),
            local_reference=any(r["scope"]=="observer_prefix" for r in refs),
            htf_reference=any(r["scope"]=="htf" for r in refs),
            distinct_timeframes=sorted({r["timeframe_minutes"] for r in refs})))
    return dict(record_id=record_id,cut=cut.isoformat(),side=side,levels=levels,
        level_count=len(levels),reference_count=sum(len(l["references"]) for l in levels),
        local_htf_coincident_levels=sum(l["local_reference"] and l["htf_reference"] for l in levels),
        all_threshold_unobserved_levels=sum(l["all_threshold_unobserved"] for l in levels),
        htf_status="available_geometry" if complete else "not_available_at_trigger",
        ordered_by_distance_not_source_priority=True,source_contextual_dol=None,
        source_intermediate=None,source_final_target=None,source_internal_external_classification=None,
        source_target_rule_confirmed=False,execution_authorized=False)

def trigger_ladders(*,record_id,minute_prefix,side,chronology,htf_objectives):
    from fede_2026_model_review_contract import m1_objective_path_geometry
    out={}
    for k in TRIGGERS:
        if chronology[k] is None:
            out[k]=None;continue
        cut=datetime.fromisoformat(chronology[k])
        prefix=[b for b in minute_prefix if b.start+MIN<=cut]
        if not prefix or prefix[-1].start+MIN!=cut:raise ValueError("Missing trigger prefix")
        local=m1_objective_path_geometry(bars=prefix,cut=cut,side=side)
        htf=htf_objectives["trigger_snapshots"][k] if htf_objectives is not None else None
        out[k]=build_ladder(record_id=record_id,cut=cut,side=side,local=local,htf=htf)
    return out

def compare_declared_final(ladder,level_id):
    """Explicit final point hypothesis only; no automatic target or BE selection."""
    matches=[l for l in ladder["levels"] if l["level_id"]==level_id]
    if len(matches)!=1:raise ValueError("Final hypothesis not in bound ladder")
    final=matches[0];near=[l for l in ladder["levels"] if l["distance_ticks"]<final["distance_ticks"]]
    local=[l for l in near if l["local_reference"]]
    untouched_local=[l for l in local if any(r["scope"]=="observer_prefix" and r["first_directional_threshold_at"] is None for r in l["references"])]
    return dict(record_id=ladder["record_id"],cut=ladder["cut"],side=ladder["side"],
        declared_final_level_id=level_id,declared_final_distance_ticks=final["distance_ticks"],
        intermediate_level_ids=[l["level_id"] for l in near],
        nearest_local_comparator=local[0]["level_id"] if local else None,
        nearest_local_threshold_unobserved_comparator=untouched_local[0]["level_id"] if untouched_local else None,
        source_selected_intermediate=None,source_selected_final=None,
        source_break_even_rule_confirmed=False,break_even_authorized=False,
        execution_authorized=False,trade_signal=False)
