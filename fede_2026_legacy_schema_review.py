"""Read-only v14 compatibility review. No migration, causal assertions or executions."""
import importlib.util,sys,json
from functools import lru_cache
from decimal import Decimal, InvalidOperation
from datetime import date,datetime,timezone
from hashlib import sha256
from pathlib import Path
from fede_2026_source_schedule import review_source_schedule
from fede_2026_model_review_contract import MODELS,SHARED,SPECIFIC
from fede_2026_asia_pm_candidates import ROOT

DOCS=ROOT/"Fede/Research_Package_v14/Docs Modelo de Fede"
PUBLIC=ROOT/"reports/fede_2026_legacy_schema_review_2026-12-09.json"
LEGACY=DOCS/"fede_2026_model_adjudication.py"
TEMPLATE=DOCS/"fede_2026_model_adjudication_template.json"
WINDOWS={"NY_AM":"ny_am_0930_1100","ASIA":"asia_pm_2000_2130"}
ROOT_SESSIONS={"NY_AM":"NY_AM","ASIA":"ASIA_PM"}

@lru_cache(maxsize=1)
def legacy_validator():
    name="_fede_v14_readonly_adjudication_validator"
    spec=importlib.util.spec_from_file_location(name,LEGACY)
    module=importlib.util.module_from_spec(spec)
    # Dataclass decorator needs the defining module during import.
    sys.modules[name]=module
    try:spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name,None);raise
    return module

