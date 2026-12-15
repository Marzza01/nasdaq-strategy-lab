"""Historical target-path audit on a declared completed MNQ minute prefix.

Uses existing session FVG geometry and lifecycle comparators. No target
ranking, entry signal, source clearance rule or automatic obstacle selection.
"""
from datetime import datetime
from fede_structure_liquidity_poi_tool import inventory,clock,MIN
from fede_2026_asia_pm_prior_htf import session_zones,ObservedHistory
from fede_2026_asia_pm_expanded_target_path import prepare,path_counts,DEFINITIONS
from fede_reference_geometry import scan_reference
from fede_day17_19_execution_review import ticks
from fede_august_session_market_consistency import stamp
from fede_2026_opportunity_ledger_review import ident
from fede_local_journal_store import digest,canonical
from fede_block_geometry_tool import selected

PATH_TFS=(1,2,3,5,15)
PIVOT_TFS=(1,5,15,30,60,240)
FIELDS=("open","high","low","close")
SOURCE_IDS=("tbkXsppmGcU","b3J2WrpJVa8","VKhWcTvovCc","4pTAGalGa9U")
KEYS={"reference_id","kind","edge","selected_at","evidence_ref"}

def normalize(bars,cut):
    cut=clock(stamp(cut))
    if not isinstance(bars,list) or not 1<=len(bars)<=1500:
        raise ValueError("Bounded nonempty minute prefix required")
    data=[]
    for b in bars:
        if not isinstance(b,dict) or set(b)!={"timestamp",*FIELDS}:
            raise ValueError("Exact completed OHLC required")
        t=clock(stamp(b["timestamp"]));v={k:ticks(b[k]) for k in FIELDS}
        if max(v.values())>2**53 or not 0<v["low"]<=min(v["open"],v["close"])<=max(v["open"],v["close"])<=v["high"]:
            raise ValueError("Invalid exact OHLC")
        data.append(dict(timestamp=t,**{k:x/4 for k,x in v.items()}))
    origin=data[0]["timestamp"]
    if origin+len(data)*MIN!=cut or any(b["timestamp"]!=origin+i*MIN for i,b in enumerate(data)):
        raise ValueError("Exact contiguous prefix ending at cutoff required")
    return data,origin,cut

def at(t):
    return None if t is None else t.isoformat()

def gap_ref(z):
    identity=dict(kind="fvg",timeframe=z["tf"],side=z["direction"],
                  lower_ticks=ticks(z["lower"]),upper_ticks=ticks(z["upper"]),available_at=at(z["formed"]))
    return dict(reference_id=digest(identity),**identity)

def project(data,cut):
    origin=data[0]["timestamp"]
    inv=inventory(bars=data,cut=cut,timeframes=PIVOT_TFS,widths=(1,2))
    pivots=[dict(reference_id=r["reference_id"],kind="pivot",timeframe=r["timeframe"],
                 width=r["width"],side=r["side"],price_ticks=ticks(r["price"]),
                 available_at=r["available_at"],bar_start=r["bar_start"])
            for r in inv["payload"]["liquidity"]]
    history=ObservedHistory({b["timestamp"]:b for b in data})
    gaps={tf:prepare(session_zones(data,tf),history,cut) for tf in PATH_TFS}
    refs=[gap_ref(z) for tf in PATH_TFS for z in gaps[tf]]
    if len({r["reference_id"] for r in pivots+refs})!=len(pivots)+len(refs):
        raise ValueError("Duplicate reference identity")
    return inv["payload"]["prefix_sha256"],pivots,gaps,refs

def references(*,bars,cut):
    data,origin,cut=normalize(bars,cut)
    h,p,g,r=project(data,cut)
    body=dict(format="fede_historical_target_catalog/v1",origin=at(origin),cut=at(cut),
              prefix_sha256=h,pivots=p,fvgs=r,source_selected=None,execution_authorized=False)
    return dict(body,catalog_sha256=digest(body))

def path_view(data,gaps,anchor,target,side,cut,destination_id,prior_ids):
    lo,hi=sorted((anchor,target));rows={}
    for tf in PATH_TFS:
        complete=len(data)//tf
        if complete<3:
            rows[str(tf)]=dict(complete_bars=complete,inventory_available=False,counts=None,
                               zones=None,non_destination_counts=None,new_zone_ids=None)
            continue
        pool=gaps[tf];hits=[]
        for z in pool:
            r=gap_ref(z);a,b=r["lower_ticks"],r["upper_ticks"]
            if min(hi,b)<=max(lo,a):continue
            hits.append(dict(**r,first_range_contact_at=at(z["first_touch"]),
                             first_far_threshold_at=at(z["first_edge"]),
                             path_overlap_ticks=min(hi,b)-max(lo,a),
                             direction_relation="aligned" if r["side"]==side else "opposing",
                             is_selected_destination=r["reference_id"]==destination_id))
        # Existing count comparator is kept independent of presentation rows.
        summary=path_counts(pool,anchor/4,target/4,cut)
        other=[z for z in pool if gap_ref(z)["reference_id"]!=destination_id]
        non_dest=path_counts(other,anchor/4,target/4,cut)
        for result,items in ((summary,hits),(non_dest,[r for r in hits if not r["is_selected_destination"]])):
            actual=(len(items),sum(r["first_range_contact_at"] is None for r in items),
                    sum(r["first_far_threshold_at"] is None for r in items))
            if tuple(result[k] for k in DEFINITIONS)!=actual:
                raise ValueError("Path comparator disagreement")
        hits.sort(key=lambda r:(side*(r["lower_ticks"] if side==1 else r["upper_ticks"]),r["reference_id"]))
        rows[str(tf)]=dict(complete_bars=complete,inventory_available=True,
                           counts=summary,non_destination_counts=non_dest,zones=hits,
                           new_zone_ids=[r["reference_id"] for r in hits if r["reference_id"] not in prior_ids])
    return rows

