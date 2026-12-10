"""M3 synthetic 30s route. Explicit prefix geometry, never source acceptance."""
from datetime import datetime,timedelta
from fede_2026_synthetic_pipeline import _prepare_for_cadence,path_digest,FLAGS
from fede_2026_managed_synthetic import _prepare_management,_simulate
from fede_2026_opportunity_ledger_review import clock,bounds,ident
from fede_2026_bound_context_review import digest
from fede_day17_19_execution_review import ticks
from fede_2026_ifvg import detect_fvgs,detect_ifvg_events

STEP=timedelta(seconds=30)
POLICY="synthetic_30s_prefix_and_managed_replay"

def validate(bars,start,end):
    if end<=start or (end-start)%STEP or len(bars)!=(end-start)//STEP:
        raise ValueError("Incomplete 30s coverage")
    for i,b in enumerate(bars):
        if clock(b.start)!=start+i*STEP:raise ValueError("Noncontiguous 30s bars")
        o,h,l,c=(ticks(getattr(b,k)) for k in ("open","high","low","close"))
        if not l<=min(o,c)<=max(o,c)<=h:raise ValueError("Invalid OHLC")

def geometry(prefix,start,cut):
    validate(prefix,start,cut)
    rows=[{k:ticks(getattr(b,k))/4 for k in ("open","high","low","close")} for b in prefix]
    gaps=detect_fvgs(rows)
    events={e.created_index:e.inverted_index for e in detect_ifvg_events(rows)}
    out=[]
    for g in gaps:
        wick=next((i for i in range(g.created_index+1,len(rows)) if
                   (rows[i]["low"]<g.lower if g.direction==1 else rows[i]["high"]>g.upper)),None)
        strict=events.get(g.created_index)
        def seen(i):return (start+(i+1)*STEP).isoformat() if i is not None else None
        out.append({"formation_index":g.created_index,"formation_available_at":seen(g.created_index),
            "direction":-g.direction,"lower_ticks":ticks(g.lower),"upper_ticks":ticks(g.upper),
            "wick_observed":seen(wick),"strict_close_observed":seen(strict),"source_selected":None})
    return out

def prepare(*,context_packet,plan,target,prefix,trigger,management):
    base=_prepare_for_cadence(context_packet=context_packet,plan=plan,target=target,seconds=30)
    f=base["frozen"];ctx=f["context"];cut=clock(context_packet["context"]["as_of"])
    start,end=bounds(context_packet["context"]["day"],ctx["session"])
    if ctx["model"]!="M3" or ctx["trigger_seconds"]!=30:raise ValueError("Explicit M3/30s required")
    keys={"context_sha256","prefix_sha256","feed_id","instrument","kind","seconds","formation_index","comparator","known_at","evidence_ref"}
    if not isinstance(trigger,dict) or set(trigger)!=keys:raise ValueError("Exact trigger binding required")
    if trigger["kind"]!="synthetic_control" or type(trigger["seconds"]) is not int or trigger["seconds"]!=30:
        raise ValueError("Synthetic 30s provenance required")
    if any(trigger[k]!=v for k,v in {"context_sha256":f["context_sha256"],"feed_id":ctx["feed_id"],"instrument":"MNQ","prefix_sha256":path_digest(prefix)}.items()):
        raise ValueError("Trigger identity mismatch")
    known=clock(trigger["known_at"])
    if known!=cut:raise ValueError("Trigger snapshot must be known at cutoff")
    if type(trigger["formation_index"]) is not int or trigger["comparator"] not in ("wick","strict_close"):
        raise ValueError("Explicit geometry comparator required")
    candidates=geometry(prefix,start,cut)
    selected=next((x for x in candidates if x["formation_index"]==trigger["formation_index"]),None)
    blockers=list(f["blockers"])
    field=trigger["comparator"]+"_observed"
    if selected is None or selected[field]!=cut.isoformat() or selected["direction"]!=f["risk"]["side"]:
        blockers.append("selected_comparator_not_observed_at_cut")
    m=_prepare_management(base,context_packet,management)
    frozen={"base_sha256":base["frozen_sha256"],"managed_sha256":m["managed_sha256"],
            "trigger":{**trigger,"known_at":known.isoformat(),"evidence_ref":ident(trigger["evidence_ref"])},
            "selected_geometry":selected,"policy":POLICY,"blockers":blockers}
    return {"frozen":frozen,"native_sha256":digest(frozen),"base":base,"management":m["management"],
            "status":"synthetic_replay_ready" if not blockers else "abstain_or_review",**FLAGS}

def run(*,context_packet,plan,target,prefix,trigger,management,native_sha256,bars,path_binding):
    p=prepare(context_packet=context_packet,plan=plan,target=target,prefix=prefix,trigger=trigger,management=management)
    if native_sha256!=p["native_sha256"]:raise ValueError("Frozen native plan changed")
    f=p["base"]["frozen"];ctx=f["context"];q=f["risk"]
    result={"native_sha256":native_sha256,"status":p["status"],"blockers":p["frozen"]["blockers"],
            "numerical_result":None,"synthetic_slot_consumed":False,"synthetic_slot_released":False,
            "reentry_authorized":False,"source_trigger_adjudicated":False,**FLAGS}
    if result["blockers"]:return result
    keys={"native_sha256","feed_id","instrument","path_sha256","kind","seconds","known_at","evidence_ref"}
    if not isinstance(path_binding,dict) or set(path_binding)!=keys:raise ValueError("Exact native path binding required")
    if path_binding["kind"]!="synthetic_control":
        return {**result,"status":"abstain_or_review","blockers":["historical_source_replay_not_certified"]}
    if type(path_binding["seconds"]) is not int or path_binding["seconds"]!=30:raise ValueError("Explicit 30s cadence required")
    if any(path_binding[k]!=v for k,v in {"native_sha256":native_sha256,"feed_id":ctx["feed_id"],"instrument":"MNQ","path_sha256":path_digest(bars)}.items()):
        raise ValueError("Native path identity mismatch")
    cut,end=(datetime.fromisoformat(f[k]) for k in ("cut","end"))
    if clock(path_binding["known_at"])<end:raise ValueError("Incomplete path availability")
    ident(path_binding["evidence_ref"]);validate(bars,cut,end)
    if ticks(bars[0].open)!=q["entry_ticks"]:
        return {**result,"status":"synthetic_no_fill","blockers":["opening_reference_changed"]}
    n=_simulate(f,p["management"],bars,30)
    return {**result,"status":"synthetic_scenario_complete","synthetic_slot_consumed":True,
            "numerical_result":{**n,"bar_seconds":30,"policy":POLICY},
            "path_sha256":path_binding["path_sha256"]}
