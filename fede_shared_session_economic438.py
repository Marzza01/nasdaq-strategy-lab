"""Shared-session economic screening; engineering hypotheses, not trades or source eligibility."""
from collections import Counter
from datetime import timedelta
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_shared_session437 import market,m2_candidate,m3_candidate,DAY,FEED,STEP,MIN,FLAGS
from fede_live_observer_store import ObserverStore
from fede_2026_model_review_contract import observer_m1_review,review_observer_m1_risk
from fede_2026_bound_context_review import context_identity
from fede_2026_m1_objective_risk_binding import review_objective_risk
from fede_m2_dossier417 import replay as m2_replay
from fede_m3_dossier420 import replay as m3_replay
from fede_2026_m3_destination_poi_review import inventory as destinations
from fede_day17_19_execution_review import ticks
from fede_local_journal_store import encode,digest,canonical
from fede_local_journal_backup import write_new
from fede_october_native_data414 import SAMPLE_SHA
from fede_structure_liquidity_poi_tool import clock

COMMON=dict(equity_usd="10000",risk_percent="0.5",contracts=1,
    entry_fee_per_contract="0.75",exit_fee_per_contract="0.75",
    entry_slippage_ticks=1,exit_slippage_ticks=1,evidence_ref="engineering hypothesis; not source selection")
def base(plan,cut):
    return dict(COMMON,known_at=cut.isoformat(),**plan)
def screen_m1(out,rows,c,cut,minute,*,bracket_sink=None,day=DAY,feed_id=FEED):
    rid=c["record_id"];side=c["identity"]["side"];b=minute[-1]
    r=next(r for r in observer_m1_review(out,prefix_rows=rows) if r["record_id"]==rid)
    ladder=r["objective_ladders"]["first_strict_close_observed_at"]
    if ladder is None or ladder["cut"]!=cut.isoformat():raise ValueError("Strict-close ladder missing")
    levels=[v for v in ladder["levels"] if v["all_threshold_unobserved"]]
    entry=ticks(b["close"]);stop=ticks(b["low" if side==1 else "high"])-side
    meta=dict(model="M1",cut=cut.isoformat(),id=rid,side=side,untouched_objective_count=len(levels))
    if not levels:return dict(meta,status="no_untouched_objective",economic=None)
    ctx=dict(account_scope="engineering hypothetical",instrument="MNQ",feed_id=feed_id,day=day,session="NY_AM",
        as_of=cut,model="M1",opportunity_id=rid,trigger_seconds=60)
    _,h=context_identity(ctx)
    packet=dict(context=ctx,ledger_inputs=dict(day=day,session="NY_AM",as_of=cut,events=[],coverage=[]))
    plan=dict(COMMON,context_sha256=h,known_at=cut,side=side,entry_reference=entry/4,initial_stop=stop/4)
    args=dict(output=out,prefix_rows=rows,record_id=rid,context_packet=packet,plan=plan)
    risk=review_observer_m1_risk(**args)["declared_risk_review"]
    sel=dict(record_id=rid,observer_payload_sha256=out["payload_sha256"],risk_plan_sha256=risk["risk_plan_sha256"],
        history_sha256=None,trigger="first_strict_close_observed_at",final_level_id=levels[0]["level_id"],
        intermediate_level_id=None,contextual_dol_level_id=None,known_at=cut,evidence_ref=COMMON["evidence_ref"])
    result=review_objective_risk(**args,selection=sel)
    target=result["objective_declaration"]["roles"]["final"]["price_ticks"]
    if bracket_sink is not None:bracket_sink(dict(model="M1",id=rid,cut=cut.isoformat(),side=side,entry=entry,stop=stop,target=target,binding_sha256=result["objective_declaration_sha256"]))
    return dict(meta,status="reviewed",binding_sha256=result["objective_declaration_sha256"],
        economic=math_summary(entry,stop,target,side),source_conditions=r["source_conditions"])
def math_summary(entry,stop,target,side):
    dist=side*(entry-stop);reward=side*(target-entry)
    if dist<=0 or reward<=0:raise ValueError("Invalid engineering bracket")
    cost=Fraction(5,2);unit=Fraction(dist,2)+cost
    return dict(risk_usd=str(unit),net_reward_usd=str(Fraction(reward,2)-cost),
        net_rr=str((Fraction(reward,2)-cost)/unit),within_risk_cap=unit<=50,
        positive_net_reward=Fraction(reward,2)>cost)
