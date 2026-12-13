"""October second-opportunity context after a declared stopped-out campaign.
No automatic reentry, sizing, fill inference or cross-version rule transfer.
"""
from datetime import timedelta
from fractions import Fraction
from pathlib import Path
from hashlib import sha256
from fede_october_bound_management412 import review as bound,geometry,view,pivot,index_at
from fede_october_management411 import amount
from fede_2026_october_profile import clock
from fede_ifvg_version_scope import cues,window
from fede_2026_october_source_review409 import norm
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_october_reentry_section455_2026-12-12.json"
CAP=ROOT/"reports/_source_caption_temp/section409/f95Gt3-iIvo.es-orig.vtt"
SHA="01e1286eca07f7b53c737837e0cd682ca62b06795ad68cca7bde55eb86c14a2c"
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def documentary():
    raw=CAP.read_bytes()
    if sha256(raw).hexdigest()!=SHA:raise ValueError("Source identity mismatch")
    c=cues(raw)
    for a,b,terms in [(680,770,("chance de reentrar","30 segundos","liquar este high","no entre")),
                      (1190,1240,("segundo trade","250","volvio a dar una")),
                      (1240,1305,("350 usd","600 en el dia"))]:
        s=norm(window(c,a,b))
        if not all(t in s for t in terms):raise ValueError("Source anchor absent "+str(a))
    return dict(video_id="f95Gt3-iIvo",caption_sha256=SHA,spans=[[680,770],[1190,1240],[1240,1305]],
        narrated_stop_then_new_sweep_and_opportunity=True,narrated_30s_invalidation_example=True,
        initial_reentry_cadence_uncertain=True,exact_pivot_gap_and_fill_unverified=True,
        universal_reentry_rule=None,after_break_even_rule=None,source_model_certified=False,**FLAGS)
