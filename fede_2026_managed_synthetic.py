"""Synthetic fixed-risk partial exits and delayed stop movement; no source inference."""
from datetime import timedelta
from fractions import Fraction
from fede_2026_synthetic_pipeline import prepare as base_prepare,run as base_run,FLAGS
from fede_2026_bound_context_review import digest
from fede_2026_opportunity_ledger_review import clock,ident
from fede_day17_19_execution_review import ticks

POLICY="synthetic_partials_stop_first_be_next_bar"

def prepare(*,context_packet,plan,target,management):
    base=base_prepare(context_packet=context_packet,plan=plan,target=target)
    return _prepare_management(base,context_packet,management)

def _prepare_management(base,context_packet,management):
    f=base["frozen"];q=f["risk"];side=q["side"];entry=q["entry_ticks"]+side*q["entry_slippage_ticks"]
    if not isinstance(management,dict) or set(management)!={"base_frozen_sha256","known_at","evidence_ref","partials","be_trigger"}:
        raise ValueError("Exact management plan required")
    if management["base_frozen_sha256"]!=base["frozen_sha256"]:raise ValueError("Management binding mismatch")
    known=clock(management["known_at"])
    if known>clock(context_packet["context"]["as_of"]):raise ValueError("Future management evidence")
    if not isinstance(management["partials"],list):raise ValueError("Explicit partial schedule required")
    partials=[];prev=entry;qty=0
    for p in management["partials"]:
        if not isinstance(p,dict) or set(p)!={"price","contracts"}:raise ValueError("Invalid partial")
        t=ticks(p["price"]);n=p["contracts"]
        if type(n) is not int or n<1 or side*(t-prev)<=0 or side*(f["target_ticks"]-t)<=0:
            raise ValueError("Ordered partials strictly between entry and final target required")
        qty+=n;prev=t;partials.append({"ticks":t,"contracts":n})
    if qty>=q["contracts"]:raise ValueError("Final target requires positive remaining quantity")
    be=None if management["be_trigger"] is None else ticks(management["be_trigger"])
    if be is not None and not (side*(be-entry)>0 and side*(f["target_ticks"]-be)>0):
        raise ValueError("BE trigger must lie strictly between entry and final target")
    normalized={"base_frozen_sha256":base["frozen_sha256"],"known_at":known.isoformat(),
        "evidence_ref":ident(management["evidence_ref"]),"partials":partials,"be_trigger_ticks":be,
        "policy":POLICY}
    return {"base":base,"management":normalized,"managed_sha256":digest(normalized),
        "status":base["status"],**FLAGS}

def run(*,context_packet,plan,target,management,managed_sha256,frozen_sha256,bars,path_binding):
    p=prepare(context_packet=context_packet,plan=plan,target=target,management=management)
    if p["managed_sha256"]!=managed_sha256:raise ValueError("Frozen management changed")
    # Reuse all original path and frozen-context validation. Its numerical output
    # is discarded; only eligibility / no-fill is used.
    prior=base_run(context_packet=context_packet,plan=plan,target=target,frozen_sha256=frozen_sha256,bars=bars,path_binding=path_binding)
    if prior["status"]!="synthetic_scenario_complete":
        return {**prior,"managed_sha256":managed_sha256}
    numeric=_simulate(p["base"]["frozen"],p["management"],bars,60)
    return {**prior,"numerical_result":numeric,"managed_sha256":managed_sha256,
        "synthetic_slot_consumed":True,"synthetic_slot_released":False,**FLAGS}

def _simulate(f,m,bars,seconds):
    q=f["risk"];side=q["side"];slip=q["entry_slippage_ticks"];exit_slip=q["exit_slippage_ticks"]
    entry=q["entry_ticks"]+side*slip;stop=q["initial_stop_ticks"];target_tick=f["target_ticks"]
    rem=q["contracts"];partials=list(m["partials"]);be=m["be_trigger_ticks"]
    fills=[];ambiguous=[];activation=None;gross=Fraction(0);exit_fee=Fraction(q["exit_fee_per_contract"])
    def close(n,raw,reason,ts):
        nonlocal rem,gross
        price=raw-side*exit_slip
        if price<=0 or not 0<n<=rem:raise ValueError("Invalid simulated exit")
        g=Fraction(side*(price-entry)*n,2);gross+=g;rem-=n
        fills.append({"bar_start":clock(ts).isoformat(),"reason":reason,"contracts":n,"price_ticks":price,
            "remaining":rem,"gross_usd_exact":str(g),"exit_fee_usd_exact":str(exit_fee*n)})
    for i,b in enumerate(bars):
        ts=clock(b.start);o,h,l,c=(ticks(getattr(b,k)) for k in ("open","high","low","close"))
        adverse=l if side==1 else h;fav=h if side==1 else l
        # Opening is observable before the intrabar range. Stop gaps use open.
        if side*(o-stop)<=0:
            close(rem,o,"break_even_gap" if activation else "stop_gap",ts);break
        while partials and side*(o-partials[0]["ticks"])>=0:
            x=partials.pop(0);close(x["contracts"],x["ticks"],"partial_gap",ts)
        if side*(o-target_tick)>=0:
            close(rem,target_tick,"target_gap",ts);break
        # Unordered intrabar touches: adverse first, never assume a favorable path.
        if side*(adverse-stop)<=0:
            if side*(fav-target_tick)>=0 or any(side*(fav-x["ticks"])>=0 for x in partials) or (be is not None and activation is None and side*(fav-be)>=0):
                ambiguous.append(ts.isoformat())
            close(rem,stop,"break_even_stop" if activation else "stop",ts);break
        while partials and side*(fav-partials[0]["ticks"])>=0:
            x=partials.pop(0);close(x["contracts"],x["ticks"],"partial",ts)
        if side*(fav-target_tick)>=0:
            close(rem,target_tick,"target",ts);break
        if i==len(bars)-1:
            close(rem,c,"window_close",ts);break
        if be is not None and activation is None and side*(fav-be)>=0:
            stop=entry;activation=ts+timedelta(seconds=seconds)
    if rem!=0:raise AssertionError("Incomplete synthetic closure")
    fees=(Fraction(q["entry_fee_per_contract"])+exit_fee)*q["contracts"]
    return {"status":"synthetic_managed_scenario_only","entry_ticks":entry,"contracts":q["contracts"],
        "fills":fills,"remaining_contracts":rem,"gross_usd_exact":str(gross),
        "total_fees_usd_exact":str(fees),"net_usd_exact":str(gross-fees),
        "be_activation_at":activation.isoformat() if activation else None,
        "ambiguous_stop_favorable_bars":ambiguous,"policy":POLICY}