def screen_other(m,q,*,bracket_sink=None,feed_id=FEED):
    cut=q["cut"];side=q["side"];b=q["bars"][-1] if m=="M2" else q["tape"]["bars"][-1]
    entry=ticks(b["close"]);stop=ticks(b["low" if side==1 else "high"])-side
    p=dict(instrument="MNQ",feed_id=feed_id,review=encode(q))
    if m=="M3":p["review_version"]=2
    replay=m2_replay if m=="M2" else m3_replay
    seq=replay(p)["sequence"]
    meta=dict(model=m,cut=cut.isoformat(),id=seq["review_sha256"],side=side,
        geometry_blockers=seq["geometry_review"]["blockers"],manual_blockers=seq["manual_review"]["blockers"])
    if m=="M2":
        plan=base(dict(trigger="close",final_reference_id=seq["objectives"]["final_reference_id"],
            intermediate_reference_id=seq["objectives"]["intermediate_reference_id"],target_offset_ticks=0,
            entry_reference=str(entry/4),stop_bar=b["timestamp"].isoformat(),stop_buffer_ticks=1),cut)
    else:
        _,zs=destinations(bars=q["bars"],decision=cut-STEP,direction=side)
        z=next(z for z in zs if z["id"]==q["selection"]["destination_id"])
        target=ticks(z["lower"] if side==1 else z["upper"])
        if side*(target-entry)<=0:return dict(meta,status="destination_not_ahead_at_actual_cut",economic=None)
        plan=base(dict(trigger="close",destination_id=z["id"],entry_reference=str(entry/4),take_profit=str(target/4),
            stop_bar=b["timestamp"].isoformat(),stop_cadence_seconds=30,stop_buffer_ticks=1),cut)
    result=replay(dict(p,economic_plan=plan))["economic"]
    r=result["risk"];target=result["objectives"]["final_target_ticks"] if m=="M2" else result["destination"]["take_profit_ticks"]
    metrics=math_summary(entry,stop,target,side)
    if Fraction(r["total_usd_exact"])!=Fraction(metrics["risk_usd"]) or Fraction(r["net_reward_risk_exact"])!=Fraction(metrics["net_rr"]):
        raise ValueError("Economic arithmetic mismatch")
    if bracket_sink is not None:bracket_sink(dict(model=m,id=meta["id"],cut=cut.isoformat(),side=side,entry=entry,stop=stop,target=target,binding_sha256=result["economic_sha256"]))
    return dict(meta,status="reviewed",binding_sha256=result["economic_sha256"],economic=metrics,blockers=result["blockers"])

def run(*,bracket_sink=None,day=DAY,feed_id=FEED,market_input=None,bar_source_sha256=None):
    if market_input is None:
        if day!=DAY or feed_id!=FEED or bar_source_sha256 is not None:raise ValueError("Default tick sample identity required")
        half,minute,vol=market()
    else:
        if not bar_source_sha256:raise ValueError("Explicit alternate bar source hash required")
        half,minute,vol=market_input
    cfg=dict(day=day,session="NY_AM",feed_id=feed_id,contract="MNQZ2026",input_kind="offline_replay")
    cases=[];counts=Counter()
    with TemporaryDirectory() as d,ObserverStore(Path(d)/"observer.db",**cfg) as o:
        for i,b in enumerate(half[60:],60):
            cut=b["timestamp"]+STEP
            rec=o.ingest(dict(start=b["timestamp"],received_at=cut,feed_id=feed_id,contract=cfg["contract"],
                **{k+"_ticks":ticks(b[k]) for k in ("open","high","low","close")},volume=vol[i]))
            if not o.observer.start<=cut<o.observer.end:continue
            mins=minute[:(i+1)//2]
            out=rec["output"]
            cs=[c for x in out["payload"]["observations"] if x["cadence"]==60 for c in x["candidate_geometry"] if "ifvg_first_strict_close" in c["comparators"]]
            for c in cs:cases.append(screen_m1(out,o.observer.rows,c,cut,mins,bracket_sink=bracket_sink,day=day,feed_id=feed_id))
            if cut.second==0:
                counts["M2_cutoffs_screened"]+=1
                q=m2_candidate(mins,cut)
                if q:cases.append(screen_other("M2",q,bracket_sink=bracket_sink,feed_id=feed_id))
            else:
                counts["M3_cutoffs_screened"]+=1
                q=m3_candidate(half[:i+1],mins,cut,feed_id=feed_id)
                if q:cases.append(screen_other("M3",q,bracket_sink=bracket_sink,feed_id=feed_id))
        counts["observer_bars"]=o.count
    stats={}
    for m in ("M1","M2","M3"):
        v=[c for c in cases if c["model"]==m];e=[c["economic"] for c in v if c["economic"] is not None]
        stats[m]=dict(fixtures=len(v),economic_reviews=len(e),missing_economic=len(v)-len(e),
            within_cap=sum(x["within_risk_cap"] for x in e),positive_net_reward=sum(x["positive_net_reward"] for x in e),
            both=sum(x["within_risk_cap"] and x["positive_net_reward"] for x in e))
    result=dict(format="fede_shared_session_economic_screen/v1",day=day.isoformat(),feed_id=feed_id,tick_sha256=SAMPLE_SHA,
        counts=dict(counts),stats=stats,cases=cases,hypothesis=COMMON,
        scope="all observer first strict closes; first engineering M2 fixture per minute and M3 fixture per half-minute :30 cutoff",
        no_full_role_combination_enumeration=True,source_eligibility_unresolved=True,source_model_certified=False,
        source_budget_unresolved=True,independent_holdout=False,**FLAGS)
    if market_input is not None:
        result["format"]="fede_shared_session_economic_bar_screen/v1"
        del result["tick_sha256"]
        result["bar_source_sha256"]=bar_source_sha256
        result["bar_source_independently_authenticated"]=False
    return dict(result,screen_sha256=digest(result))
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",required=True);a=p.parse_args()
    r=run();write_new(a.output,canonical(r).encode("utf-8"));print(r["counts"],r["stats"],r["screen_sha256"],flush=True)
