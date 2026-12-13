"""M3 v2 half-minute cutoff. All higher-timeframe references remain completed bars.
No new source rules. Preserve v1 results and use actual observed half-minute bars only.
"""
from datetime import timedelta
from copy import deepcopy
from fede_m3_sequence419 import half_clock,review as legacy,decode_request,STEP
from fede_structure_liquidity_poi_tool import clock,inventory
from fede_2026_m3_destination_poi_review import inventory as destinations
from fede_2026_model_review_contract import review as model_review
from fede_2026_ifvg import detect_fvgs, selected_crossing_indices
from fede_day17_19_execution_review import ticks
from fede_2026_bound_context_review import digest

MIN=2*STEP
def review(*,bars,cut,side,selection,context,tape):
    cut=half_clock(cut)
    if cut.second!=30:raise ValueError("Version 2 requires half-minute cutoff")
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit side required")
    if not bars:raise ValueError("Completed minute baseline required")
    basecut=cut-STEP
    origin=clock(bars[0]["timestamp"])
    if origin+len(bars)*MIN!=basecut:raise ValueError("Exact completed minute baseline required")
    if not isinstance(tape,dict) or set(tape)!={"feed_id","provenance","bars"} or tape["provenance"] not in ("declared_observed_30s","synthetic_test"):raise ValueError("Explicit 30s tape required")
    if not isinstance(tape["feed_id"],str) or not tape["feed_id"].strip():raise ValueError("Feed identity required")
    rows=tape["bars"]
    if len(rows)!=2*len(bars)+1:raise ValueError("Exact 30s prefix including one completed trailing half required")
    data=[]
    for j,b in enumerate(rows):
        if set(b)!={"timestamp","open","high","low","close"} or half_clock(b["timestamp"])!=origin+j*STEP:raise ValueError("30s gap or schema")
        v={k:ticks(b[k]) for k in ("open","high","low","close")}
        if not 0<v["low"]<=min(v["open"],v["close"])<=max(v["open"],v["close"])<=v["high"]:raise ValueError("Invalid 30s OHLC")
        data.append(v)
    for j,b in enumerate(bars):
        a,z=data[2*j:2*j+2]
        if (a["open"],max(a["high"],z["high"]),min(a["low"],z["low"]),z["close"])!=tuple(ticks(b[k]) for k in ("open","high","low","close")):raise ValueError("30s OHLC does not reconcile to minute prefix")
    # Reuse v1 to establish exact, completed native-minute context only.
    unknown=dict(opportunities=dict(M1=None,M2=None,M3=None),trade_taken=None,day_suitable=None,conditions={},coverage=None,same_clock_selection=None)
    prev=legacy(bars=bars,cut=basecut,side=side,selection=dict(selection,trigger_formation=None),context=unknown,tape=None)
    _,zones=destinations(bars=bars,decision=basecut,direction=side)
    byid={z["id"]:z for z in zones}
    at=lambda n:(origin+n*STEP).isoformat()
    selected=half_clock(selection["trigger_formation"])
    g=next((g for g in detect_fvgs(data) if origin+g.created_index*STEP==selected and g.direction==-side),None)
    if g is None:raise ValueError("Selected 30s gap absent")
    cross=selected_crossing_indices(data,g)
    def first(fn,start):
        return next((at(j+1) for j in range(start,len(data)) if fn(data[j])),None)
    trigger=dict(formation_bar=selected.isoformat(),available_at=at(g.created_index+1),
        wick=at(cross["wick_far"]+1) if cross["wick_far"] is not None else None,
        close=at(cross["far_close"]+1) if cross["far_close"] is not None else None,
        prefix_sha256=digest(dict(origin=origin.isoformat(),cut=cut.isoformat(),bars=data)),feed_id=tape["feed_id"],provenance=tape["provenance"],
        minute_ohlc_reconciled=True,reconciled_complete_minutes=len(bars),trailing_half_independently_reconciled=False,
        volume_reconciled=False,provider_authenticated=False,source_selected=None)
    def zone(z):
        lo,hi=ticks(z["lower"]),ticks(z["upper"]);start=(half_clock(z["formed_at"])-origin)//STEP
        def observe(direction):
            near,far=(lo,hi) if direction==1 else (hi,lo);field="high" if direction==1 else "low"
            return dict(first_overlap=first(lambda b:b["low"]<=hi and b["high"]>=lo,start),
                first_near_threshold=first(lambda b:direction*(b[field]-near)>=0,start),
                first_far_threshold=first(lambda b:direction*(b[field]-far)>=0,start),
                first_close_beyond_far=first(lambda b:direction*(b["close"]-far)>0,start))
        a=observe(side);m=observe(-z["direction"]);ahead=side*((lo if side==1 else hi)-data[-1]["close"])>0
        return dict({k:v for k,v in z.items() if k not in ("lower","upper")},ahead=ahead,destination_approach=a,native_return_geometry=m,
            unreached_ahead=ahead and a["first_near_threshold"] is None and a["first_overlap"] is None,
            observation_cadence_seconds=30)
    zs=[zone(z) for z in zones];selected_z={z["id"]:z for z in zs}
    reaction=selected_z[selection["reaction_id"]];destination=selected_z[selection["destination_id"]]
    observations=prev["liquidity"]
    gate=model_review(decision=cut,trigger_seconds=30,**context)
    blockers=[]
    # Do not reinterpret the trailing 30s as a closed 1m/5m recovery.
    recovered=[o["later_recovery"] or (o["first_penetration"] if o["first_close_state"] in ("strict_inside_close","equal_close") else None) for o in observations.values() if o]
    if not any(recovered):blockers.append("liquidity_recovery_unobserved")
    contact=reaction["native_return_geometry"]["first_overlap"]
    if contact is None:blockers.append("reaction_contact_unobserved")
    if not destination["unreached_ahead"]:blockers.append("destination_not_unreached_ahead")
    if trigger["close"] is None:blockers.append("strict_close_comparator_unobserved")
    elif not contact or trigger["close"]<=contact:blockers.append("strict_close_not_later_than_reaction_contact")
    if trigger["close"]!=cut.isoformat():blockers.append("strict_close_not_at_snapshot_cut")
    if trigger["provenance"]=="synthetic_test":blockers.append("synthetic_data_only")
    if trigger["close"] and not any(t and t<=trigger["close"] for t in recovered):blockers.append("liquidity_recovery_not_observed_by_trigger")
    if gate["candidate_for_review"]!="M3":blockers.append("m3_not_selected_for_manual_review")
    out=dict(prev,format="fede_august_m3_sequence/v2",cut=cut.isoformat(),completed_minute_cut=basecut.isoformat(),
        completed_minute_review_sha256=prev["review_sha256"],trigger=trigger,reaction=reaction,destination=destination,
        unreached_destination_count=sum(z["unreached_ahead"] for z in zs),manual_review=gate,
        geometry_review=dict(blockers=blockers,comparison_ready=not blockers and not gate["blockers"],engineering_only=True),
        last_closed_half_minute_used=True,partial_minute_not_used_for_native_structure=True)
    del out["review_sha256"]
    return dict(out,review_sha256=digest(out))

def replay(q):
    if set(q) not in ({"instrument","feed_id","review","review_version"},{"instrument","feed_id","review","review_version","economic_plan"}) or type(q["review_version"]) is not int or q["review_version"]!=2:
        raise ValueError("Exact v2 dossier request required")
    if q["instrument"] not in ("NQ","MNQ") or not isinstance(q["feed_id"],str) or not q["feed_id"].strip():raise ValueError("Invalid instrument or feed")
    r=decode_request(q["review"])
    if r["tape"] is None or r["tape"]["feed_id"]!=q["feed_id"]:raise ValueError("Declared 30s feed differs from dossier feed")
    result=dict(instrument=q["instrument"],feed_id=q["feed_id"],sequence=review(**r),provider_authenticated=False)
    if "economic_plan" in q:
        from fede_m3_economic421 import compare
        result["economic"]=compare(q,result["sequence"],q["economic_plan"])
    return result
