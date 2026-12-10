"""Apply the integrated ledger to existing source cases without causal relabeling."""
from datetime import date,datetime,time
from hashlib import sha256
import json
from fede_2026_opportunity_ledger_review import NY,MODELS
from fede_2026_ledger_contract_adapter import review_with_contract
from fede_2026_model_review_contract import review as direct_review
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_2026_source_case_ledger_review_2026-12-09.json"
INPUTS={
 "cases":"fede_2026_source_case_review_matrix_2026-12-08.json",
 "integration":"fede_2026_ledger_budget_integration_2026-12-09.json",
 "m2_annotation":"fede_2026_m2_ifvg_annotation_sequence_2026-12-09.json",
 "drawing":"fede_2026_target_drawing_reconciliation_2026-12-09.json",
 "m3_destination":"fede_2026_m3_destination_visual_reconciliation_2026-12-09.json",
 "archived_contract":"fede_2026_model_review_contract_2026-12-08.json"}
# Documentary statements, not events or evidence available at a market decision.
NOTES={
 "M1":{"source_offsets":["18:57-19:46"],"documentary_model_label":"M1",
  "additional_observation":"Two historical strict-close candidates; mutable short target drawing.",
  "missing":"Selected sweep/gap, first accepted trigger, prior session history and actual execution."},
 "M2":{"source_offsets":["17:00-17:18","17:35-18:24"],"documentary_model_label":"M2",
  "additional_observation":"Earlier M1 described as poor; IFVG label and drawing precede later visible body crossing.",
  "missing":"Earlier M1 disposition and actual execution, exact first accepted trigger and selected path."},
 "M3":{"source_offsets":["13:12-13:27","14:48-15:28","16:02-16:21"],"documentary_model_label":"M3",
  "additional_observation":"M1 and M3 illustrated on same date; retrospective 3m destination line matches local candidate.",
  "missing":"Earlier M1/M2 opportunity history, native 30s trigger, exact selection and actual execution."}}
REQUIRED=("opportunity_identity_and_state","full_model_history_through_cutoff",
 "session_execution_history","day_suitability","budget_plan",
 "prior_daily_execution_history_if_one_daily","reconciled_trigger_feed",
 "selected_conditions_and_target")

def review_case(model,case):
    if model not in MODELS:raise ValueError("Unknown model")
    if any(x["decision_time_assertion"] is not None for x in case["fields"].values()):
        raise ValueError("Unexpected adjudicated source case; explicit migration required")
    day=date.fromisoformat(case["date"])
    cut=datetime.combine(day,time.fromisoformat(case["cut"]),NY)
    # The cut is the previous comparator, never a source decision timestamp.
    inputs={"day":day,"session":"NY_AM","as_of":cut,"events":[],"coverage":[],
        "day_suitability":None,"budget_plan":None,"execution_reports":[],
        "prior_execution_coverage":None}
    result=review_with_contract(ledger_inputs=inputs,conditions={},
        trigger_seconds=case["seconds"],trigger_coverage=None)
    direct=direct_review(decision=cut,opportunities=dict.fromkeys(MODELS),
        trade_taken=None,day_suitable=None,conditions={},trigger_seconds=case["seconds"],coverage=None)
    if direct!=case["contract_result"]:
        raise ValueError("Archived direct contract result differs; investigate before migration")
    ledger=result["budget_review"]["ledger"]
    if result["status"]!="abstain_or_review" or result["contract_review"] is not None or any(v!="unresolved" for v in ledger["model_states"].values()):
        raise ValueError("Unexpected source case promotion")
    return {"case_date":case["date"],"comparator_cut_ny":case["cut"],
      "cut_kind":case["cut_kind"],"comparator_seconds":case["seconds"],
      "documentary_evidence":NOTES[model],
      "archived_field_status":{k:v["status"] for k,v in case["fields"].items()},
      "local_observation_clocks":{k:v["local_market_observation_available_by"] for k,v in case["fields"].items()},
      "documentary_evidence_used_as_ledger_event":False,
      "unresolved_evidence_requirements":dict.fromkeys(REQUIRED),
      "causal_inputs":{"events":[],"coverage":[],"day_suitability":None,
        "budget_plan":None,"execution_reports":[],"prior_execution_coverage":None,
        "trigger_coverage":None,"conditions":{}},
      "direct_contract_comparator":direct,"integrated_review":result,
      "source_decision_time":None,"source_selected_model_at_decision":None,
      "actual_trade":None,"execution_authorized":False}

def build():
    paths={k:ROOT/"reports"/n for k,n in INPUTS.items()}
    rs={k:json.loads(p.read_text(encoding="utf-8")) for k,p in paths.items()}
    assert rs["cases"]["decision_time_assertions"]==0
    assert rs["archived_contract"]["counts"]["abstain_or_review"]==2573
    assert rs["integration"]["execution_authorized"] is False
    assert rs["m2_annotation"]["summary"]["drawing_visible_before_body_beyond"]
    assert rs["m3_destination"]["source_destination_selected_at_decision"] is None
    assert rs["drawing"]["all_source_decision_time_assertions"] is None
    cases={m:review_case(m,rs["cases"]["cases"][m]) for m in MODELS}
    return {"source_id":"IzV6U0RjU7k","source_hashes":{p.name:sha256(p.read_bytes()).hexdigest() for p in paths.values()},
      "cases":cases,"reviewed_cases":len(cases),"ready_cases":0,
      "source_decision_time_assertions":0,"new_ledger_events":0,"new_coverage_assertions":0,
      "archived_cohort_unchanged":2573,"source_evidence_authenticated":False,
      "execution_authorized":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
