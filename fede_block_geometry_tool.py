"""Explicit block/overlap geometry on the structural workspace, not source labels."""
from datetime import datetime
from fede_structure_liquidity_poi_tool import inventory,clock,MIN
from fede_2026_asia_pm_candidates import aggregate
from fede_2026_bound_context_review import digest
from fede_reference_geometry import scan_reference

def checked(output,bars):
    p=output["payload"]
    if digest(p)!=output["payload_sha256"]:raise ValueError("Inventory integrity mismatch")
    tfs=sorted({x["timeframe"] for x in p["configurations"]})
    widths=sorted({x["width"] for x in p["configurations"]})
    fresh=inventory(bars=bars,cut=datetime.fromisoformat(p["cut"]),timeframes=tfs,widths=widths)
    if any(p.get(k)!=v for k,v in fresh["payload"].items()):raise ValueError("Inventory prefix or geometry mismatch")
    origin=clock(bars[0]["timestamp"])
    data=[dict(timestamp=clock(b["timestamp"]),**{k:float(b[k]) for k in ("open","high","low","close")}) for b in bars]
    return p,origin,data

def selected(rows,rid):
    found=[x for x in rows if x["reference_id"]==rid]
    if len(found)!=1:raise ValueError("Reference absent or ambiguous")
    return found[0]

def lifecycle(data,origin,start,tf,side,lo,hi):
    def at(n):return (origin+n*MIN).isoformat() if n is not None else None
    scan=scan_reference(data,start=start,lower=lo,upper=hi,direction=-side,native_tf=tf)
    return dict(first_overlap_at=at(scan["overlap"]),first_wick_beyond_at=at(scan["wick"]),first_minute_close_beyond_at=at(scan["close"]),
                first_native_close_beyond_at=at(scan["native_close"]),first_overlap_after_native_close_at=at(scan["post_native_overlap"]),
                same_native_close_bar_not_retest=True,source_mitigation_confirmed=False)

def block(*,output,bars,pivot_id):
    p,origin,data=checked(output,bars);r=selected(p["liquidity"],pivot_id)
    tf=r["timeframe"];side=r["side"];cross=r["first_native_close_breach_at"]
    base=dict(inventory_sha256=output["payload_sha256"],pivot=r,source_ob_selected=None,
              source_breaker_selected=None,source_reject_block_selected=None,execution_authorized=False)
    if cross is None:return dict(**base,status="native_close_break_not_observed",zones=[])
    end=(datetime.fromisoformat(cross)-origin)//MIN
    agg=aggregate(data[:end],tf);break_idx=len(agg)-1
    pivot_idx=(datetime.fromisoformat(r["bar_start"])-origin)//(tf*MIN)
    # Explicit engineering search: from the chosen pivot through the bar before its first native close break.
    candidates=[i for i in range(pivot_idx,break_idx) if side*(agg[i]["close"]-agg[i]["open"])<0]
    if not candidates:return dict(**base,status="no_opposing_candle_in_search_window",zones=[])
    i=candidates[-1];j=i
    while j>pivot_idx and side*(agg[j-1]["close"]-agg[j-1]["open"])<0:j-=1
    a=agg[i];series=agg[j:i+1]
    variants=(("last_full",a["low"],a["high"]),("last_body",min(a["open"],a["close"]),max(a["open"],a["close"])),
              ("series_full",min(x["low"] for x in series),max(x["high"] for x in series)))
    zones=[]
    for name,lo,hi in variants:
        z=dict(variant=name,lower=lo,upper=hi,side=side,timeframe=tf,
               candle_start=a["timestamp"].isoformat(),series_start=agg[j]["timestamp"].isoformat(),available_at=cross)
        z["reference_id"]=digest(dict(pivot_id=pivot_id,**z))
        z.update(lifecycle(data,origin,end,tf,side,lo,hi))
        z["close_then_later_overlap_geometry"]=z["first_overlap_after_native_close_at"] is not None
        zones.append(z)
    return dict(**base,status="opposing_candle_geometry",search_scope="pivot_to_prebreak_bar",
                zones=zones,source_structure_shift_confirmed=False,source_quality_confirmed=False)

