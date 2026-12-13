"""Metadata-only prospective validation intake. No outcome access or holdout certification."""
from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
import json
import pandas as pd
from fede_2026_asia_pm_candidates import ROOT,DATA
from fede_october_native_data414 import MONTHS,TICKS,file_hash,SAMPLE_SHA
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
PUBLIC=ROOT/"reports/fede_validation_intake_section461_2026-12-13.json"
COVERAGE=ROOT/"reports/fede_validation_coverage_section212_2026-12-10.json"
FLAGS=dict(source_model_certified=False,holdout_certified=False,performance_validated=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def clock(v):
    if not isinstance(v,str):raise ValueError("ISO timestamp required")
    t=datetime.fromisoformat(v)
    if t.utcoffset() is None:raise ValueError("Offset required")
    return t.astimezone(timezone.utc)
def is_sha(v):return isinstance(v,str) and len(v)==64 and all(c in "0123456789abcdef" for c in v)
def span(a,b):
    a,b=clock(a),clock(b)
    if a>=b:raise ValueError("Positive half-open interval required")
    return a,b
def overlaps(a,b):return max(a[0],b[0])<min(a[1],b[1])
def exposed_inventory():
    r=json.loads(COVERAGE.read_text(encoding="utf-8-sig"))
    if r["untouched_holdout_windows"]!=0 or any(x["untouched_holdout_eligible"] for x in r["rows"]):raise ValueError("Unexpected prior coverage designation")
    files=[]
    for item in r["sources"]:
        p=MONTHS/item["file"]
        if file_hash(p)!=item["sha256"]:raise ValueError("Exposed file changed")
        x=pd.read_parquet(p,columns=["ts"]).ts
        if x.empty:raise ValueError("Empty archive")
        files.append(dict(file=p.name,sha256=item["sha256"],start=x.min().isoformat(),
            end=(x.max()+pd.Timedelta(seconds=10)).isoformat(),basis="whole-file conservative envelope"))
    if file_hash(DATA)!=r["baseline_sha256"]:raise ValueError("Baseline identity changed")
    x=pd.to_datetime(pd.read_csv(DATA,usecols=["timestamp"]).timestamp,utc=True,errors="raise")
    files.append(dict(file=DATA.name,sha256=r["baseline_sha256"],start=x.min().isoformat(),
        end=(x.max()+pd.Timedelta(minutes=1)).isoformat(),basis="whole-file conservative envelope"))
    if file_hash(TICKS)!=SAMPLE_SHA:raise ValueError("Tick sample identity changed")
    x=pd.read_parquet(TICKS,columns=["ts"]).ts
    files.append(dict(file=TICKS.name,sha256=SAMPLE_SHA,start=x.min().isoformat(),
        end=(x.max().floor("s")+pd.Timedelta(seconds=1)).isoformat(),basis="conservative second envelope"))
    return dict(files=files,coverage_report_sha256=file_hash(COVERAGE),prior_windows=len(r["rows"]),
        reconciled_post_roll_windows=sum(v["post_roll_complete_context_exact_ohlcv"] for v in r["coverage_by_window"].values()),
        previously_exposed_archive_only=True,inventory_exhaustive=False,untouched_holdout_windows=0)
def inspect(q,inventory):
    required={"protocol","data"}
    if not isinstance(q,dict) or set(q)!=required:raise ValueError("Exact intake envelope required")
    p,d=q["protocol"],q["data"]
    if set(p)!={"version","rules_sha256","costs_sha256","selection_sha256","frozen_at","source_adjudication_ref","independent_reviewer_ref"}:raise ValueError("Explicit protocol fields required")
    if set(d)!={"file_sha256","provider","contract","clock_basis","cadence_seconds","start","end","first_access_at","permission_ref","provenance_ref","unseen_attestation_ref"}:raise ValueError("Explicit data fields required")
    if p["version"] not in ("august_2026","october_2026","november_2026"):raise ValueError("Separate version required")
    for k in ("rules_sha256","costs_sha256","selection_sha256"):
        if p[k] is not None and not is_sha(p[k]):raise ValueError("Invalid protocol hash")
    if not is_sha(d["file_sha256"]):raise ValueError("Invalid file identity")
    interval=span(d["start"],d["end"])
    if type(d["cadence_seconds"]) is not int or d["cadence_seconds"] not in (1,10,15,30,60):raise ValueError("Explicit cadence required")
    def supplied(v):return isinstance(v,str) and bool(v.strip())
    blockers=[]
    for k in ("rules_sha256","costs_sha256","selection_sha256","source_adjudication_ref","independent_reviewer_ref"):
        if not supplied(p[k]):blockers.append("missing_protocol_"+k)
    if p["frozen_at"] is None or d["first_access_at"] is None:blockers.append("freeze_access_order_unestablished")
    elif clock(p["frozen_at"])>=clock(d["first_access_at"]):blockers.append("freeze_not_before_first_access")
    for k in ("provider","contract","clock_basis","permission_ref","provenance_ref","unseen_attestation_ref"):
        if not supplied(d[k]):blockers.append("missing_data_"+k)
    if d["clock_basis"] not in ("exchange_event","vendor_receive","platform_bar_clock"):blockers.append("clock_basis_unresolved")
    matches=[x["file"] for x in inventory["files"] if x["sha256"]==d["file_sha256"]]
    collisions=[x["file"] for x in inventory["files"] if overlaps(interval,span(x["start"],x["end"]))]
    if matches:blockers.append("previously_exposed_file_identity")
    if collisions:blockers.append("previously_exposed_time_envelope")
    return dict(format="fede_prospective_validation_intake/v1",protocol_sha256=digest(p),metadata_sha256=digest(d),
        inventory_sha256=digest(inventory),exact_file_matches=matches,overlapping_exposed_envelopes=collisions,
        blockers=blockers,metadata_screen_clear=not blockers,manual_independent_admission_required=True,
        declared_evidence_not_authenticated=True,coverage_not_checked=True,inventory_exhaustive=False,**FLAGS)
def fixture():
    return dict(protocol=dict(version="august_2026",rules_sha256="a"*64,costs_sha256="b"*64,selection_sha256="c"*64,
        frozen_at="2027-01-01T00:00:00+00:00",source_adjudication_ref="synthetic",independent_reviewer_ref="synthetic"),
        data=dict(file_sha256="d"*64,provider="synthetic",contract="MNQH7",clock_basis="vendor_receive",cadence_seconds=30,
        start="2027-01-04T12:00:00+00:00",end="2027-01-04T16:00:00+00:00",first_access_at="2027-01-05T00:00:00+00:00",
        permission_ref="synthetic",provenance_ref="synthetic",unseen_attestation_ref="synthetic"))
def build():
    i=exposed_inventory();q=fixture();x=i["files"][0]
    q["data"].update(file_sha256=x["sha256"],start=x["start"],end=x["end"])
    return dict(section=461,inventory=i,exposed_file_screen=inspect(q,i),synthetic_clear_metadata=inspect(fixture(),i),
        actual_new_data_acquired=False,actual_protocol_frozen=False,no_outcomes_accessed=True,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"));print("INVENTORY",r["inventory"],"EXPOSED",r["exposed_file_screen"]["blockers"],"SYNTHETIC",r["synthetic_clear_metadata"]["blockers"],"SHA",digest(r),flush=True)
