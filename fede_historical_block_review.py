"""Historical block selection review, not an OB/Breaker/Reject detector.

Preserve the explicit selection and its nominal completed-bar clock. Source
quality, mitigation, displacement and independent Breaker selection remain
manual. No equivalence of these labels or 2026 eligibility is inferred.
"""
from datetime import datetime
from fede_structure_liquidity_poi_tool import inventory,clock,MIN
from fede_block_geometry_tool import block,selected
from fede_2026_asia_pm_candidates import aggregate
from fede_day17_19_execution_review import ticks
from fede_august_session_market_consistency import stamp
from fede_2026_opportunity_ledger_review import ident
from fede_reference_geometry import scan_reference
from fede_local_journal_store import digest,canonical

FIELDS=("open","high","low","close")
KEYS={"pivot_id","zone_id","selected_at","evidence_ref","liquidity_id","fvg_id","reject_wick"}
SOURCE_IDS=["cxOu2bcgDjo","o--7Hb4dloA","Fn3ag4ZCtv8"]

def relation(a,b):
    if a is None or b is None:return "unobserved"
    return "before" if a<b else "after" if a>b else "same_completed_minute_order_unresolved"

def project(bars,cut,tf,width,s):
    out=inventory(bars=bars,cut=cut,timeframes=(tf,),widths=(width,))
    p=out["payload"];origin=clock(bars[0]["timestamp"])
    result=block(output=out,bars=bars,pivot_id=s["pivot_id"])
    z=selected(result["zones"],s["zone_id"])
    # Only geometry of the explicit variant, not an inferred source zone.
    start=(stamp(z["available_at"])-origin)//MIN
    data=[dict(zip(FIELDS,(ticks(b[k]) for k in FIELDS))) for b in bars]
    lo,hi=ticks(z["lower"]),ticks(z["upper"]);side=z["side"]
    def at(n):return None if n is None else (origin+n*MIN).isoformat()
    def geometry(lower,upper,direction,begin):
        scan=scan_reference(data,start=begin,lower=lower,upper=upper,direction=direction,native_tf=tf)
        return dict(first_range_contact_at=at(scan["overlap"]),first_threshold_reach_at=at(scan["far"]),
            first_strict_penetration_at=at(scan["wick"]),first_minute_close_beyond_at=at(scan["close"]),
            first_native_close_beyond_at=at(scan["native_close"]),
            first_range_contact_after_native_close_at=at(scan["post_native_overlap"]))
    obs=geometry(lo,hi,-side,start)
    # Count disjoint observed contact runs, not source mitigation events.
    runs=[];previous=False
    for i,b in enumerate(data[start:],start):
        hit=b["low"]<=hi and b["high"]>=lo
        if hit and not previous:runs.append(at(i+1))
        previous=hit
    cross=obs["first_native_close_beyond_at"]
    breaker=dict(native_close_beyond_at=cross,later_range_contact_at=obs["first_range_contact_after_native_close_at"],
        opposite_side_retest_confirmed=False,source_breaker_selected=None,
        geometry_only_not_breaker_definition=True)
    wick=None
    if s["reject_wick"] is not None:
        if s["reject_wick"] not in ("upper","lower"):raise ValueError("Explicit upper or lower wick required")
        # Reviewer chooses wick of selected last opposing candle. This is
        # a comparison alternative, not an independently defined Reject Block.
        n=(stamp(z["candle_start"])-origin)//MIN
        a=aggregate(bars[n:n+tf],tf)[0]
        o,h,l,c=(ticks(a[k]) for k in FIELDS)
        wlo,whi=(max(o,c),h) if s["reject_wick"]=="upper" else (l,min(o,c))
        if wlo==whi:raise ValueError("Selected candle has no requested wick")
        wick=dict(wick=s["reject_wick"],lower_ticks=wlo,upper_ticks=whi,
            geometry=geometry(wlo,whi,-side,start),source_reject_block_selected=None,
            descriptor_only=True)
    liquidity=None
    if s["liquidity_id"] is not None:
        l=selected(p["liquidity"],s["liquidity_id"])
        if l["side"]!=-side:raise ValueError("Explicit opposing liquidity reference required")
        event=l["penetration_at"]
        liquidity=dict(reference_id=l["reference_id"],available_at=l["available_at"],
            penetration_at=event,reclaim_at=l["reclaim_at"],
            penetration_vs_last_candle_start=relation(event,z["candle_start"]),
            penetration_vs_block_availability=relation(event,z["available_at"]),
            penetration_vs_first_range_contact=relation(event,obs["first_range_contact_at"]),
            source_inducement_selected=None)
    gap=None
    if s["fvg_id"] is not None:
        f=selected(p["poi"],s["fvg_id"])
        if f["side"]!=side:raise ValueError("Explicit same-direction FVG required")
        shared=min(hi,ticks(f["upper"]))-max(lo,ticks(f["lower"]))
        gap=dict(reference_id=f["reference_id"],available_at=f["available_at"],
            availability_vs_block_availability=relation(f["available_at"],z["available_at"]),
            overlap_with_block_ticks=max(0,shared),
            block_interval_relation="positive_overlap" if shared>0 else "boundary_contact" if shared==0 else "disjoint",
            first_overlap_at=f["first_overlap_at"],source_inefficiency_association_confirmed=False)
    return dict(prefix_sha256=p["prefix_sha256"],inventory_sha256=out["payload_sha256"],
        block=dict(reference_id=z["reference_id"],variant=z["variant"],side=side,
            lower_ticks=lo,upper_ticks=hi,candle_start=z["candle_start"],series_start=z["series_start"],
            available_at=z["available_at"],pivot_id=s["pivot_id"]),
        observations=obs,observed_contact_runs=len(runs),contact_run_first_closes=runs,
        source_mitigation_count=None,breaker_diagnostic=breaker,reject_wick_comparison=wick,
        liquidity=liquidity,fvg=gap)

