"""Join supplied position lifecycle to later session budget. No orders or reentry."""
from hashlib import sha256
from datetime import datetime
import json
from fede_2026_risk_position_review import reconcile
from fede_2026_bound_context_review import digest
from fede_2026_session_budget_review import review_budget
from fede_2026_position_management_review import utc
from fede_2026_opportunity_ledger_review import ident
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_2026_position_budget_lifecycle_2026-12-10.json"
REASONS=("tp","sl","break_even","manual","other")

def review(*,risk_inputs,ledger_inputs,binding,closure=None):
    r=reconcile(**risk_inputs); pos=risk_inputs["position"]
    ctx=r["pre_entry_review"]["context"]
    cut=utc(pos["as_of"]); ent=utc(pos["entry_fill"]["at"]); known=utc(pos["entry_fill"]["known_at"])
    if (ledger_inputs["day"].isoformat()!=ctx["day"] or ledger_inputs["session"]!=ctx["session"] or utc(ledger_inputs["as_of"])!=cut):
        raise ValueError("Later ledger must match position session and cutoff")
    b=review_budget(**ledger_inputs); l=b["ledger"]
    keys={"account_scope","context_sha256","risk_plan_sha256","trade_id","budget_sha256","known_at","evidence_ref"}
    if not isinstance(binding,dict) or set(binding)!=keys:raise ValueError("Exact lifecycle binding required")
    expected={"account_scope":ctx["account_scope"],"context_sha256":r["pre_entry_review"]["context_sha256"],
              "risk_plan_sha256":r["pre_entry_review"]["risk_plan_sha256"],"trade_id":r["trade_id"],"budget_sha256":digest(b)}
    if any(binding[k]!=v for k,v in expected.items()):raise ValueError("Lifecycle identity or budget mismatch")
    if utc(binding["known_at"])!=cut:raise ValueError("Binding must be at review cutoff")
    ref=ident(binding["evidence_ref"])
    blockers=list(r["blockers"])+list(b["blockers"])
    reports=[x for x in b["execution_reports"] if x["trade_id"]==r["trade_id"]]
    matched=False
    if reports:
        x=reports[0]
        matched=(x["opportunity_id"]==ctx["opportunity_id"] and x["event_at"]==ent.isoformat()
                 and utc(datetime.fromisoformat(x["known_at"]))>=known
                 and x["trade_id"] in b["matched_current_report_ids"])
        seq=l["event_history_by_id"].get(ctx["opportunity_id"],[])
        matched=matched and bool(seq) and seq[-1]["model"]==ctx["model"]
    if not matched:blockers.append("position_execution_not_reconciled_to_later_ledger")
    pre=risk_inputs["context_packet"]["ledger_inputs"]
    before=review_budget(**pre)
    # Earlier history must not disappear from the later snapshot.
    for oid,seq in before["ledger"]["event_history_by_id"].items():
        if l["event_history_by_id"].get(oid,[])[:len(seq)]!=seq:
            blockers.append("earlier_opportunity_history_not_preserved")
    if before["budget_mode"]!=b["budget_mode"]:blockers.append("budget_plan_changed_or_unresolved")
    if any(x not in b["execution_reports"] for x in before["execution_reports"]):
        blockers.append("earlier_execution_reports_not_preserved")
    # A later snapshot may extend coverage and disclose late evidence, but
    # must not silently rewrite what was declared known at the earlier cut.
    # Distinguish new retrospective knowledge from a claim of prior knowledge.
    pre_cut=utc(pre["as_of"])
    prior_history=before["ledger"]["event_history_by_id"]
    if any(x not in prior_history.get(oid,[]) and utc(datetime.fromisoformat(x["known_at"]))<=pre_cut
           for oid,seq in l["event_history_by_id"].items() for x in seq):
        blockers.append("new_opportunity_evidence_claimed_known_at_earlier_cut")
    if any(x not in before["execution_reports"] and utc(datetime.fromisoformat(x["known_at"]))<=pre_cut
           for x in b["execution_reports"]):
        blockers.append("new_execution_evidence_claimed_known_at_earlier_cut")
    if before["budget_plan_evidence"]!=b["budget_plan_evidence"]:
        blockers.append("earlier_budget_plan_evidence_not_preserved")
    earlier_day=before["ledger"]["day_suitability_evidence"]
    later_day=l["day_suitability_evidence"]
    if earlier_day!=later_day and (later_day is None or utc(datetime.fromisoformat(later_day["known_at"]))<=pre_cut):
        blockers.append("earlier_day_suitability_evidence_not_preserved")
    p=r["position_review"]; remain=p["reported_remaining_contracts"]; a=p["fill_accounting"]
    reason=None; evidence=None
    if closure is not None:
        if not isinstance(closure,dict) or set(closure)!={"reason","at","known_at","evidence_ref"}:raise ValueError("Invalid closure evidence")
        if remain or not pos["exit_fills"]:raise ValueError("Closure requires full supplied exit")
        at=utc(closure["at"]); k=utc(closure["known_at"]); last=pos["exit_fills"][-1]
        if closure["reason"] not in REASONS or at!=utc(last["at"]) or not utc(last["known_at"])<=k<=cut:
            raise ValueError("Closure chronology or reason mismatch")
        reason=closure["reason"]; evidence=ident(closure["evidence_ref"])
    if not remain and reason is None:blockers.append("full_exit_reason_unresolved")
    if remain:blockers.append("position_reported_open")
    # A supplied entry is positive execution evidence even if ledger linkage fails.
    # It can never restore the session slot through an exit or amendment.
    blockers.append("reported_entry_consumes_session_slot")
    return {"trade_id":r["trade_id"],"account_scope":ctx["account_scope"],"context_sha256":expected["context_sha256"],
       "later_budget_sha256":expected["budget_sha256"],"binding_evidence_ref":ref,
       "entry_reported":True,"ledger_execution_linked":matched,"later_ledger_budget":b["applicable_budget_status"],
       "session_slot_consumed_from_supplied_entry":True,"slot_released_by_exit":False,
       "reported_remaining_contracts":remain,"closed_net_usd":a["closed_net_usd"],
       "closed_net_usd_exact":a["exact_amounts"]["closed_net_usd"],"position_economics":r["position_economics"],
       "closure_reason_reported":reason,"closure_evidence_ref":evidence,"closure_reason_inferred_from_price":False,
       "stop_change_reported_acknowledged":p["stop_change_reported_acknowledged"],
       "blockers":list(dict.fromkeys(blockers)),"broker_execution_authenticated":False,
       "reentry_authorized":False,"execution_authorized":False,"trade_signal":False,"backtest_trade":False}

def build():
    names=("fede_2026_risk_position_review.py","fede_2026_position_management_review.py","fede_2026_session_budget_review.py",
           "reports/fede_2026_aug20_session_coexistence_2026-12-10.json","reports/fede_2026_position_management_review_2026-12-10.json")
    a=json.loads((ROOT/names[3]).read_text(encoding="utf-8-sig"));p=json.loads((ROOT/names[4]).read_text(encoding="utf-8-sig"))
    if a["source_assertions_added"] or p["actual_trades_inferred"] or any(v is not None for v in p["actual_event_inputs"].values()):
        raise ValueError("Expected unresolved source")
    return {"source_id":"IzV6U0RjU7k","input_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in names},
        "source_actual_lifecycle":None,"source_partial_schedule_confirmed":False,"source_scale_in_schedule_confirmed":False,
        "source_break_even_exact_rule_confirmed":False,"source_reentry_after_break_even_confirmed":False,
        "supported":"one supplied full MNQ entry, supplied exits and optional single stop amendment, later same-session cutoff and explicit linkage",
        "source_assertions_added":0,"execution_authorized":False,"signals":0,"backtest_trades":0}
if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
