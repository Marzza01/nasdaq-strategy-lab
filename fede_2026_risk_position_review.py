"""Exact declared MNQ risk review bound to the pre-entry opportunity context."""
from fractions import Fraction
from hashlib import sha256
import json
from fede_2026_bound_context_review import review as bound_review,digest
from fede_2026_position_management_review import review as position_review,utc
from fede_day17_19_execution_review import ticks,fill
from fede_b2026_execution_spec import exact_number
from fede_mnq_risk_arithmetic import planned_risk, filled_initial_risk
from fede_mnq_position_economics import project as project_economics
from fede_2026_opportunity_ledger_review import ident,bounds
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_2026_risk_position_review_2026-12-10.json"
FIELDS={"context_sha256","known_at","equity_usd","risk_percent","side","entry_reference","initial_stop",
        "contracts","entry_fee_per_contract","exit_fee_per_contract","entry_slippage_ticks","exit_slippage_ticks","evidence_ref"}

def money(v,name):
    x=exact_number(v,name)
    if x<0:raise ValueError("Negative "+name)
    return x

def count(v,name,minimum=0):
    if type(v) is not int or v<minimum:raise ValueError("Invalid "+name)
    return v

def review_plan(*,context_packet,plan):
    r=bound_review(**context_packet);ctx=r["context"]
    if ctx["instrument"]!="MNQ":raise ValueError("Only MNQ sizing supported")
    if not isinstance(plan,dict) or set(plan)!=FIELDS:raise ValueError("Exact risk plan fields required")
    if plan["context_sha256"]!=r["context_sha256"]:raise ValueError("Risk plan context mismatch")
    known=utc(plan["known_at"]);cut=utc(context_packet["context"]["as_of"])
    if known>cut:raise ValueError("Future risk plan")
    equity=money(plan["equity_usd"],"equity")
    pct=money(plan["risk_percent"],"risk percent")
    if equity<=0 or not Fraction(1,2)<=pct<=Fraction(7,10):raise ValueError("Positive equity and 0.5-0.7 percent required")
    side=plan["side"]
    if type(side) is not int or side not in (-1,1):raise ValueError("Invalid side")
    e,st=ticks(plan["entry_reference"]),ticks(plan["initial_stop"])
    distance=side*(e-st)
    if distance<=0:raise ValueError("Stop must be adverse to entry reference")
    n=count(plan["contracts"],"contracts",1)
    enfee=money(plan["entry_fee_per_contract"],"entry fee")
    exfee=money(plan["exit_fee_per_contract"],"exit fee")
    ens=count(plan["entry_slippage_ticks"],"entry slippage")
    exs=count(plan["exit_slippage_ticks"],"exit slippage")
    budget,_,_,unit,maximum=planned_risk(
        distance_ticks=distance,equity=equity,risk_percent=pct,
        entry_fee=enfee,exit_fee=exfee,entry_slippage_ticks=ens,exit_slippage_ticks=exs)
    total=n*unit
    blockers=list(r["blockers"])
    if r["status"]!="manual_case_review_ready":blockers.append("opportunity_review_not_ready")
    if n>maximum:blockers.append("planned_quantity_exceeds_budget")
    normalized={"context_sha256":r["context_sha256"],"known_at":known.isoformat(),
      "equity_usd":str(equity),"risk_percent":str(pct),"side":side,"entry_ticks":e,"initial_stop_ticks":st,
      "contracts":n,"entry_fee_per_contract":str(enfee),"exit_fee_per_contract":str(exfee),
      "entry_slippage_ticks":ens,"exit_slippage_ticks":exs,"evidence_ref":ident(plan["evidence_ref"])}
    return {"context":ctx,"context_sha256":r["context_sha256"],"budget_snapshot_sha256":r["budget_sha256"],
      "risk_plan":normalized,"risk_plan_sha256":digest(normalized),"risk_budget_usd_exact":str(budget),
      "planned_risk_per_contract_usd_exact":str(unit),"planned_total_risk_usd_exact":str(total),
      "maximum_whole_contracts":maximum,"unused_budget_usd_exact":str(budget-total),
      "planned_risk_within_cap":total<=budget,"blockers":list(dict.fromkeys(blockers)),
      "status":"manual_risk_review_ready" if not blockers else "abstain_or_review",
      "equity_authenticated":False,"cash_risk_reserved":False,"source_cost_policy_confirmed":False,
      "execution_authorized":False,"trade_signal":False,"backtest_trade":False,"live_order":False}

