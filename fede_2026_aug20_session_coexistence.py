"""Source coexistence review: actual unknowns separate from synthetic gate controls."""
from datetime import date,datetime,timedelta
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_source_schedule import NY
from fede_2026_aug20_short_m3_chronology import PUBLIC as PARENT
from fede_2026_ledger_contract_adapter import review_with_contract
from fede_2026_model_review_contract import SHARED,SPECIFIC
from fede_2026_scenario_precedence import review_2026_session_opportunities

PUBLIC=ROOT/"reports/fede_2026_aug20_session_coexistence_2026-12-10.json"
DAY=date(2026,8,20)
START=datetime(2026,8,20,9,30,tzinfo=NY)
CUT=START+timedelta(minutes=25)
REF="synthetic_control_not_source_evidence"
STATES=("unresolved","rejected","missed","taken","invalidated","available")

def claim(value,when):
    return dict(value=value,known_at=when,evidence_ref=REF)

def assertion(value):
    return dict(value=value,available_at=CUT,evidence_ref=REF)

def synthetic(model,state,data_state):
    if model not in ("M1","M2") or state not in STATES or data_state not in ("unavailable","complete_reconciled"):
        raise ValueError("Invalid synthetic case")
    events=[]
    def add(oid,m,s,minute,known=None):
        t=START+timedelta(minutes=minute)
        events.append(dict(opportunity_id=oid,model=m,state=s,event_at=t,known_at=t if known is None else known,evidence_ref=REF))
    add("prior",model,"observed",10)
    if state=="rejected":add("prior",model,"rejected",11)
    elif state!="unresolved":
        add("prior",model,"available",11)
        if state!="available":add("prior",model,state,12)
    add("later","M3","observed",24)
    add("later","M3","available",25)
    coverage=[dict(scope=m,start=START,end=CUT,known_at=CUT,evidence_ref=REF) for m in ("M1","M2","M3","execution")]
    inputs=dict(day=DAY,session="NY_AM",as_of=CUT,events=events,coverage=coverage,
                budget_plan=claim("one_each_session",START),day_suitability=claim(True,START))
    result=review_with_contract(ledger_inputs=inputs,conditions={"M3":{k:assertion("confirmed") for k in SHARED+SPECIFIC["M3"]}},
                                 trigger_seconds=30,trigger_coverage=assertion(data_state))
    b=result["budget_review"]; l=b["ledger"]
    p=review_2026_session_opportunities(m1=l["model_states"]["M1"],m2=l["model_states"]["M2"],m3=l["model_states"]["M3"],
                                     trade_already_taken=l["trade_already_taken"],day_conditions_good=l["day_conditions_good"])
    return dict(prior_hypothetical_model=model,prior_hypothetical_state=state,trigger_data_hypothesis=data_state,
                synthetic=True,model_states=l["model_states"],budget=b["applicable_budget_status"],
                session_taken=b["session_trade_taken"],precedence_review_candidate=p["selected_scenario_for_manual_review"],
                strict_m3_fallback=p["m3_no_entry_fallback_satisfied"],missed_m3_requires_adjudication=p["m3_after_missed_requires_adjudication"],
                contract_invoked=result["contract_review"] is not None,manual_review_ready=result["status"]=="manual_case_review_ready",
                candidate_for_manual_review=result["candidate_for_manual_review"],blockers=result["blockers"],execution_authorized=False)

def build():
    raw=PARENT.read_bytes(); p=json.loads(raw.decode("utf-8-sig"))
    if p["source_id"]!="IzV6U0RjU7k" or p["source_assertions_added"] or p["source_prior_opportunity_certified"] or p["execution_authorized"]:
        raise ValueError("Expected unresolved source chronology")
    identities={}
    for sym in ("NQ","MNQ"):
        v=p["symbols"][sym]
        if len(v["gap_candidates"])!=1:raise ValueError("Unexpected candidate count")
        g=v["gap_candidates"][0];t=v["retrospective_thresholds"]
        if g["strict_close_observed"]!="09:41" or len(g["queue_record_ids"])!=1 or t["m3_context_cut"]!="09:55" or t["native_m3_trigger_available"]:
            raise ValueError("Unexpected chronology")
        identities[sym]=g["queue_record_ids"][0]
    actual=review_with_contract(ledger_inputs=dict(day=DAY,session="NY_AM",as_of=CUT,events=[],coverage=[]),
                                conditions={},trigger_seconds=30,trigger_coverage=None)
    b=actual["budget_review"]; l=b["ledger"]
    actual_summary=dict(prior_comparator_ids=identities,source_model=None,source_execution=None,
                        model_states=l["model_states"],covered_scopes=l["covered_scopes"],budget=b["applicable_budget_status"],
                        session_taken=b["session_trade_taken"],native_m3_data_available=False,
                        contract_invoked=actual["contract_review"] is not None,blockers=actual["blockers"],
                        candidate_for_manual_review=actual["candidate_for_manual_review"],execution_authorized=False)
    rows=[synthetic(m,s,d) for m in ("M1","M2") for s in STATES for d in ("unavailable","complete_reconciled")]
    return dict(source_id="IzV6U0RjU7k",parent_sha256=sha256(raw).hexdigest(),
                caption_sha256_reviewed="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e",
                caption_windows_seconds=[[710,735],[801,809],[965,995],[1211,1232]],
                actual_source_review=actual_summary,synthetic_controls=rows,
                source_assertions_added=0,execution_authorized=False,signals=0,backtest_trades=0,
                scope="Actual source claims stay empty. Synthetic controls vary alternative earlier model identity, state and native data; never a historical trade or source-confirmed missed-entry rule.")

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
