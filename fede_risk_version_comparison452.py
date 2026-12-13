"""Version-separated risk feasibility, not a sizing rule or trading authorization."""
from pathlib import Path
from datetime import date,datetime,timedelta,time
from fractions import Fraction
from fede_2026_source_schedule import NY
from fede_2026_session_budget_review import review_budget
from fede_2026_opportunity_ledger_review import bounds
from fede_august_missed_opportunity451 import documentary as august
from fede_november_profile431 import documentary as november,review as nov_review
from fede_october_management411 import source as october
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_risk_version_comparison_section452_2026-12-12.json"
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def november_interval(q):
    # Reuse the existing review, including validation of every supplied field.
    r=nov_review(q)
    lo,hi=map(Fraction,r["band_cents_exact"])
    remaining=Fraction(r["remaining_cap_cents_exact"])
    lower=-(-lo.numerator//lo.denominator)
    upper=min(hi,remaining).__floor__()
    proposal_specific={"proposed_risk_outside_reported_band","proposed_risk_exceeds_remaining_daily_cap"}
    blockers=[v for v in r["blockers"] if v not in proposal_specific]
    feasible=lower<=upper
    return dict(review_sha256=r["review_sha256"],declared_band_cents_exact=[str(lo),str(hi)],
        remaining_cap_cents_exact=str(remaining),
        arithmetic_interval_cents=[lower,upper] if feasible else None,
        policy_blockers=blockers,reviewable_interval_cents=[lower,upper] if feasible and not blockers else None,
        proposed_risk_cents=q["proposed_risk_cents"],proposal_blockers=r["blockers"],
        no_risk_selected=True,closed_positions_only=True,source_equity_basis_confirmed=False,
        account_authenticated=False,**FLAGS)
def source():
    a=august();o=october();n=november()
    # The August percentage is rechecked explicitly in the archived original caption.
    from fede_august_missed_opportunity451 import CAP,SHA
    from hashlib import sha256
    from fede_ifvg_version_scope import cues,window
    raw=CAP.read_bytes()
    if sha256(raw).hexdigest()!=SHA or not all(t in window(cues(raw),1200,1240) for t in ("0.5","0.7%")):
        raise ValueError("August percentage source mismatch")
    return dict(august=dict(video_id=a["video_id"],caption_sha256=a["caption_sha256"],risk_span=[1200,1240],
        per_trade_percent=["0.5","0.7"],one_daily_or_one_each_session=True,universal_daily_cap_percent=None),
        october=dict(video_id=o["video_id"],caption_sha256=o["caption_sha256"],risk_spans=[[1240,1305],[1300,1368]],
            example_amounts_usd=o["example_amounts_usd"],universal_daily_limit=None,automatic_size_rule=None),
        november=dict(video_id=n["video_id"],caption_sha256=n["caption_sha256"],risk_span=[575,615],risk=n["risk"]),
        versions_interchangeable=False,manual_audio_adjudicated=False,source_model_certified=False,**FLAGS)
def scenario(mode):
    # Counterfactual application of August and November plans to identical declared
    # hypothetical histories; not actual trades or a historical replay.
    day=date(2026,11,24);start,_=bounds(day,"NY_AM");cut=start+timedelta(minutes=40 if mode=="after_window" else 30)
    if mode=="after_window":cut=start+timedelta(minutes=60)
    midnight=datetime.combine(day,time(0),NY)
    outcomes={"none":[],"loss50":[(-5000,"sl")],"loss70":[(-7000,"sl")],"win":[(4000,"tp")],
        "be":[(0,"be")],"be_with_cost":[(-150,"be")],"two_losses":[(-2000,"sl"),(-2000,"sl")],
        "unknown":[],"after_window":[]}
    trades=[];reports=[]
    for i,(net,kind) in enumerate(outcomes[mode]):
        a=start+timedelta(minutes=1+10*i);b=a+timedelta(minutes=8)
        trades.append(dict(trade_id=str(i),entry_at=a.isoformat(),closed_at=b.isoformat(),known_at=b.isoformat(),
            net_cents=net,exit_kind=kind,evidence_ref="synthetic closed position"))
        reports.append(dict(trade_id=str(i),opportunity_id=None,event_at=a,known_at=a,evidence_ref="synthetic reported execution"))
    coverage=None if mode=="unknown" else dict(start=midnight.isoformat(),end=cut.isoformat(),known_at=cut.isoformat(),evidence_ref="synthetic declared closed history")
    q=dict(day=day.isoformat(),cut=cut.isoformat(),equity_cents=1000000,equity_known_at=(start-timedelta(minutes=30)).isoformat(),
        coverage=coverage,trades=trades,proposed_risk_cents=5000)
    ledger_coverage=[dict(scope=m,start=start,end=cut,known_at=cut,evidence_ref="synthetic declared scope")
        for m in ("M1","M2","M3","execution") if not(mode=="unknown" and m=="execution")]
    a=review_budget(day=day,session="NY_AM",as_of=cut,events=[],coverage=ledger_coverage,
        day_suitability=dict(value=True,known_at=start,evidence_ref="synthetic"),
        budget_plan=dict(value="one_daily",known_at=start,evidence_ref="synthetic"),
        execution_reports=reports,prior_execution_coverage=None if mode=="unknown" else
        dict(start=midnight,end=start,known_at=start,evidence_ref="synthetic"))
    return dict(august=dict(budget_status=a["applicable_budget_status"],blockers=a["blockers"],
        review_sha256=digest(a),frequency_only=True),november=november_interval(q),
        hypothetical_closed_positions=len(trades),source_case=False)
def build():
    d=source();o=d["october"]["example_amounts_usd"]
    cases={m:scenario(m) for m in ("none","loss50","loss70","win","be","be_with_cost","two_losses","unknown","after_window")}
    return dict(section=452,source=d,synthetic_cases=cases,
        october_example_arithmetic=dict(declared_daily_example_usd=o["daily_loss"],
          implied_prior_loss_usd=o["daily_loss"]-o["second_trade"],second_trade_example_usd=o["second_trade"],
          base_usd=o["base"],top_usd=o["top"],percent_equivalence=None,universal_daily_cap=False),
        no_cross_version_policy_merge=True,source_model_certified=False,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"))
    print("CASES",[(k,v["august"]["budget_status"],v["november"]["arithmetic_interval_cents"],v["november"]["reviewable_interval_cents"]) for k,v in r["synthetic_cases"].items()],"SHA",digest(r),flush=True)