def reconcile(*,context_packet,plan,position,position_binding):
    """Compare supplied full entry and exits against original plan; never reserve/release budget."""
    r=review_plan(context_packet=context_packet,plan=plan)
    if not isinstance(position_binding,dict) or set(position_binding)!={"risk_plan_sha256","budget_snapshot_sha256","trade_id","known_at","evidence_ref"}:
        raise ValueError("Exact supplied position binding required")
    if position_binding["risk_plan_sha256"]!=r["risk_plan_sha256"] or position_binding["budget_snapshot_sha256"]!=r["budget_snapshot_sha256"]:
        raise ValueError("Position binding mismatch")
    cut=utc(position["as_of"]);ent,known,entry,n,entry_fee=fill(position["entry_fill"],cut)
    ent,known=utc(ent),utc(known)
    if not known<=utc(position_binding["known_at"])<=cut:raise ValueError("Position binding chronology invalid")
    context=context_packet["context"];start,end=bounds(context["day"],context["session"])
    pre=utc(context["as_of"])
    if not pre<=utc(position["order"]["requested_at"])<ent or not start<=ent<end:
        raise ValueError("Entry or request outside bound review chronology/session")
    q=r["risk_plan"];side=q["side"];stop=q["initial_stop_ticks"]
    if position["side"]!=side or ticks(position["plan"]["initial_stop"])!=stop or n!=q["contracts"]:
        raise ValueError("Supplied position differs from planned side/stop/quantity")
    observed=position_review(**position)
    accounting=observed["fill_accounting"]
    exact=accounting["exact_amounts"]
    economics=project_economics(side=side,entry_ticks=entry,
        remaining_contracts=observed["reported_remaining_contracts"],
        closed_net=Fraction(exact["closed_net_usd"]),
        unallocated_entry_fee=Fraction(exact["unallocated_entry_fee_usd"]),
        reported_stop_ticks=observed["open_position_stop_reference_ticks"],
        exit_fee_per_contract=Fraction(q["exit_fee_per_contract"]),
        exit_slippage_ticks=q["exit_slippage_ticks"])
    budget=Fraction(r["risk_budget_usd_exact"])
    # Actual entry price and paid entry fee replace their estimates; no double
    # counting of entry slippage. Exit fee/slippage remain declared estimates.
    initial=filled_initial_risk(distance_ticks=side*(entry-stop),contracts=n,
        paid_entry_fee=entry_fee,exit_fee=Fraction(q["exit_fee_per_contract"]),
        exit_slippage_ticks=q["exit_slippage_ticks"])
    blockers=list(r["blockers"])
    if initial>budget:blockers.append("reported_entry_implied_risk_exceeds_original_budget")
    return {"pre_entry_review":r,"position_review":observed,"position_economics":economics,"trade_id":ident(position_binding["trade_id"]),
      "position_binding_evidence":ident(position_binding["evidence_ref"]),
      "position_binding_known_at":utc(position_binding["known_at"]).isoformat(),
      "entry_implied_initial_risk_usd_exact":str(initial),
      "entry_implied_risk_within_original_cap":initial<=budget,
      "entry_adverse_slippage_ticks":side*(entry-q["entry_ticks"]),
      "initial_risk_not_realized_loss":True,"remaining_account_risk_budget_usd":None,
      "blockers":blockers,"status":"supplied_position_review_only","broker_protection_authenticated":False,
      "execution_authorized":False,"trade_signal":False,"backtest_trade":False,"live_order":False}

def build():
    names=("fede_2026_bound_context_review.py","fede_2026_position_management_review.py","fede_b2026_execution_spec.py",
        "FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md","reports/fede_2026_bound_context_review_2026-12-09.json")
    return {"input_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in names},
       "source_risk_percent_range":["0.5","0.7"],"source_risk_passage":"20:05-20:30",
       "whole_contract_floor":True,"risk_range_applies_to_declared_plan_not_rounding_floor":True,
       "account_trade_count_budget_separate":True,"source_cost_policy_confirmed":False,
       "actual_entry_replaces_estimates":True,"real_account_data_accessed":False,
       "limits":["MNQ only, one full entry","declared equity and costs; no authentication or reservation",
         "initial risk estimate, not maximum realized loss","no daily cash-loss cap inferred","no broker margin check"],
       "source_assertions_added":0,"execution_authorized":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
