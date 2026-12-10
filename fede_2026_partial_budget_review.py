"""Identity-bound retrospective partial-fill lifecycle; no operational ledger writes."""
from datetime import datetime
from fractions import Fraction
from fede_2026_risk_position_review import review_plan
from fede_2026_session_budget_review import review_budget
from fede_2026_bound_context_review import digest
from fede_2026_opportunity_ledger_review import clock,ident,bounds
from fede_partial_entry_review import review as review_fills
from fede_day17_19_execution_review import ticks

def decimal_text(x):
    # Exact finite decimal, without a Decimal context rounding a budget.
    x=Fraction(x);n=abs(x.numerator);d=x.denominator;k=0
    while d!=1:
        if d%2==0:d//=2
        elif d%5==0:d//=5
        else:raise ValueError("Nonterminating budget")
        k+=1
    scaled=n*10**k//x.denominator
    s=str(scaled).zfill(k+1)
    return ("-" if x<0 else "")+(s[:-k]+"."+s[-k:] if k else s)

def prepare(*,context_packet,plan,order,events,as_of,trade_id,order_id):
    r=review_plan(context_packet=context_packet,plan=plan);ctx=r["context"];q=r["risk_plan"]
    cut=clock(as_of);pre=clock(context_packet["context"]["as_of"])
    start,end=bounds(context_packet["context"]["day"],ctx["session"])
    req=clock(order["requested_at"])
    if not start<=pre<=req<end or not req<=cut<=end:raise ValueError("Order or cutoff outside bound session chronology")
    if order["contracts"]!=q["contracts"]:raise ValueError("Order quantity differs from plan")
    a=review_fills(as_of=cut,side=q["side"],order=order,events=events,
        risk=dict(initial_stop=plan["initial_stop"],budget_usd=decimal_text(r["risk_budget_usd_exact"]),
            estimated_exit_fee_per_contract=plan["exit_fee_per_contract"],estimated_exit_slippage_ticks=q["exit_slippage_ticks"],
            known_at=clock(plan["known_at"]),evidence_ref=q["evidence_ref"]))
    p=a["payload"]
    entries=[x for x in p["events"] if x["kind"]=="entry"]
    if any(not start<=datetime.fromisoformat(x["at"])<end for x in entries):raise ValueError("Entry outside bound session")
    order_ref=dict(order_id=ident(order_id),type=order["type"],requested_at=req.isoformat(),
        limit_ticks=None if order["limit_price"] is None else ticks(order["limit_price"]),
        contracts=order["contracts"],evidence_ref=ident(order["evidence_ref"]))
    identity=dict(account_scope=ctx["account_scope"],context_sha256=r["context_sha256"],
        risk_plan_sha256=r["risk_plan_sha256"],pre_budget_sha256=r["budget_snapshot_sha256"],
        trade_id=ident(trade_id),order=order_ref,fill_snapshot_sha256=a["payload_sha256"])
    return dict(identity=identity,identity_sha256=digest(identity),pre_entry_review=r,fill_review=a)

def review(*,position_inputs,ledger_inputs,binding):
    prepared=prepare(**position_inputs);r=prepared["pre_entry_review"];ctx=r["context"];p=prepared["fill_review"]["payload"]
    cut=clock(position_inputs["as_of"])
    if (ledger_inputs["day"].isoformat()!=ctx["day"] or ledger_inputs["session"]!=ctx["session"] or clock(ledger_inputs["as_of"])!=cut):
        raise ValueError("Later ledger context mismatch")
    b=review_budget(**ledger_inputs);bh=digest(b)
    if set(binding)!={"position_sha256","later_budget_sha256","known_at","evidence_ref"} or binding["position_sha256"]!=prepared["identity_sha256"] or binding["later_budget_sha256"]!=bh:
        raise ValueError("Lifecycle binding mismatch")
    if clock(binding["known_at"])!=cut:raise ValueError("Binding must be at review cutoff")
    ref=ident(binding["evidence_ref"])
    blockers=list(r["blockers"])+list(b["blockers"])
    before=review_budget(**position_inputs["context_packet"]["ledger_inputs"])
    history=b["ledger"]["event_history_by_id"]
    for oid,seq in before["ledger"]["event_history_by_id"].items():
        if history.get(oid,[])[:len(seq)]!=seq:blockers.append("earlier_opportunity_history_not_preserved")
    if any(x not in b["execution_reports"] for x in before["execution_reports"]):blockers.append("earlier_execution_reports_not_preserved")
    if before["budget_mode"]!=b["budget_mode"] or before["budget_plan_evidence"]!=b["budget_plan_evidence"]:
        blockers.append("budget_plan_changed_or_unresolved")
    if before["prior_coverage_evidence"] is not None and before["prior_coverage_evidence"]!=b["prior_coverage_evidence"]:
        blockers.append("earlier_prior_coverage_not_preserved")
    if before["ledger"]["day_suitability_evidence"]!=b["ledger"]["day_suitability_evidence"]:
        blockers.append("day_suitability_changed_or_unresolved")
    entries=[x for x in p["events"] if x["kind"]=="entry"];first=entries[0] if entries else None
    tid=prepared["identity"]["trade_id"];seq=history.get(ctx["opportunity_id"],[])
    reports=[x for x in b["execution_reports"] if x["trade_id"]==tid]
    matched=False
    if first and len(reports)==1 and seq:
        x=reports[0];last=seq[-1]
        matched=(x["opportunity_id"]==ctx["opportunity_id"] and x["event_at"]==first["at"]
            and datetime.fromisoformat(x["known_at"])>=datetime.fromisoformat(first["known_at"])
            and tid in b["matched_current_report_ids"] and last["model"]==ctx["model"]
            and last["state"]=="taken" and datetime.fromisoformat(last["known_at"])>=datetime.fromisoformat(first["known_at"]))
    if first:
        blockers.append("reported_entry_consumes_session_slot")
        if not matched:blockers.append("partial_entry_not_reconciled_to_later_ledger")
    else:
        blockers.append("no_supplied_entry")
        if reports:blockers.append("trade_report_without_supplied_entry")
    if not p["cumulative_entry_risk_within_declared_budget"]:blockers.append("cumulative_entry_risk_exceeds_original_budget")
    if not p["peak_open_risk_within_declared_budget"]:blockers.append("peak_open_risk_exceeds_original_budget")
    if p["remaining_contracts"]:blockers.append("position_reported_open")
    if p["unfilled_order_quantity"]:blockers.append("order_remainder_unresolved")
    return dict(prepared=prepared,later_budget_sha256=bh,binding_evidence_ref=ref,
        ledger_execution_linked=matched,later_ledger_budget=b["applicable_budget_status"],
        supplied_entry_fill_count=len(entries),first_supplied_entry_at=first["at"] if first else None,
        session_slot_consumed_from_supplied_entry=True if first else None,slot_released_by_exit=False,
        ledger_reports_created=0,actual_trade_count=None,remaining_account_risk_budget_usd=None,
        blockers=list(dict.fromkeys(blockers)),status="supplied_partial_position_review_only",
        broker_fills_authenticated=False,source_partial_policy_confirmed=False,
        reentry_authorized=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
