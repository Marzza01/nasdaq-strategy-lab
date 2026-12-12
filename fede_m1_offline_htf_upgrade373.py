"""Resume chronological coverage and reconcile cumulative candidate transitions."""
import json
from fede_m1_offline_chronological_batch345 import audit_reports
from fede_m1_offline_htf_upgrade372 import PUBLIC as PRIOR,FINAL as PRIOR_REGISTRY,SPEC as PARENT,INPUT_REPORTS as OLD_REPORTS,matched_summary
from fede_m1_offline_coverage_registry import ROOT,build as registry,key,upgrade_proof
from fede_m1_offline_registered_batch import build as registered
from fede_2026_bound_context_review import digest


PUBLIC=ROOT/"reports/fede_m1_offline_htf_upgrade_section373_2026-12-11.json"
FINAL=ROOT/"reports/fede_m1_coverage_registry_section373_2026-12-11.json"
MATCHED=ROOT/"reports/fede_m1_matched_summary_section373_2026-12-11.json"
AUDIT=ROOT/"reports/fede_m1_cumulative_transitions_section373_2026-12-11.json"
INPUT_REPORTS=OLD_REPORTS+((372,"fede_m1_offline_htf_upgrade","matched_upgrade"),)
OUTPUT_REPORTS=INPUT_REPORTS+((373,"fede_m1_offline_htf_upgrade","matched_upgrade"),)
SPEC=dict(PARENT,version="M1_REGISTERED_HTF_UPGRADE_373",parent_sha256=digest(PARENT),
    selection="final_complete_five_day_only_window",prior_evidence_scope="v2_five_only",
    window_limit=1,window_keys=[["2026-10-07","ASIA_PM"]])

def check_selection(c,spec):
    if c["unstudied_windows"] or c["diagnostic_only_windows"]:raise ValueError("Incomplete initial coverage")
    eligible=sorted((w for w in c["windows"] if w["calendar_eligible"] and w["evidence"].get("v2_5",{}).get("status")=="complete" and "v2_10" not in w["evidence"]),key=lambda w:w["start"])
    keys=[list(key(w)) for w in eligible[:spec["window_limit"]]]
    if len(eligible)!=1:raise ValueError("Expected exactly one remaining five-day-only window")
    if keys!=spec["window_keys"]:raise ValueError("Not earliest pending HTF windows")
    return keys

def original_entries(c,chosen):
    result=[]
    for k in chosen:
        w=next(w for w in c["windows"] if list(key(w))==k)
        label=w["evidence"]["v2_5"]["report"]
        report=json.loads((ROOT/"reports"/label).read_text(encoding="utf-8"))
        old=next(w for w in report["windows"] if list(key(w))==k)
        result.append((label,"v2",5,[old]))
    return result

def audit():
    return audit_reports(OUTPUT_REPORTS)

def build():
    c=registry(reports=INPUT_REPORTS)
    if c!=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8")):raise ValueError("Prior registry changed")
    chosen=check_selection(c,SPEC)
    r=registered(spec=SPEC,prior_path=PRIOR,prior_spec=PARENT,reports=INPUT_REPORTS)
    if r["prior_registry_sha256"]!=digest(c):raise ValueError("Registry binding mismatch")
    return dict(r,selected_chronological_keys=chosen,original_five_day_proof=upgrade_proof(r,original_entries(c,chosen)))

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    after=registry(reports=OUTPUT_REPORTS)
    FINAL.write_text(json.dumps(after,indent=2)+chr(10),encoding="utf-8")
    m=matched_summary(after);MATCHED.write_text(json.dumps(m,indent=2)+chr(10),encoding="utf-8")
    a=audit()
    if a["matched_windows"]!=after["v2_matched_complete_windows"]:raise ValueError("Audit coverage mismatch")
    AUDIT.write_text(json.dumps(a,indent=2)+chr(10),encoding="utf-8")
    print("SPEC",r["spec_sha256"],flush=True)
    for k,v in r["matched_metrics"].items():print("METRICS",k,json.dumps(v),flush=True)
    print("NEW_TRANSITIONS",json.dumps({k:v for k,v in r["candidate_comparison"].items() if k!="records"}),flush=True)
    print("AUDIT",json.dumps({k:v for k,v in a.items() if k not in ("source_reports","unpaired_budget_cuts")}),"BLOCKED",len(a["unpaired_budget_cuts"]),flush=True)
    print("COVERAGE",{k:after[k] for k in ("studied_windows","candidate_observations","v2_five_day_complete_windows","v2_matched_complete_windows","diagnostic_only_windows","unstudied_windows")},flush=True)
    print("MATCHED",json.dumps(m["modes"]["fixed"]),flush=True)
    print("RESULTS",{k:{f:v[f] for f in ("decisions","positions","wins","losses","net_usd")} for k,v in after["configurations"].items() if k.endswith("_fixed")},flush=True)
