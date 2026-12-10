"""Read-only migration of legacy research CSV identities to a segregated review index."""
from collections import Counter
from csv import DictReader
from datetime import date,datetime,timedelta
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_bound_context_review import digest
from fede_2026_source_schedule import review_source_schedule
from fede_2026_opportunity_ledger_review import bounds,clock

PARENT=ROOT/"reports/fede_2026_session_migration_audit_2026-12-08.json"
PUBLIC=ROOT/"reports/fede_legacy_session_index_section246_2026-12-10.json"
SPECS={
 "reports/fede_b2026_execution_template_423.csv":("window","candidate_timestamp","candidate"),
 "reports/fede_b2026_priority_chronology_audit_2026-11-30.csv":("candidate_window","ifvg_available_at_et","chronology"),
 "reports/fede_daily_bias_review_264.csv":("window","context_available_at","context"),
}
def hashfile(p):return sha256(p.read_bytes()).hexdigest()

def normalize(row,*,table,ordinal,table_sha256):
    if table not in SPECS or type(ordinal) is not int or ordinal<1:raise ValueError("Explicit archive row identity required")
    if not isinstance(row,dict) or any(not isinstance(k,str) or not isinstance(v,str) for k,v in row.items()):
        raise ValueError("Exact CSV text fields required")
    label_field,time_field,kind=SPECS[table]
    label=row[label_field];day=date.fromisoformat(row["trading_date"])
    if day.isoformat()!=row["trading_date"]:raise ValueError("Canonical legacy date required")
    if label not in ("asia_0800_0930","ny_am_0930_1100"):raise ValueError("Unknown legacy window")
    raw_time=row[time_field]
    ts=None
    if raw_time:
        try:ts=clock(datetime.fromisoformat(raw_time.replace("Z","+00:00")))
        except ValueError:pass
    schedule=review_source_schedule(ts) if ts is not None else None
    session=None
    if label=="asia_0800_0930":
        state="excluded_legacy_morning_asia"
    elif ts is None:
        state="unresolved_clock"
    elif schedule["ny_calendar_date"]!=day.isoformat():
        state="conflicting_ny_date"
    else:
        start,end=bounds(day,"NY_AM")
        # Context snapshot at/before opening is not a candidate event.
        compatible=(ts==start) if kind=="context" else (start<=ts<end)
        if compatible:
            session="NY_AM"
            state="compatible_context_at_open" if kind=="context" else "compatible_candidate_clock"
        else:state="conflicting_clock"
    ref=dict(table=table,table_sha256=table_sha256,ordinal=ordinal,row_sha256=digest(row))
    return dict(archive_record_id=digest(ref),reference=ref,legacy_label=label,
        legacy_date=day.isoformat(),legacy_event_id=row.get("event_id"),record_kind=kind,
        timestamp_field=time_field,timestamp_original=raw_time,
        timestamp_utc=ts.isoformat() if ts is not None else None,
        normalized_review_session=session,normalized_ny_civil_date=day.isoformat() if session else None,
        state=state,review_only=True,source_opportunity=None,actual_execution=None,
        budget_effect=None,execution_authorized=False)

def build():
    parent=json.loads(PARENT.read_text(encoding="utf-8"))
    if parent["legacy_am_asia_valid_for_source"] is not False or parent["legacy_rows_relabelled"] is not False:
        raise ValueError("Parent migration scope")
    if {r["path"] for r in parent["tables"]}!=set(SPECS):raise ValueError("Archive table scope")
    tables=[];seen=set()
    for item in parent["tables"]:
        name=item["path"];p=ROOT/name;h=hashfile(p)
        if h!=item["sha256"]:raise ValueError("Legacy bytes changed")
        with p.open(encoding="utf-8-sig",newline="") as f:
            d=DictReader(f)
            if len(d.fieldnames)!=len(set(d.fieldnames)):raise ValueError("Duplicate CSV headers")
            records=[normalize(r,table=name,ordinal=i,table_sha256=h) for i,r in enumerate(d,1)]
        if hashfile(p)!=h or len(records)!=item["rows"]:raise ValueError("Legacy input changed or count mismatch")
        ids={r["archive_record_id"] for r in records}
        counts=Counter(r["state"] for r in records)
        if len(ids)!=len(records) or ids&seen or counts["excluded_legacy_morning_asia"]!=item["legacy_am_asia_rows"]:
            raise ValueError("Archive identity or exclusion mismatch")
        if any(r["normalized_review_session"] not in (None,"NY_AM") or r["execution_authorized"] for r in records):
            raise ValueError("Unexpected archive promotion")
        seen.update(ids)
        tables.append(dict(path=name,sha256=h,rows=len(records),state_counts=dict(counts),
            records_sha256=digest(records),records=records))
    return dict(schema="fede_legacy_session_review_index/v1",parent_sha256=hashfile(PARENT),
        tables=tables,counts_not_additive_across_tables=True,original_tables_unchanged=True,
        legacy_asia_am_relabelled=False,evening_rows_created=0,source_assertions_added=0,
        actual_executions_inferred=0,operational_ledger_migrated=False,execution_authorized=False,backtest_trades=0)

if __name__=="__main__":
    result=build()
    PUBLIC.write_text(json.dumps(result,indent=2)+chr(10),encoding="utf-8")
    for t in result["tables"]:print(t["path"],t["state_counts"])