def review(*,previous,liquidity,trigger,proposed_risk_usd):
    p=bound(previous);m=previous["management"];t=previous["tape"];side=m["side"]
    events=m["events"];account=p["accounting"];last=account["timeline"][-1]
    if events[-1]["kind"]!="exit" or last["remaining"]!=0:raise ValueError("Prior campaign must be explicitly flat")
    exit_event=events[-1];flat=clock(exit_event["at"]);known=clock(exit_event["known_at"])
    if len(account["timeline"])<2:raise ValueError("Missing prior open state")
    stop=account["timeline"][-2]["stop_ticks"]
    if stop is None:raise ValueError("Missing preceding reported stop")
    cut=clock(t["cut"])
    if not isinstance(liquidity,dict) or set(liquidity)!={"cadence_seconds","pivot_bar","width"}:raise ValueError("Explicit liquidity selection required")
    sec=liquidity["cadence_seconds"];rows,start,step=view(t,cut,sec)
    i=index_at(rows,start,step,liquidity["pivot_bar"])
    level,available=pivot(rows,i,liquidity["width"],-side);av=start+available*step
    field="low" if side==1 else "high"
    before=[];after=[];ambiguous=[]
    for j in range(available,len(rows)):
        a=start+j*step;b=a+step
        if side*(rows[j][field]-level)>=0:continue
        if b<=flat:before.append(b.isoformat())
        elif a<known:ambiguous.append(b.isoformat())
        else:after.append(b.isoformat())
    sweep=after[0] if after else None
    g=geometry(t,cut,side,trigger)
    if trigger["kind"]!="ifvg":raise ValueError("Explicit IFVG comparison required")
    obs=clock(g["observed_at"])
    loss=Fraction(last["realized_loss_without_profit_credits_usd_exact"])
    net=Fraction(last["realized_net_usd_exact"])
    daily=amount(m["plan"]["daily_budget_usd"]);prior=amount(m["plan"]["prior_daily_loss_usd"])
    proposed=amount(proposed_risk_usd)
    if proposed<=0:raise ValueError("Positive explicit proposed risk required")
    remaining=max(Fraction(0),daily-prior-loss)
    diagnostics=[]
    if side*(exit_event["price_ticks"]-stop)>0:diagnostics.append("final_exit_not_at_or_beyond_reported_stop")
    if net>=0:diagnostics.append("prior_campaign_net_loss_not_reported")
    if av>known:diagnostics.append("pivot_not_known_by_prior_exit_evidence")
    if before:diagnostics.append("selected_liquidity_already_crossed_before_flat")
    if ambiguous:diagnostics.append("sweep_in_exit_or_evidence_boundary_unresolved")
    if sweep is None:diagnostics.append("new_completed_sweep_unobserved")
    if obs<=known:diagnostics.append("trigger_not_strictly_after_prior_exit_evidence")
    if sweep is not None and obs<=clock(sweep):diagnostics.append("trigger_not_strictly_after_new_sweep")
    if g["reference_id"]==p["initial"]["reference_id"]:diagnostics.append("initial_trigger_reused")
    if proposed>remaining:diagnostics.append("proposed_risk_exceeds_declared_remaining_daily_budget")
    if not account["within_daily_budget"] or not account["within_trade_budget"]:diagnostics.append("prior_campaign_budget_breach")
    out=dict(format="fede_october_second_opportunity_context/v1",previous_review_sha256=p["review_sha256"],
        cut=cut.isoformat(),previous_flat_at=flat.isoformat(),previous_exit_known_at=known.isoformat(),
        previous_net_usd_exact=str(net),previous_loss_without_profit_credit_usd_exact=str(loss),
        final_exit_at_or_beyond_reported_stop=side*(exit_event["price_ticks"]-stop)<=0,
        liquidity=dict(selection=liquidity,available_at=av.isoformat(),level_ticks=level,
            prior_crossings=before,boundary_crossings=ambiguous,first_new_sweep=sweep),
        trigger=g,proposed_risk_usd_exact=str(proposed),remaining_declared_daily_budget_usd_exact=str(remaining),
        diagnostics=diagnostics,chronology_and_budget_comparison_clear=not diagnostics,
        prior_exit_cause_authenticated=False,source_reentry_certified=False,source_model_certified=False,
        intrabar_order_resolved=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def fixture():
    from datetime import datetime,timezone
    start=datetime(2026,10,9,13,30,tzinfo=timezone.utc)
    def stamp(i):return (start+timedelta(seconds=i)).isoformat()
    data=[(125,130,120,125),(125,128,120,122),(100,105,98,100),(100,119,99,116),
        (116,118,110,115),(115,117,110,112),(112,113,100,101),(101,103,95,96),
        (96,99,90,95),(95,99,91,97),(97,114,95,113),(113,116,110,115),
        (115,119,111,118),(118,121,115,120),(120,123,117,122),(122,125,119,124)]
    tape=dict(instrument="MNQ",feed_id="synthetic",provenance="synthetic_test",cadence_seconds=15,start=stamp(0),cut=stamp(240),
        bars=[dict(timestamp=stamp(i*15),open_ticks=o,high_ticks=h,low_ticks=l,close_ticks=c) for i,(o,h,l,c) in enumerate(data)])
    def event(i,kind,**extra):return dict(id=str(i),kind=kind,at=stamp(i),known_at=stamp(i),evidence_ref="synthetic",**extra)
    m=dict(instrument="MNQ",side=1,cut=tape["cut"],plan=dict(known_at=stamp(0),evidence_ref="synthetic",initial_stop_ticks=110,
        trade_budget_usd=100,daily_budget_usd=200,prior_daily_loss_usd=0,exit_fee_per_contract_usd=1,slippage_ticks=1),
        events=[event(61,"entry",price_ticks=116,contracts=1,fee_usd=1,confirmation_id=None),
            event(80,"exit",price_ticks=110,contracts=1,fee_usd=1)])
    previous=dict(tape=tape,management=m,initial_selection=dict(kind="ifvg",cadence_seconds=15,formation_bar=stamp(30),criterion="midpoint_close"),confirmations={},stops={})
    return dict(previous=previous,liquidity=dict(cadence_seconds=15,pivot_bar=stamp(30),width=1),
        trigger=dict(kind="ifvg",cadence_seconds=30,formation_bar=stamp(120),criterion="far_close"),proposed_risk_usd=100)
def build():
    q=fixture()
    return dict(section=455,source=documentary(),synthetic=review(**q),
        budget_conflict=review(**dict(q,proposed_risk_usd=196)),source_example=False,no_new_backtest=True,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"))
    print("RESULT",r["synthetic"]["diagnostics"],r["synthetic"]["liquidity"],r["synthetic"]["remaining_declared_daily_budget_usd_exact"],r["budget_conflict"]["diagnostics"],"SHA",digest(r),flush=True)
