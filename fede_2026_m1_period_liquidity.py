"""Daily/weekly geometry from validated nominal sessions, never a source selector."""
from datetime import datetime,date,time,timedelta
from fede_2026_source_schedule import NY
from fede_2026_expanded_htf_context import sessions_before
from fede_2026_model_review_contract import (htf_history_plan,htf_context_geometry,stamp,bound_minute_prefix)
from fede_2026_bound_context_review import digest
from fede_day17_19_execution_review import ticks

MIN=timedelta(minutes=1)

def inventory(parts,*,origin,cut,days,include_reach=False):
    plan=htf_history_plan(origin,days)
    local=origin.astimezone(NY);day=local.date()+timedelta(days=local.hour>=18)
    if not origin<cut<=datetime.combine(day,time(17),NY) or (cut-origin)%MIN:
        raise ValueError("Invalid period cutoff")
    ranges=plan["ranges"][:-1]+[(plan["ranges"][-1][0],cut)]
    if len(parts)!=len(ranges):raise ValueError("Period session count mismatch")
    daily={}
    for j,(p,(start,end)) in enumerate(zip(parts,ranges)):
        if not p or len(p)!=(end-start)//MIN or any(b["timestamp"]!=start+i*MIN for i,b in enumerate(p)):
            raise ValueError("Incomplete period session")
        if j==len(parts)-1:continue
        d=end.astimezone(NY).date()
        daily[d]=dict(high=max(ticks(b["high"]) for b in p),low=min(ticks(b["low"]) for b in p),
            close=ticks(p[-1]["close"]),available_at=end)
    rolls=[date.fromisoformat(r["roll_date"]) for r in plan["roll_boundaries"]]
    def crosses(a,b):return any(a<r<=b for r in rolls)
    refs=[];skipped=[]
    current=ticks(parts[-1][-1]["close"])
    def add(kind,ds,lo,hi,direction,classification=None):
        a,b=ds[0],ds[-1];av=daily[b]["available_at"]
        relation="above" if lo>current else "below" if hi<current else "intersects"
        # Calendar roll is a lead-policy boundary, not proof of a contract change.
        r=dict(kind=kind,period_dates=[d.isoformat() for d in ds],lower_ticks=lo,upper_ticks=hi,
            geometry_direction=direction,position_vs_completed_close=relation,available_at=av.isoformat(),
            policy_roll_between_reference_and_decision=crosses(b,day),
            historical_2025_classification=classification,definitive_2026_classification=None)
        if include_reach:
            from fede_2026_m1_period_reach import observe
            r["reach"]=observe(r,parts,cut,plan)
        refs.append(r)
    prior=sessions_before(day,1)[0]
    if prior in daily:
        q=daily[prior]
        for kind,k,side,cls in (("PDH","high",1,"ERL"),("PDL","low",-1,"ERL"),("PDCC","close",None,None)):
            add(kind,[prior],q[k],q[k],side,cls)
    else:skipped.append("previous_nominal_day_missing")
    monday=day-timedelta(days=day.weekday()+7)
    week=[monday+timedelta(days=i) for i in range(5)]
    if all(d in daily for d in week) and not crosses(week[0],week[-1]):
        hi=max(daily[d]["high"] for d in week);lo=min(daily[d]["low"] for d in week)
        add("PWH",week,hi,hi,1);add("PWL",week,lo,lo,-1)
    else:skipped.append("previous_full_week_incomplete_or_roll_inside")
    nominal=sessions_before(day,days)
    eligible=0
    for j in range(2,len(nominal)):
        ds=nominal[j-2:j+1]
        if not all(d in daily for d in ds) or crosses(ds[0],ds[-1]):
            skipped.append("daily_triplet_excluded:"+ds[-1].isoformat());continue
        eligible+=1
        a,b=daily[ds[0]],daily[ds[-1]]
        if b["low"]>a["high"]:add("daily_fvg",ds,a["high"],b["low"],1,"IRL")
        elif b["high"]<a["low"]:add("daily_fvg",ds,b["high"],a["low"],-1,"IRL")
    return dict(cut=cut.isoformat(),nominal_prior_weekdays=days,completed_daily_sessions=len(daily),
        eligible_daily_triplets=eligible,previous_week_dates=[d.isoformat() for d in week],references=refs,
        exclusions=skipped,coverage= {k:v for k,v in plan.items() if k!="ranges"},
        nominal_session_anchor="NY18_to_17",historical_definition_scope="2025_Day22_Day32_daily_only",
        current_incomplete_day_excluded=True,weekly_classification_inferred=False,
        price_position_not_dol_direction=True,source_dol_selected=None,source_rule_confirmed=False,
        lifecycle_evaluated=False,provider_authenticated=False,execution_authorized=False)

