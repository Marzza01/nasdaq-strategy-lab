"""November 21 documentary profile and independent retrospective daily risk review.
Do not import this into August V2 or October. No orders, trade signals or source selector.
"""
from datetime import date,datetime,time
from fractions import Fraction
from pathlib import Path
from hashlib import sha256
import json
from fede_2026_source_schedule import NY
from fede_2026_october_profile import clock
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_local_journal_backup import write_new
from fede_2026_asia_pm_candidates import ROOT
CAP=ROOT/"reports/_source_caption_temp/section431/1lvGRmVX9J0.es-orig.vtt"
CAP_SHA="0c8f7b5d6229fde75ec6fd6f604c46d67327c5b273427802d5a9a74e05d92ce1"
PUBLIC=ROOT/"reports/fede_november_profile_section431_2026-12-12.json"
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def documentary():
    raw=CAP.read_bytes()
    if sha256(raw).hexdigest()!=CAP_SHA:raise ValueError("Source identity mismatch")
    c=cues(raw)
    spans=[
      (440,455,("ifvg a favor de la tendencia","toma de liquidez","entre otros")),
      (500,555,("cinco o 10 minutos","cuatro horas, una hora, 30 minutos y 15","9:30 a 10:15","10:15 a las 11","primer ifvg")),
      (575,615,("0.5 a","0.7%","1%","dos stop loss","un tp"))]
    for a,b,terms in spans:
        if not all(t in window(c,a,b) for t in terms):raise ValueError("Source anchor missing")
    return dict(format="fede_november_2026_documentary/v1",publication_date="2026-11-21",video_id="1lvGRmVX9J0",
       caption_sha256=CAP_SHA,spans=[list(x[:2]) for x in spans],
       entry=dict(ifvg=True,take_of_liquidity=True,trend_alignment_described=True,other_conditions_acknowledged=True,
          first_ifvg_in_session_aligned_with_trend=True,first_eligible_selector=None,trigger_cadence=None,exact_poi_selector=None),
       context=dict(pre_open_minutes=[5,10],timeframes_minutes=[1440,240,60,30,15],daily_direction_required_in_described_plan=True,ranking=None),
       clock=dict(start="09:30",end="10:15",timezone="America/New_York",previous_end="11:00",exact_end_inclusion=None),
       risk=dict(per_trade_percent=["0.5","0.7"],daily_loss_limit_percent="1",stop_after_win=True,stop_after_two_losses=True,
          first_loss_may_allow_another_trade=True,break_even_treatment=None,remaining_risk_below_minimum_rule=None,
          gross_vs_net_outcome_rule=None,account_equity_basis=None),
       scope="November 21 personal/recommended plan in original automatic captions; not a universal strategy specification",
       source_win_rate_verified=False,source_audio_independently_verified=False,august_unchanged=True,october_unchanged=True,
       source_model_certified=False,**FLAGS)

def cents(v,*,positive=False):
    if type(v) is not int or abs(v)>10**12 or (positive and v<=0):raise ValueError("Integer cents required")
    return v