def digest(record):
    return sha256(json.dumps(record,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("utf-8")).hexdigest()

def clock(v):
    if isinstance(v,str):
        try:v=datetime.fromisoformat(v.replace("Z","+00:00"))
        except ValueError:return None
    if not isinstance(v,datetime) or v.utcoffset() is None:return None
    return v.astimezone(timezone.utc)

def session_review(label,entry):
    expected=WINDOWS.get(label) if isinstance(label,str) else None
    schedule=review_source_schedule(entry) if entry is not None else None
    if expected is None:status="unknown_legacy_session"
    elif schedule is None:status="entry_clock_unresolved"
    elif label=="ASIA" and schedule["legacy_morning_asia_interval"]:status="legacy_morning_asia_excluded"
    elif schedule["phase"]!="operating_window":status="outside_source_operating_window"
    elif schedule["source_window"]!=expected:status="declared_session_conflicts_with_clock"
    else:status="clock_compatible_only"
    return {"legacy_session":label,"status":status,
      "source_clock":schedule,"compatible_root_session":ROOT_SESSIONS[label] if status=="clock_compatible_only" else None,
      "ny_civil_date":schedule["ny_calendar_date"] if schedule else None,
      "trading_date_authenticated":False,"session_identity_migrated":False}

def review_adjudication(*,record,as_of,record_known_at=None):
    cut=clock(as_of)
    if cut is None:raise ValueError("Aware review cutoff required")
    if record_known_at is not None and clock(record_known_at) is None:raise ValueError("Aware record availability required")
    known=clock(record_known_at)
    if not isinstance(record,dict):raise ValueError("Legacy JSON object required")
    h=digest(record)
    errors=legacy_validator().validate_adjudication(record)
    def field(section,key):
        obj=record.get(section)
        return obj.get(key) if isinstance(obj,dict) else None
    entry=clock(field("entry","timestamp"))
    timing=session_review(record.get("session"),entry)
    blockers=[]
    if errors:blockers.append("legacy_schema_invalid")
    if record.get("decision")!="CONFIRMED":blockers.append("legacy_not_confirmed")
    if timing["status"]!="clock_compatible_only":blockers.append(timing["status"])
    if entry is not None and entry>cut:blockers.append("entry_after_review_cutoff")
    chart=clock(field("chart_evidence","captured_at"))
    if chart is not None:
        if entry is not None and chart>entry:blockers.append("chart_captured_after_claimed_entry")
        if chart>cut:blockers.append("chart_captured_after_review_cutoff")
    if known is None:blockers.append("record_availability_unresolved")
    else:
        if known>cut:blockers.append("record_available_after_review_cutoff")
        if entry is not None and known>entry:blockers.append("record_available_after_claimed_entry")
        if chart is not None and known<chart:blockers.append("record_availability_precedes_chart_capture")
    # Neither an event timestamp nor a record-level availability clock proves
    # that its individual semantic assertions were known when the entry arose.
    blockers.extend(("per_condition_availability_missing",
      "source_selected_gap_and_trigger_policy_unresolved",
      "trigger_feed_coverage_missing","path_clarity_identity_missing",
      "chronological_opportunity_history_missing","day_suitability_missing",
      "declared_budget_plan_and_execution_coverage_missing"))
    return {"legacy_record_sha256":h,"legacy_event_id":record.get("event_id"),
      "legacy_model":record.get("model"),"legacy_decision":record.get("decision"),
      "legacy_schema_errors":errors,"legacy_schema_complete":not errors,
      "legacy_confirmed_shape":not errors and record.get("decision")=="CONFIRMED",
      "review_cutoff":cut.isoformat(),"record_known_at":known.isoformat() if known else None,
      "claimed_entry_at":entry.isoformat() if entry else None,
      "clock_review":timing,"blockers":blockers,
      "root_conditions":{m:dict.fromkeys(SHARED+SPECIFIC[m]) for m in MODELS},
      "root_opportunities":dict.fromkeys(MODELS),"root_trigger_coverage":None,
      "root_day_suitability":None,"root_budget_plan":None,"root_execution_reports":[],
      "root_execution_coverage":None,"actual_trade_count":None,
      "negative_evidence_inferred":False,"source_assertions_promoted":0,
      "status":"abstain_or_review","execution_authorized":False,
      "trade_signal":False,"backtest_trade":False,"live_order":False}

def review_reservation(*,row,as_of):
    """Legacy guard row is a request/reservation, not broker-confirmed execution."""
    cut=clock(as_of)
    if cut is None:raise ValueError("Aware review cutoff required")
    keys={"trading_date","session","trade_id","risk_fraction","outcome","entry_timestamp"}
    if not isinstance(row,dict) or set(row)!=keys:raise ValueError("Exact legacy reservation fields required")
    h=digest(row)
    entry=clock(row["entry_timestamp"])
    timing=session_review(row["session"],entry)
    blockers=[]
    if timing["status"]!="clock_compatible_only":blockers.append(timing["status"])
    try:day=date.fromisoformat(row["trading_date"])
    except (TypeError,ValueError):day=None
    if day is None:blockers.append("legacy_date_invalid")
    elif timing["ny_civil_date"] is not None and day.isoformat()!=timing["ny_civil_date"]:
        blockers.append("legacy_date_conflicts_with_ny_civil_date")
    if entry is not None and entry>cut:blockers.append("reservation_timestamp_after_cutoff")
    if not isinstance(row["trade_id"],str) or not row["trade_id"].strip():blockers.append("legacy_trade_id_invalid")
    if row["outcome"] not in (None,"TP","SL"):blockers.append("legacy_outcome_invalid")
    try:
        risk=Decimal(str(row["risk_fraction"]))
        if not risk.is_finite() or not Decimal("0.005")<=risk<=Decimal("0.007"):
            raise ValueError("risk outside source range")
    except (InvalidOperation,ValueError):
        blockers.append("legacy_risk_fraction_invalid")
    blockers.extend(("reservation_is_not_authenticated_execution","reservation_availability_unresolved",
      "outcome_time_unavailable","budget_mode_and_cross_session_history_unresolved"))
    return {"legacy_row_sha256":h,"legacy_trade_id":row["trade_id"],
      "legacy_date":row["trading_date"],"legacy_reported_outcome":row["outcome"],
      "clock_review":timing,"review_cutoff":cut.isoformat(),"blockers":blockers,
      "root_execution_reports":[],"root_execution_coverage":None,
      "root_budget_consumed":None,"actual_trade_count":None,
      "status":"abstain_or_review","legacy_row_migrated":False,
      "execution_authorized":False,"trade_signal":False,"backtest_trade":False,"live_order":False}

def build():
    from csv import DictReader
    paths=[LEGACY,TEMPLATE,DOCS/"fede_2026_risk_guard.py",DOCS/"fede_2026_strategy_guard.py",
       ROOT/"fede_2026_source_schedule.py",ROOT/"fede_2026_model_review_contract.py",
       ROOT/"fede_2026_session_budget_review.py",
       ROOT/"reports/fede_2026_session_migration_audit_2026-12-08.json"]
    old=json.loads(paths[-1].read_text(encoding="utf-8"))
    tables=[]
    for item,field in zip(old["tables"],("window","candidate_window","window"),strict=True):
        path=ROOT/item["path"];h=sha256(path.read_bytes()).hexdigest()
        if h!=item["sha256"]:raise ValueError("Historical table changed; new review required")
        with path.open(encoding="utf-8-sig",newline="") as f:rows=list(DictReader(f))
        counts={k:sum(r[field]==k for r in rows) for k in ("asia_0800_0930","ny_am_0930_1100")}
        if len(rows)!=item["rows"] or counts["asia_0800_0930"]!=item["legacy_am_asia_rows"] or counts["ny_am_0930_1100"]!=item["ny_am_rows"]:
            raise ValueError("Historical table counts changed")
        tables.append({"path":item["path"],"sha256":h,"rows":len(rows),
          "morning_asia_excluded":counts["asia_0800_0930"],"ny_label_only":counts["ny_am_0930_1100"],
          "converted_rows":0,"evening_rows_inferred":0})
    template=review_adjudication(record=json.loads(TEMPLATE.read_text(encoding="utf-8")),
      as_of=datetime(2026,12,9,23,59,tzinfo=timezone.utc))
    return {"source_hashes":{p.relative_to(ROOT).as_posix():sha256(p.read_bytes()).hexdigest() for p in paths},
      "historical_tables":tables,"counts_not_additive_across_tables":True,
      "v14_template_review":template,"legacy_schema":"manual v14 adjudication and guard reservation",
      "root_schema":"timestamped manual contract and opportunity/budget ledger",
      "compatible_clock_not_migration":True,"actual_private_ledger_accessed":False,
      "legacy_records_converted":0,"source_assertions_promoted":0,"actual_trades_inferred":0,
      "source_trading_date_verified":False,"execution_authorized":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
