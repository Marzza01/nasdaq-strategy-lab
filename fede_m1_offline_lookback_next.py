"""Frozen chronological V2 continuation after section327, preserving both histories."""
import json
from fede_m1_offline_lookback_extension import PUBLIC as PRIOR,SPEC as PARENT
from fede_m1_offline_sequence_audit import PUBLIC as AUDIT,SPEC as AUDIT_SPEC
from fede_m1_offline_lookback_compare import ROOT,MANIFEST,build as compare,select
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import htf_history_plan
from datetime import datetime

PUBLIC=ROOT/"reports/fede_m1_offline_lookback_section329_2026-12-11.json"
SPEC=dict(PARENT,version="M1_EXPOSED_LOOKBACK_329",parent_sha256=digest(PARENT),
    selection="first_two_eligible_windows_after_2026-10-12_by_utc_start",start_exclusive="2026-10-12",
    sequence_audit_sha256=digest(AUDIT_SPEC))

def compare_fills(a,b):
    if (a["day"],a["session"])!=(b["day"],b["session"]):raise ValueError("Window mismatch")
    if a["status"]!="complete" or b["status"]!="complete":return None
    out={}
    for mode in ("fixed","auto_be","partial_be"):
        x={r["cut"]:r for r in a["fills"][mode]};y={r["cut"]:r for r in b["fills"][mode]}
        if len(x)!=len(a["fills"][mode]) or len(y)!=len(b["fills"][mode]):raise ValueError("Duplicate fill")
        out[mode]=dict(shared_cuts=sorted(x.keys()&y.keys()),only_five=sorted(x.keys()-y.keys()),
            only_ten=sorted(y.keys()-x.keys()),shared_outcomes_equal=all(x[k]==y[k] for k in x.keys()&y.keys()))
    return dict(day=a["day"],session=a["session"],modes=out)

def build():
    old=json.loads(PRIOR.read_text(encoding="utf-8"));audit=json.loads(AUDIT.read_text(encoding="utf-8"))
    if old["spec"]!=PARENT or old["spec_sha256"]!=digest(PARENT):raise ValueError("Parent mismatch")
    if audit["spec"]!=AUDIT_SPEC or audit["spec_sha256"]!=digest(AUDIT_SPEC) or audit["prior_report_sha256"]!=digest(old):raise ValueError("Audit mismatch")
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
    selected=select(manifest["rows"],spec=SPEC)
    prior={(w["day"],w["session"]) for w in old["windows"]["5"]}
    if any((r["day"],r["session"]) in prior for _,r in selected):raise ValueError("Repeated session")
    r=compare(spec=SPEC,include_transitions=True)
    if (r["manifest_sha256"],r["baseline_sha256"])!=(old["manifest_sha256"],old["baseline_sha256"]):raise ValueError("Prior input mismatch")
    plans=[]
    for _,m in selected:
        for days in SPEC["lookbacks"]:
            plan=htf_history_plan(datetime.fromisoformat(m["prefix_start"]),days)
            plans.append(dict(day=m["day"],session=m["session"],lookback=days,
                planned_prior_sessions=len(plan["included_prior_dates"]),excluded_calendar_dates=plan["excluded_calendar_dates"],
                roll_boundaries=plan["roll_boundaries"]))
    return dict(r,prior_report_sha256=digest(old),sequence_audit_report_sha256=digest(audit),history_plans=plans,
        fill_comparison=[compare_fills(a,b) for a,b in zip(r["windows"]["5"],r["windows"]["10"],strict=True)])

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:r[k] for k in ("spec_sha256","matched_complete_windows","journals","matched_metrics","history_plans","fill_comparison")},indent=2),flush=True)
    print("TRANSITIONS",json.dumps({k:v for k,v in r["candidate_comparison"].items() if k!="records"}),flush=True)