def review(*,bars,cut,timeframe,width,selection):
    if not isinstance(selection,dict) or set(selection)!=KEYS:raise ValueError("Exact block selection required")
    if not isinstance(bars,list) or not 1<=len(bars)<=1500:raise ValueError("Bounded minute prefix required")
    cut=clock(stamp(cut));sel=clock(stamp(selection["selected_at"]));ident(selection["evidence_ref"])
    data=[]
    for b in bars:
        if not isinstance(b,dict) or set(b)!={"timestamp",*FIELDS}:raise ValueError("Exact completed OHLC required")
        t=clock(stamp(b["timestamp"]));v={k:ticks(b[k]) for k in FIELDS}
        if not 0<v["low"]<=min(v["open"],v["close"])<=max(v["open"],v["close"])<=v["high"]:raise ValueError("Invalid OHLC")
        data.append(dict(timestamp=t,**{k:x/4 for k,x in v.items()}))
    origin=data[0]["timestamp"]
    if not origin<sel<=cut or origin+len(data)*MIN!=cut or any(b["timestamp"]!=origin+i*MIN for i,b in enumerate(data)):
        raise ValueError("Exact contiguous prefix and selection clock required")
    # Earlier inventory must contain every selected reference. Never choose
    # the later block retrospectively merely because it now exists.
    n=(sel-origin)//MIN
    earlier=project(data[:n],sel,timeframe,width,selection)
    current=project(data,cut,timeframe,width,selection)
    if earlier["block"]!=current["block"]:raise ValueError("Selected block identity changed")
    chronology={}
    for field,value in current["observations"].items():
        t=None if value is None else stamp(value)
        expected=value if t is not None and t<=sel else None
        if earlier["observations"][field]!=expected:raise ValueError("Observation history changed")
        chronology[field]=relation(value,sel.isoformat())
    body=dict(format="fede_historical_block_selection_review/v1",source_scope="HISTORICAL_ONLY",
        source_ids=SOURCE_IDS,selection_at=sel.isoformat(),cut=cut.isoformat(),timeframe=timeframe,width=width,
        evidence_ref=selection["evidence_ref"],at_selection=earlier,at_review=current,observation_chronology=chronology,
        source_ob_selected=None,source_breaker_selected=None,source_reject_block_selected=None,
        source_structure_shift_confirmed=False,source_quality_confirmed=False,
        source_mitigation_confirmed=False,source_eligibility=None,selection_clock_authenticated=False,
        speaker_attribution_confirmed=False,intrabar_order_resolved=False,applies_to_2026=False,
        execution_authorized=False,trade_signal=False)
    return dict(body,review_sha256=digest(body))

def main():
    import argparse
    from pathlib import Path
    from fede_live_observer_store import strict_json
    from fede_local_journal_backup import write_new
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("request",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args();r=review(**strict_json(a.request.read_text(encoding="utf-8-sig")))
    body=canonical(r)
    if a.output:write_new(a.output,body.encode("utf-8"))
    else:print(body)

if __name__=="__main__":main()