def review(q):
    keys={"day","cut","equity_cents","equity_known_at","coverage","trades","proposed_risk_cents"}
    if set(q)!=keys:raise ValueError("Exact November review request required")
    d=date.fromisoformat(q["day"]);cut=clock(q["cut"])
    if cut.astimezone(NY).date()!=d:raise ValueError("NY civil day mismatch")
    midnight=datetime.combine(d,time(0),NY);start=datetime.combine(d,time(9,30),NY);end=datetime.combine(d,time(10,15),NY)
    equity=cents(q["equity_cents"],positive=True);risk=cents(q["proposed_risk_cents"],positive=True)
    if clock(q["equity_known_at"])>start:raise ValueError("Fixed equity must be known before session")
    cov=q["coverage"];complete=False
    if cov is not None:
        if set(cov)!={"start","end","known_at","evidence_ref"}:raise ValueError("Invalid coverage")
        a,b,k=map(clock,(cov["start"],cov["end"],cov["known_at"]))
        if not midnight<=a<=b<=k<=cut or not isinstance(cov["evidence_ref"],str) or not cov["evidence_ref"].strip():raise ValueError("Invalid coverage chronology")
        complete=a==midnight and b==cut
    if not isinstance(q["trades"],list) or len(q["trades"])>100:raise ValueError("Bounded trade history required")
    ids=set();rows=[];last=None
    for t in q["trades"]:
        if set(t)!={"trade_id","entry_at","closed_at","known_at","net_cents","exit_kind","evidence_ref"}:raise ValueError("Exact closed-position record required")
        a,b,k=map(clock,(t["entry_at"],t["closed_at"],t["known_at"]))
        if not midnight<=a<b<=k<=cut or (last is not None and a<last):raise ValueError("Chronological nonoverlapping completed positions required")
        if not isinstance(t["trade_id"],str) or not t["trade_id"].strip() or t["trade_id"] in ids:raise ValueError("Unique trade identity required")
        if not isinstance(t["evidence_ref"],str) or not t["evidence_ref"].strip():raise ValueError("Evidence reference required")
        if t["exit_kind"] not in ("tp","sl","be","other"):raise ValueError("Explicit exit label required")
        n=cents(t["net_cents"]);ids.add(t["trade_id"]);last=b
        rows.append(dict(trade_id=t["trade_id"],entry_at=a.isoformat(),closed_at=b.isoformat(),known_at=k.isoformat(),net_cents=n,exit_kind=t["exit_kind"],evidence_ref=t["evidence_ref"]))
    # Gross realized losses without crediting gains is a conservative research convention, not a stated accounting rule.
    loss=sum(max(0,-r["net_cents"]) for r in rows);cap=Fraction(equity,100)
    remaining=max(Fraction(0),cap-loss);minimum=Fraction(equity,200);maximum=Fraction(7*equity,1000)
    win_count=sum(r["net_cents"]>0 for r in rows);loss_count=sum(r["net_cents"]<0 for r in rows)
    tp_count=sum(r["exit_kind"]=="tp" for r in rows);sl_count=sum(r["exit_kind"]=="sl" for r in rows)
    blockers=[]
    if not complete:blockers.append("complete_declared_day_coverage_missing")
    if not start<=cut<end:blockers.append("outside_november_half_open_window")
    if win_count or tp_count:blockers.append("winning_position_or_tp_reported")
    if loss_count>=2 or sl_count>=2:blockers.append("two_losing_positions_or_sl_reported")
    if any(r["exit_kind"]=="be" or r["net_cents"]==0 for r in rows):blockers.append("break_even_policy_unresolved")
    if any((r["exit_kind"]=="tp" and r["net_cents"]<=0) or (r["exit_kind"]=="sl" and r["net_cents"]>=0) for r in rows):blockers.append("exit_label_and_net_result_disagree")
    if not minimum<=risk<=maximum:blockers.append("proposed_risk_outside_reported_band")
    if loss>=cap:blockers.append("reported_daily_loss_limit_reached")
    if risk>remaining:blockers.append("proposed_risk_exceeds_remaining_daily_cap")
    if remaining<minimum:blockers.append("remaining_cap_below_reported_minimum")
    out=dict(format="fede_november_daily_risk_review/v1",day=d.isoformat(),cut=cut.isoformat(),equity_cents=equity,
       reported_trades=rows,coverage_complete_declared=complete,coverage_evidence=cov,proposed_risk_cents=risk,
       loss_count=loss_count,win_count=win_count,tp_count=tp_count,sl_count=sl_count,
       realized_loss_cents=loss,net_cents=sum(r["net_cents"] for r in rows),
       daily_cap_cents_exact=str(cap),remaining_cap_cents_exact=str(remaining),
       band_cents_exact=[str(minimum),str(maximum)],blockers=blockers,comparison_passed=not blockers,
       fixed_equity_and_gross_loss_accounting_are_engineering_conventions=True,half_open_clock_is_engineering_convention=True,
       no_automatic_risk_resizing=True,open_positions_not_authenticated=True,account_authenticated=False,
       planned_cap_not_guaranteed_maximum_loss=True,source_model_certified=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
if __name__=="__main__":
    p=documentary();write_new(PUBLIC,json.dumps(p,indent=2).encode("utf-8"));print("SOURCE",digest(p))
