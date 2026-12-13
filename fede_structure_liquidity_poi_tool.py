"""Reusable closed-minute structure, liquidity and FVG POI workspace; research only."""
import argparse
from datetime import datetime,timedelta,timezone
from math import isfinite
from pathlib import Path
from fede_2026_asia_pm_candidates import aggregate,first_reclaim,load
from fede_2026_asia_pm_structure_context import pivots,snapshot,htf_state
from fede_2026_ifvg import detect_fvgs
from fede_2026_bound_context_review import digest
from fede_local_journal_store import canonical
from fede_local_journal_backup import write_new

MIN=timedelta(minutes=1)
TFS=(1,5,15,30,60,240)
SUPPORTED_TFS=(1,2,5,15,30,60,240)
WIDTHS=(1,2)
MAX_MINUTES=1500

def clock(t):
    if not isinstance(t,datetime) or t.utcoffset() is None:raise ValueError("Aware timestamp required")
    t=t.astimezone(timezone.utc)
    if t.second or t.microsecond:raise ValueError("Minute boundary required")
    return t

def inventory(*,bars,cut,timeframes=TFS,widths=WIDTHS):
    cut=clock(cut)
    if not 0<len(bars)<=MAX_MINUTES:raise ValueError("Bounded nonempty prefix required")
    origin=clock(bars[0]["timestamp"])
    if origin+len(bars)*MIN!=cut:raise ValueError("Only completed prefix ending at cutoff")
    data=[]
    for i,b in enumerate(bars):
        t=clock(b["timestamp"]);v={k:float(b[k]) for k in ("open","high","low","close")}
        if t!=origin+i*MIN:raise ValueError("Noncontiguous minute prefix")
        if not all(isfinite(x) and x>0 for x in v.values()) or not v["low"]<=min(v["open"],v["close"])<=max(v["open"],v["close"])<=v["high"]:raise ValueError("Invalid OHLC")
        data.append(dict(timestamp=t,**v))
    if not timeframes or any(type(x) is not int or x not in SUPPORTED_TFS for x in timeframes) or len(set(timeframes))!=len(timeframes):raise ValueError("Invalid timeframes")
    if not widths or any(type(x) is not int or x not in WIDTHS for x in widths) or len(set(widths))!=len(widths):raise ValueError("Invalid widths")
    def at(i):return (origin+i*MIN).isoformat() if i is not None else None
    prefix_hash=digest([dict(b,timestamp=b["timestamp"].isoformat()) for b in data])
    configs=[];levels=[];zones=[]
    def ref(kind,identity,observations):
        return dict(reference_id=digest(dict(kind=kind,**identity)),kind=kind,**identity,**observations)
    for tf in sorted(timeframes):
        # Anchor at the explicit input origin, not a guessed exchange/session clock.
        n=len(data)//tf*tf
        agg=aggregate(data[:n],tf) if n else []
        for w in sorted(widths):
            refs=pivots(data,tf,w,origin)
            state=snapshot(refs,data,len(data),tf)
            configs.append(dict(timeframe=tf,width=w,complete_bars=len(agg),trend=htf_state(refs,len(data)),structure=state))
            for r in refs:
                side,price,i,av=(r[k] for k in ("side","price","pivot","available"))
                hit=first_reclaim(data,price,side,av)
                wick=next((j for j in range(av,len(data)) if side*(data[j]["high" if side==1 else "low"]-price)>0),None)
                close=next((j for j in range(av,len(data)) if side*(data[j]["close"]-price)>0),None)
                native=next((j for j in range(av+tf,len(data)+1,tf) if side*(data[j-1]["close"]-price)>0),None)
                levels.append(ref("pivot",dict(timeframe=tf,width=w,side=side,price=price,bar_start=at(i),available_at=at(av)),
                    dict(first_wick_breach_at=at(wick+1) if wick is not None else None,first_minute_close_breach_at=at(close+1) if close is not None else None,
                         first_native_close_breach_at=at(native),penetration_at=at(hit["penetration"]+1) if hit["penetration"] is not None else None,
                         reclaim_at=at(hit["reclaim"]+1) if hit["reclaim"] is not None else None,same_bar_reclaim=hit["same_bar"],
                         outside_close_before_reclaim=hit["outside_close_before_reclaim"])))
        for g in detect_fvgs(agg,tf):
            av=(g.created_index+1)*tf
            contact=far=wick=close=None
            for j in range(av,len(data)):
                b=data[j]
                if contact is None and b["low"]<=g.upper and b["high"]>=g.lower:contact=j+1
                if g.direction==1:
                    edge,through,body=b["low"]<=g.lower,b["low"]<g.lower,b["close"]<g.lower
                else:
                    edge,through,body=b["high"]>=g.upper,b["high"]>g.upper,b["close"]>g.upper
                if far is None and edge:far=j+1
                if wick is None and through:wick=j+1
                if close is None and body:close=j+1
            native=next((j for j in range(av+tf,len(data)+1,tf) if (data[j-1]["close"]<g.lower if g.direction==1 else data[j-1]["close"]>g.upper)),None)
            zones.append(ref("fvg",dict(timeframe=tf,side=g.direction,lower=g.lower,upper=g.upper,bar_start=at(g.created_index*tf),available_at=at(av)),
                dict(first_overlap_at=at(contact),first_far_threshold_at=at(far),first_wick_beyond_at=at(wick),first_minute_close_beyond_at=at(close),first_native_close_beyond_at=at(native))))
    payload=dict(format="fede_structure_liquidity_poi/v1",origin=origin.isoformat(),cut=cut.isoformat(),prefix_sha256=prefix_hash,
        minute_count=len(data),anchor="explicit_prefix_origin",configurations=configs,liquidity=levels,poi=zones,
        source_structure_selected=None,source_liquidity_selected=None,source_poi_selected=None,
        intrabar_order_resolved=False,provider_authenticated=False,execution_authorized=False)
    return dict(payload=payload,payload_sha256=digest(payload))

