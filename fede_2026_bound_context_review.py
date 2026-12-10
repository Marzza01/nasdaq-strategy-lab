"""Identity-bound manual review around the existing ledger/budget contract.

Reviewer-supplied bindings, not source authentication, execution or risk reservation.
"""
import json
from hashlib import sha256
from datetime import date,datetime,time
from fede_2026_opportunity_ledger_review import clock,ident,bounds,NY
from fede_2026_session_budget_review import review_budget
from fede_2026_model_review_contract import MODELS,SHARED,SPECIFIC,STATES
from fede_2026_ledger_contract_adapter import review_with_contract
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_2026_bound_context_review_2026-12-09.json"
CONTEXT_KEYS={"account_scope","instrument","feed_id","day","session","as_of","model","opportunity_id","trigger_seconds"}
FLAGS=("execution_authorized","trade_signal","backtest_trade","live_order")

def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def context_identity(context):
    if not isinstance(context,dict) or set(context)!=CONTEXT_KEYS:raise ValueError("Exact context fields required")
    day=context["day"];session=context["session"];cut=clock(context["as_of"])
    start,end=bounds(day,session)
    if not start<=cut<=end:raise ValueError("Context cutoff outside session")
    model=context["model"]
    if model not in MODELS:raise ValueError("Unknown model")
    sec=context["trigger_seconds"]
    if type(sec) is not int or sec<=0:raise ValueError("Positive trigger duration required")
    result={k:ident(context[k]) for k in ("account_scope","instrument","feed_id","opportunity_id")}
    result.update(day=day.isoformat(),session=session,as_of=cut.isoformat(),model=model,trigger_seconds=sec,
                  day_grouping="NY_civil_date_engineering_convention")
    return result,digest(result)

def budget_binding(*,context,ledger_inputs,known_at,evidence_ref,all_account_instruments):
    """Prepare an explicit reviewer assertion; no coverage inferred by this helper."""
    ctx,h=context_identity(context)
    if type(all_account_instruments) is not bool:raise ValueError("Explicit scope assertion required")
    _check_ledger_context(ctx,ledger_inputs)
    return {"context_sha256":h,"budget_sha256":digest(review_budget(**ledger_inputs)),
      "known_at":clock(known_at),"evidence_ref":ident(evidence_ref),
      "all_account_instruments":all_account_instruments}

def _check_ledger_context(ctx,q):
    if q["day"].isoformat()!=ctx["day"] or q["session"]!=ctx["session"] or clock(q["as_of"]).isoformat()!=ctx["as_of"]:
        raise ValueError("Ledger day/session/cutoff differs from context")

