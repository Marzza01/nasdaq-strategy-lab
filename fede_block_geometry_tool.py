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