def from_observer(*,output,prefix_rows,record_id,htf_history,include_reach=False):
    if htf_history is None:raise ValueError("Period liquidity requires bound history")
    p=output["payload"]
    if digest(p)!=output["payload_sha256"]:raise ValueError("Period observer integrity mismatch")
    matches=[(o,c) for o in p["observations"] if o["cadence"]==60
        for c in o["candidate_geometry"] if c["record_id"]==record_id]
    if len(matches)!=1:raise ValueError("Period candidate unavailable")
    o,c=matches[0];i=c["identity"]
    if digest(i)!=record_id or i["cut"]!=p["cut"] or i["config_sha256"]!=p["config_sha256"] or i["cadence"]!=60:
        raise ValueError("Period candidate identity mismatch")
    bars=bound_minute_prefix(p,prefix_rows,o["completed_bars"])
    h=htf_context_geometry(payload=p,minute_prefix=bars,prefix_rows=prefix_rows,history=htf_history,include_period_parts=True)
    return bound_inventory(h["period_parts"],origin=bars[0].start,cut=stamp(datetime.fromisoformat(p["cut"])),
        days=htf_history["payload"].get("nominal_prior_weekdays",5),include_reach=include_reach,
        record_id=record_id,observer_payload_sha256=output["payload_sha256"],history_sha256=h["history_sha256"],
        history_available_at=htf_history["payload"]["available_at"])


def bound_inventory(parts,*,origin,cut,days,include_reach,record_id,observer_payload_sha256,history_sha256,history_available_at):
    """Internal helper for already validated parts; no receipt authentication."""
    known=stamp(datetime.fromisoformat(history_available_at))
    if not origin<=known<=cut:raise ValueError("Period history unavailable at cutoff")
    result=inventory(parts,origin=origin,cut=cut,days=days,include_reach=include_reach)
    identity=dict(record_id=record_id,observer_payload_sha256=observer_payload_sha256,
        history_sha256=history_sha256,cut=result["cut"])
    for r in result["references"]:
        r["geometry_available_at"]=r["available_at"]
        r["available_at"]=max(known,stamp(datetime.fromisoformat(r["available_at"]))).isoformat()
        if include_reach:
            r["reach"]["history_declared_available_at"]=known.isoformat()
            r["reach"]["earlier_observations_retrospective_not_receipt_evidence"]=True
        r["reference_id"]=digest(dict(identity=identity,reference=r))
    return dict(**result,**{k:v for k,v in identity.items() if k!="cut"},
        history_available_at=known.isoformat(),same_contract_authenticated=False)

def bind_period(inv,selection,*,local_direction,final_reference_ticks,tp_ticks):
    if not isinstance(selection,dict) or set(selection)!={"reference_id","direction"}:
        raise ValueError("Exact period DOL declaration required")
    d=selection["direction"]
    if type(d) is not int or d not in (-1,1):raise ValueError("Explicit period DOL direction required")
    matches=[r for r in inv["references"] if r["reference_id"]==selection["reference_id"]]
    if len(matches)!=1:raise ValueError("Period DOL reference absent from bound inventory")
    r=matches[0];lo,hi=r["lower_ticks"],r["upper_ticks"]
    def relation(px):
        if lo<=px<=hi:return "within_contextual_reference"
        return "before_contextual_reference" if d*(px-(lo if d==1 else hi))<0 else "beyond_contextual_reference"
    if "reach" not in r:raise ValueError("Period DOL requires reach observations")
    return dict(reference=r,inventory_sha256=digest(inv),history_sha256=inv["history_sha256"],
        declared_context_direction=d,context_and_local_direction_match=d==local_direction,
        final_reference_relation=relation(final_reference_ticks),tp_relation=relation(tp_ticks),
        source_scope="definitive_2026_research",source_internal_external_classification=None,
        source_dol_selected=False,source_local_target_before_dol_required=None,
        source_reach_definition_confirmed=False,execution_authorized=False)