def from_observer(*,output,prefix_rows,record_id):
    """Bind local geometry to an existing M1 candidate, never alter its decision."""
    from fede_2026_model_review_contract import bound_minute_prefix
    p=output["payload"]
    if digest(p)!=output["payload_sha256"]:raise ValueError("Observer integrity mismatch")
    matches=[(o,c) for o in p["observations"] if o["cadence"]==60
             for c in o["candidate_geometry"] if c["record_id"]==record_id]
    if len(matches)!=1:raise ValueError("M1 candidate absent or ambiguous")
    o,c=matches[0];i=c["identity"]
    if digest(i)!=record_id or i["cut"]!=p["cut"] or i["config_sha256"]!=p["config_sha256"] or i["cadence"]!=60:
        raise ValueError("M1 candidate identity mismatch")
    minute=bound_minute_prefix(p,prefix_rows,o["completed_bars"])
    out=inventory(bars=[dict(timestamp=b.start,open=b.open,high=b.high,low=b.low,close=b.close) for b in minute],cut=datetime.fromisoformat(p["cut"]))
    out["payload"].update(record_id=record_id,observer_payload_sha256=output["payload_sha256"],observer_prefix_sha256=p["prefix_sha256"],scope="observer_completed_prefix_only")
    out["payload_sha256"]=digest(out["payload"])
    return out

def compare(*,output,liquidity_id,poi_id):
    p=output["payload"]
    if digest(p)!=output["payload_sha256"]:raise ValueError("Inventory integrity mismatch")
    def get(rows,rid):
        found=[r for r in rows if r["reference_id"]==rid]
        if len(found)!=1:raise ValueError("Reference absent or ambiguous")
        return found[0]
    l=get(p["liquidity"],liquidity_id);z=get(p["poi"],poi_id)
    def relation(a,b):
        return None if a is None or b is None else "before" if a<b else "after" if a>b else "same_completed_minute_order_unresolved"
    return dict(inventory_sha256=output["payload_sha256"],liquidity=l,poi=z,
        poi_available_vs_penetration=relation(z["available_at"],l["penetration_at"]),
        contact_vs_penetration=relation(z["first_overlap_at"],l["penetration_at"]),
        contact_vs_reclaim=relation(z["first_overlap_at"],l["reclaim_at"]),
        source_selection_confirmed=False,execution_authorized=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",type=Path,required=True);p.add_argument("--start",required=True);p.add_argument("--cut",required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--liquidity-id");p.add_argument("--poi-id");p.add_argument("--block-pivot-id");p.add_argument("--overlap-first-id");p.add_argument("--overlap-second-id")
    a=p.parse_args();start=clock(datetime.fromisoformat(a.start));cut=clock(datetime.fromisoformat(a.cut))
    n=(cut-start)//MIN
    if not 0<n<=MAX_MINUTES:p.error("Invalid prefix length")
    rows=load(a.csv)
    try:bars=[rows[start+i*MIN] for i in range(n)]
    except KeyError:raise ValueError("Missing minute in requested prefix") from None
    out=inventory(bars=bars,cut=cut)
    if (a.liquidity_id is None)!=(a.poi_id is None):p.error("Both selection IDs required")
    if (a.overlap_first_id is None)!=(a.overlap_second_id is None):p.error("Both overlap IDs required")
    if sum(x is not None for x in (a.liquidity_id,a.block_pivot_id,a.overlap_first_id))>1:p.error("Choose one comparison mode")
    if a.block_pivot_id is not None:
        from fede_block_geometry_tool import block
        result=block(output=out,bars=bars,pivot_id=a.block_pivot_id)
    elif a.overlap_first_id is not None:
        from fede_block_geometry_tool import overlap
        result=overlap(output=out,bars=bars,first_id=a.overlap_first_id,second_id=a.overlap_second_id)
    else:result=out if a.liquidity_id is None else compare(output=out,liquidity_id=a.liquidity_id,poi_id=a.poi_id)
    write_new(a.output,canonical(result).encode("utf-8"))
    print("Saved",len(out["payload"]["liquidity"]),"pivot references and",len(out["payload"]["poi"]),"FVG zones")
if __name__=="__main__":main()
