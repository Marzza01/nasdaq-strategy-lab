"""Two-stage B-2026 synthetic integration; no source promotion or historical performance."""
from datetime import datetime,timedelta
from fractions import Fraction
from fede_2026_risk_position_review import review_plan
from fede_2026_bound_context_review import digest,review as bound_review
from fede_2026_opportunity_ledger_review import clock,ident,bounds
from fede_day17_19_execution_review import ticks
from fede_b2026_bracket_replay import Bracket,replay_bracket

FLAGS=dict(execution_authorized=False,source_fidelity_certified=False,backtest_trade=False,live_order=False,trade_signal=False)
POLICY="synthetic_fixed_bracket_next_open_exact_reference_no_be"

def prepare(*,context_packet,plan,target):
    return _prepare_for_cadence(context_packet=context_packet,plan=plan,target=target,seconds=60)

def _prepare_for_cadence(*,context_packet,plan,target,seconds):
    if type(seconds) is not int or seconds not in (30,60):raise ValueError("Unsupported cadence")
    r=review_plan(context_packet=context_packet,plan=plan)
    ctx=r["context"];q=r["risk_plan"];cut=clock(context_packet["context"]["as_of"])
    _,end=bounds(context_packet["context"]["day"],ctx["session"])
    if not isinstance(target,dict) or set(target)!={"context_sha256","risk_plan_sha256","price","known_at","evidence_ref"}:
        raise ValueError("Exact target binding required")
    if target["context_sha256"]!=r["context_sha256"] or target["risk_plan_sha256"]!=r["risk_plan_sha256"]:
        raise ValueError("Target identity mismatch")
    known=clock(target["known_at"])
    if known>cut:raise ValueError("Future target")
    tp=ticks(target["price"]);side=q["side"];entry=q["entry_ticks"]
    if side*(tp-entry)<=q["entry_slippage_ticks"]:raise ValueError("Target must be beyond adverse entry")
    blockers=list(r["blockers"])
    if (ctx["model"]=="M3")!=(seconds==30) or ctx["trigger_seconds"]!=seconds:blockers.append("native_trigger_execution_bridge_unavailable")
    if cut.second%seconds or cut.microsecond or cut>=end:blockers.append("minute_boundary_required" if seconds==60 else "half_minute_boundary_required")
    if entry+side*q["entry_slippage_ticks"]<=0:raise ValueError("Nonpositive hypothetical entry after slippage")
    bound=bound_review(**context_packet)
    if bound["context_sha256"]!=r["context_sha256"] or bound["budget_sha256"]!=r["budget_snapshot_sha256"]:
        raise ValueError("Review snapshot mismatch")
    frozen={"bound_review_sha256":digest(bound),"context":ctx,"context_sha256":r["context_sha256"],"budget_sha256":r["budget_snapshot_sha256"],
        "risk_plan_sha256":r["risk_plan_sha256"],"risk":q,"target_ticks":tp,"target_known_at":known.isoformat(),
        "target_evidence_ref":ident(target["evidence_ref"]),"cut":cut.isoformat(),"end":end.isoformat(),"policy":POLICY if seconds==60 else "synthetic_native_30s_next_open_exact_reference",
        "blockers":list(dict.fromkeys(blockers))}
    return {"frozen":frozen,"frozen_sha256":digest(frozen),
        "status":"synthetic_replay_ready" if not blockers else "abstain_or_review",**FLAGS}

def path_digest(bars):
    return digest([{"start":clock(b.start).isoformat(),**{k:ticks(getattr(b,k)) for k in ("open","high","low","close")}} for b in bars])

def run(*,context_packet,plan,target,frozen_sha256,bars,path_binding):
    p=prepare(context_packet=context_packet,plan=plan,target=target)
    if frozen_sha256!=p["frozen_sha256"]:raise ValueError("Frozen plan changed")
    f=p["frozen"];q=f["risk"]
    result={"frozen_sha256":frozen_sha256,"status":p["status"],"blockers":list(f["blockers"]),
        "numerical_result":None,"synthetic_slot_consumed":False,"synthetic_slot_released":False,
        "reentry_authorized":False,**FLAGS}
    if f["blockers"]:return result
    keys={"frozen_sha256","feed_id","instrument","path_sha256","kind","known_at","evidence_ref"}
    if not isinstance(path_binding,dict) or set(path_binding)!=keys:raise ValueError("Exact path binding required")
    if path_binding["kind"]!="synthetic_control":
        result.update(status="abstain_or_review",blockers=["historical_source_replay_not_certified"])
        return result
    if any(path_binding[k]!=v for k,v in {"frozen_sha256":frozen_sha256,"feed_id":f["context"]["feed_id"],"instrument":"MNQ"}.items()):
        raise ValueError("Path identity mismatch")
    ident(path_binding["evidence_ref"])
    cut=datetime.fromisoformat(f["cut"]);end=datetime.fromisoformat(f["end"])
    if clock(path_binding["known_at"])<end:raise ValueError("Incomplete path availability")
    if path_binding["path_sha256"]!=path_digest(bars):raise ValueError("Path hash mismatch")
    if len(bars)!=int((end-cut)/timedelta(minutes=1)) or any(clock(b.start)!=cut+i*timedelta(minutes=1) for i,b in enumerate(bars)):
        raise ValueError("Incomplete or noncontiguous replay path")
    for b in bars:
        o,h,l,c=(ticks(getattr(b,k)) for k in ("open","high","low","close"))
        if not l<=min(o,c)<=max(o,c)<=h:raise ValueError("Invalid OHLC")
    if ticks(bars[0].open)!=q["entry_ticks"]:
        result.update(status="synthetic_no_fill",blockers=["opening_reference_changed"])
        return result
    bracket=Bracket(cut,q["side"],q["initial_stop_ticks"]/4,f["target_ticks"]/4,q["entry_slippage_ticks"],
        float(Fraction(q["entry_fee_per_contract"])+Fraction(q["exit_fee_per_contract"])),contracts=q["contracts"])
    # Preserve identical output for symmetric legacy scenarios.
    kwargs={} if q["entry_slippage_ticks"]==q["exit_slippage_ticks"] else {"exit_slippage_ticks":q["exit_slippage_ticks"]}
    numeric=replay_bracket(bracket,bars,clock_policy="source_2026_research",**kwargs)
    filled=numeric["status"]=="simulated_bracket_scenario_only"
    result.update(status="synthetic_scenario_complete" if filled else "synthetic_no_fill",
        numerical_result=numeric,synthetic_slot_consumed=filled,path_sha256=path_binding["path_sha256"])
    return result