def target_events(data,origin,reference,target,side,start):
    raw=[dict((k,ticks(b[k])) for k in FIELDS) for b in data]
    scan=scan_reference(raw,start=start,lower=target,upper=target,direction=side)
    def end(n):return None if n is None else at(origin+n*MIN)
    return dict(first_target_threshold_at=end(scan["far"]),first_target_price_contact_at=end(scan["overlap"]),
                first_strict_close_beyond_at=end(scan["close"]))

def review(*,bars,cut,direction,selection):
    if type(direction) is not int or direction not in (-1,1):
        raise ValueError("Explicit direction required")
    if not isinstance(selection,dict) or set(selection)!=KEYS:
        raise ValueError("Exact target selection required")
    ident(selection["evidence_ref"]);ident(selection["reference_id"])
    data,origin,cut=normalize(bars,cut);sel=clock(stamp(selection["selected_at"]))
    if not origin<sel<=cut:raise ValueError("Selection cutoff outside prefix")
    n=(sel-origin)//MIN;past=data[:n];anchor=ticks(past[-1]["close"])
    h0,p0,g0,r0=project(past,sel)
    h1,p1,g1,r1=project(data,cut)
    kind,edge=selection["kind"],selection["edge"]
    if kind=="pivot" and edge is None:
        ref=selected(p0,selection["reference_id"]);now=selected(p1,selection["reference_id"])
        if ref["side"]!=direction:raise ValueError("Directional pivot required")
        target=ref["price_ticks"];destination=None
    elif kind=="fvg" and edge in ("lower","upper"):
        ref=selected(r0,selection["reference_id"]);now=selected(r1,selection["reference_id"])
        target=ref[edge+"_ticks"];destination=ref["reference_id"]
    else:raise ValueError("Explicit pivot or FVG edge required")
    if ref!=now or direction*(target-anchor)<=0:
        raise ValueError("Target identity changed or not ahead of selection close")
    start=(stamp(ref["available_at"])-origin)//MIN
    prior=target_events(past,origin,ref,target,direction,start)
    after=target_events(data,origin,ref,target,direction,n)
    full=target_events(data,origin,ref,target,direction,start)
    for k,v in prior.items():
        if v!=(full[k] if full[k] is not None and stamp(full[k])<=sel else None):
            raise ValueError("Target observation history changed")
    ids={r["reference_id"] for r in r0}
    a=path_view(past,g0,anchor,target,direction,sel,destination,ids)
    b=path_view(data,g1,anchor,target,direction,cut,destination,ids)
    for tf in PATH_TFS:
        earlier=a[str(tf)]["zones"] or []
        current={r["reference_id"]:r for r in b[str(tf)]["zones"] or []}
        for r in earlier:
            q=current.get(r["reference_id"])
            if q is None:raise ValueError("Earlier path reference lost")
            for k,v in r.items():
                x=q[k]
                if k in ("first_range_contact_at","first_far_threshold_at"):
                    x=x if x is not None and stamp(x)<=sel else None
                if x!=v:raise ValueError("Earlier path observation changed")
    body=dict(format="fede_historical_target_path_review/v1",source_scope="HISTORICAL_ONLY",
              source_ids=list(SOURCE_IDS),origin=at(origin),selection_at=at(sel),cut=at(cut),
              direction=direction,selection_close_ticks=anchor,target=ref,target_edge=edge,
              target_price_ticks=target,distance_ticks=direction*(target-anchor),
              evidence_ref=selection["evidence_ref"],selection_prefix_sha256=h0,current_prefix_sha256=h1,
              at_selection=a,at_review=b,target_observed_by_selection=prior,target_after_selection=after,
              target_observed_since_available=full,
              path_anchor="fixed_selection_close_not_entry",coverage_scope="declared_contiguous_prefix_only",
              prior_external_history_assumed=False,selection_clock_authenticated=False,
              source_target_selected=None,source_obstacle_selected=None,source_single_gap_rule_confirmed=False,
              source_eligibility=None,intrabar_order_resolved=False,applies_to_2026=False,
              execution_authorized=False,trade_signal=False)
    return dict(body,review_sha256=digest(body))

def main():
    import argparse
    from pathlib import Path
    from fede_live_observer_store import strict_json
    from fede_local_journal_backup import write_new
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("request",type=Path);p.add_argument("--catalog",action="store_true")
    p.add_argument("--output",type=Path)
    a=p.parse_args();q=strict_json(a.request.read_text(encoding="utf-8-sig"))
    result=references(**q) if a.catalog else review(**q)
    out=canonical(result)
    if a.output:write_new(a.output,out.encode("utf-8"))
    else:print(out)

if __name__=="__main__":main()