def review(*,context,ledger_inputs,budget_scope=None,conditions=None,trigger_coverage=None):
    ctx,h=context_identity(context)
    _check_ledger_context(ctx,ledger_inputs)
    cut=clock(context["as_of"]);budget=review_budget(**ledger_inputs);bh=digest(budget)
    blockers=list(budget["blockers"]);ledger=budget["ledger"]
    result={"context":ctx,"context_sha256":h,"budget_sha256":bh,"budget_review":budget,
      "budget_scope_evidence":None,"condition_evidence":{},"trigger_coverage_evidence":None,
      "bound_opportunity":None,"contract_review":None,"candidate_for_manual_review":None,
      "status":"abstain_or_review","blockers":blockers,"source_evidence_authenticated":False,
      "account_coverage_authenticated":False,"source_trading_date_verified":False,
      **dict.fromkeys(FLAGS,False)}
    if budget_scope is None:blockers.append("account_budget_scope_unresolved")
    else:
        keys={"context_sha256","budget_sha256","known_at","evidence_ref","all_account_instruments"}
        if not isinstance(budget_scope,dict) or set(budget_scope)!=keys:raise ValueError("Exact budget scope fields required")
        known=clock(budget_scope["known_at"])
        if known>cut:blockers.append("account_budget_scope_future")
        elif budget_scope["context_sha256"]!=h or budget_scope["budget_sha256"]!=bh:
            blockers.append("account_budget_binding_mismatch")
        else:
            if type(budget_scope["all_account_instruments"]) is not bool:raise ValueError("Explicit account scope boolean required")
            result["budget_scope_evidence"]={**budget_scope,"known_at":known.isoformat(),"evidence_ref":ident(budget_scope["evidence_ref"])}
            if not budget_scope["all_account_instruments"]:blockers.append("account_budget_scope_incomplete")
            # The bound snapshot includes coverage and other evidence known up to
            # the cutoff. A binding cannot claim it was known before those facts.
            times=[x["known_at"] for seq in ledger["event_history_by_id"].values() for x in seq]
            times.extend(x["known_at"] for x in ledger["coverage_assertions"])
            times.extend(x["known_at"] for x in budget["execution_reports"])
            for item in (ledger["day_suitability_evidence"],budget["budget_plan_evidence"],budget["prior_coverage_evidence"]):
                if item is not None:times.append(item["known_at"])
            if any(datetime.fromisoformat(t)>known for t in times):blockers.append("account_budget_binding_precedes_evidence")
    model=ctx["model"];oid=ctx["opportunity_id"]
    history=ledger["event_history_by_id"].get(oid,[])
    if not history:blockers.append("bound_opportunity_missing")
    elif history[-1]["model"]!=model:blockers.append("bound_opportunity_model_mismatch")
    elif history[-1]["state"]!="available":blockers.append("bound_opportunity_not_available")
    else:
        result["bound_opportunity"]={"opportunity_id":oid,**history[-1]}
    if conditions is None:conditions={}
    fields=SHARED+SPECIFIC[model]
    if not isinstance(conditions,dict) or set(conditions)-set(fields):raise ValueError("Unknown bound condition")
    def unwrap(item,name,allowed):
        if item is None:return None
        if not isinstance(item,dict) or set(item)!={"context_sha256","value","available_at","evidence_ref"}:
            raise ValueError("Exact context-bound evidence fields required")
        known=clock(item["available_at"])
        if known>cut:
            blockers.append(name+"_future");return None
        if item["context_sha256"]!=h:
            blockers.append(name+"_context_mismatch");return None
        if item["value"] not in allowed:raise ValueError("Invalid bound evidence value")
        return {"value":item["value"],"available_at":known,"evidence_ref":ident(item["evidence_ref"])}
    assertions={f:unwrap(conditions.get(f),"condition:"+f,STATES) for f in fields}
    def serialize(x):return None if x is None else {**x,"available_at":x["available_at"].isoformat()}
    result["condition_evidence"]={f:serialize(x) for f,x in assertions.items()}
    trigger=unwrap(trigger_coverage,"trigger_coverage",("complete_reconciled","complete_unreconciled","incomplete","unavailable"))
    result["trigger_coverage_evidence"]=serialize(trigger)
    if blockers:return result
    r=review_with_contract(ledger_inputs=ledger_inputs,conditions={model:assertions},
      trigger_seconds=ctx["trigger_seconds"],trigger_coverage=trigger)
    if digest(r["budget_review"])!=bh or any(r.get(k) is not False for k in FLAGS):
        raise ValueError("Underlying review context changed or authorized execution")
    result["contract_review"]=r["contract_review"]
    blockers.extend(r["blockers"])
    if r["status"]=="manual_case_review_ready" and not blockers:
        if r["candidate_for_manual_review"]!=model:raise ValueError("Contract selected another model")
        result["candidate_for_manual_review"]={"model":model,"opportunity_id":oid}
        result["status"]="manual_case_review_ready"
    return result

def build():
    names=("fede_2026_ledger_contract_adapter.py","fede_2026_session_budget_review.py",
      "fede_2026_legacy_schema_review.py","reports/fede_2026_source_case_review_matrix_2026-12-08.json")
    cases=json.loads((ROOT/names[-1]).read_text(encoding="utf-8"))
    assert cases["decision_time_assertions"]==0
    # Documentary case labels are not genuine opportunity identities. Explicitly
    # name the comparator scope and leave every causal input absent.
    reviews={}
    for m in MODELS:
        case=cases["cases"][m];day=date.fromisoformat(case["date"])
        cut=datetime.combine(day,time.fromisoformat(case["cut"]),NY)
        q=dict(day=day,session="NY_AM",as_of=cut,events=[],coverage=[])
        ctx=dict(account_scope="documentary_unknown_account",instrument="unverified_source_instrument",
          feed_id="unreconciled_comparator",day=day,session="NY_AM",as_of=cut,model=m,
          opportunity_id="documentary_comparator_"+m,trigger_seconds=case["seconds"])
        r=review(context=ctx,ledger_inputs=q)
        assert r["status"]=="abstain_or_review" and r["bound_opportunity"] is None
        reviews[m]=r
    return {"input_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in names},
      "context_fields":sorted(CONTEXT_KEYS),"reviewer_binding_not_authentication":True,
      "source_cases":reviews,"ready_cases":0,"source_assertions_added":0,
      "archived_cohort_unchanged":2573,"legacy_guard_enabled":False,
      "execution_authorized":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