def overlap(*,output,bars,first_id,second_id):
    # Load the optional generic overlap comparator only for an explicit overlap review.
    from fede_bpr_geometry_review import review_pair
    p,origin,data=checked(output,bars);a=selected(p["poi"],first_id);b=selected(p["poi"],second_id)
    if a["timeframe"]!=b["timeframe"]:raise ValueError("Same timeframe required for pair comparator")
    tf=a["timeframe"];n=len(data)//tf*tf
    agg=aggregate(data[:n],tf)
    i,j=[(datetime.fromisoformat(x["bar_start"])-origin)//(tf*MIN) for x in (a,b)]
    result=review_pair(bars=agg,timeframe_minutes=tf,as_of=datetime.fromisoformat(p["cut"]),first_index=i,second_index=j)
    life=None
    if result["overlap_available_at"] is not None:
        start=(datetime.fromisoformat(result["overlap_available_at"])-origin)//MIN
        life=lifecycle(data,origin,start,tf,b["side"],result["overlap_lower"],result["overlap_upper"])
    return dict(inventory_sha256=output["payload_sha256"],first=a,second=b,geometry=result,lifecycle=life,
                lifecycle_direction_convention="second_gap_direction",source_bpr_selected=None,source_vpr_selected=None,
                execution_authorized=False)


def block_at(*,output,bars,pivot_id,selection_at):
    """Replay existing block geometry at a declared completed-minute selection.

    The selection is not authenticated. Report first observations only, not
    source OB/Breaker/Reject Block labels, mitigation rules or execution.
    """
    p,origin,data=checked(output,bars)
    cut=clock(datetime.fromisoformat(p["cut"]))
    selected_at=clock(selection_at)
    if not origin<selected_at<=cut:raise ValueError("Selection cutoff outside completed prefix")
    n=(selected_at-origin)//MIN
    prior=inventory(bars=data[:n],cut=selected_at,
        timeframes=sorted({x["timeframe"] for x in p["configurations"]}),
        widths=sorted({x["width"] for x in p["configurations"]}))
    current=block(output=output,bars=bars,pivot_id=pivot_id)
    try:
        initial=block(output=prior,bars=data[:n],pivot_id=pivot_id)
    except ValueError as exc:
        raise ValueError("Selected pivot not available at selection cutoff") from exc
    if initial["status"]!="opposing_candle_geometry":
        raise ValueError("Block geometry not available at selection cutoff")
    if current["status"]!="opposing_candle_geometry":raise ValueError("Block geometry changed across cutoffs")
    before={z["reference_id"]:z for z in initial["zones"]}
    after={z["reference_id"]:z for z in current["zones"]}
    if set(before)!=set(after) or len(before)!=len(initial["zones"]) or len(after)!=len(current["zones"]):
        raise ValueError("Block references changed across cutoffs")
    fields=("first_overlap_at","first_wick_beyond_at","first_minute_close_beyond_at",
            "first_native_close_beyond_at","first_overlap_after_native_close_at")
    chronology={}
    for rid,z in after.items():
        chronology[rid]={}
        for name in fields:
            earlier=before[rid][name];later=z[name]
            t=None if later is None else clock(datetime.fromisoformat(later))
            if earlier!=(later if t is not None and t<=selected_at else None):
                raise ValueError("First block observation history changed across cutoffs")
            relation=("unobserved" if t is None else "before_selection" if t<selected_at
                      else "at_selection" if t==selected_at else "after_selection")
            chronology[rid][name]=dict(first_available_at=later,relation=relation,
                observed_by_selection=earlier is not None,
                first_observed_after_selection=t is not None and t>selected_at)
    body=dict(format="fede_block_selection_review/v1",origin=origin.isoformat(),
        selection_at=selected_at.isoformat(),cut=cut.isoformat(),pivot_id=pivot_id,
        selection_prefix_sha256=prior["payload"]["prefix_sha256"],current_prefix_sha256=p["prefix_sha256"],
        selection_inventory_sha256=prior["payload_sha256"],current_inventory_sha256=output["payload_sha256"],
        at_selection=initial,at_review=current,first_observation_chronology=chronology,
        declared_selection_clock_authenticated=False,source_selection_confirmed=False,
        source_eligibility=None,intrabar_order_resolved=False,execution_authorized=False)
    return dict(body,review_sha256=digest(body))
