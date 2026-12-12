"""Resume chronological coverage and reconcile cumulative candidate transitions."""
import json
from fede_m1_offline_chronological_batch343 import cumulative
from fede_m1_offline_chronological_batch343 import PUBLIC as PRIOR,FINAL as PRIOR_REGISTRY,SPEC as PARENT,INPUT_REPORTS as OLD_REPORTS,matched_summary
from fede_m1_offline_coverage_registry import ROOT,build as registry,key
from fede_m1_offline_registered_batch import build as registered
from fede_2026_bound_context_review import digest
from fede_m1_offline_transition_recovery344 import PUBLIC as RECOVERY,AUDIT as RECOVERY_AUDIT,ORIGINAL,reconcile as reconcile_recovery,audit as prior_recovery_audit

PUBLIC=ROOT/"reports/fede_m1_offline_chronological_batch_section345_2026-12-11.json"
FINAL=ROOT/"reports/fede_m1_coverage_registry_section345_2026-12-11.json"
MATCHED=ROOT/"reports/fede_m1_matched_summary_section345_2026-12-11.json"
AUDIT=ROOT/"reports/fede_m1_cumulative_transitions_section345_2026-12-11.json"
INPUT_REPORTS=OLD_REPORTS+((343,"fede_m1_offline_chronological_batch","matched"),)
OUTPUT_REPORTS=INPUT_REPORTS+((345,"fede_m1_offline_chronological_batch","matched"),)
SPEC=dict(PARENT,version="M1_REGISTERED_CHRONOLOGICAL_LOOKBACK_345",parent_sha256=digest(PARENT),
    selection="earliest_two_calendar_eligible_unstudied_windows",prior_evidence_scope="unstudied",
    window_limit=2,window_keys=[["2026-10-20","NY_AM"],["2026-10-21","NY_AM"]])

def check_selection(c,spec):
    if c["diagnostic_only_windows"] or c["unstudied_earlier_windows"]:raise ValueError("Unresolved earlier coverage")
    eligible=sorted((w for w in c["windows"] if w["calendar_eligible"] and not w["evidence"]),key=lambda w:w["start"])
    keys=[list(key(w)) for w in eligible[:spec["window_limit"]]]
    if keys!=spec["window_keys"]:raise ValueError("Not earliest unstudied windows")
    return keys

def audit_reports(reports):
    recovery=json.loads(RECOVERY.read_text(encoding="utf-8"))
    original=json.loads(ORIGINAL.read_text(encoding="utf-8"))
    if recovery!=reconcile_recovery(original,recovery["reproduced_report"]):raise ValueError("Recovery binding mismatch")
    if prior_recovery_audit(recovery)!=json.loads(RECOVERY_AUDIT.read_text(encoding="utf-8")):raise ValueError("Prior recovery audit mismatch")
    rows=[(n,json.loads((ROOT/f"reports/{stem}_section{n}_2026-12-11.json").read_text(encoding="utf-8"))) for n,stem,kind in reports if kind in ("matched","matched_upgrade")]
    originals=[r for n,r in rows if n==326]
    if originals!=[original]:raise ValueError("Original report binding mismatch")
    a=cumulative([(n,recovery["reproduced_report"] if n==326 else r) for n,r in rows])
    c=registry(reports=reports)
    if a["matched_windows"]!=c["v2_matched_complete_windows"] or a["windows_without_candidate_transitions"]:raise ValueError("Incomplete audit")
    return dict(a,recovery_sha256=digest(recovery),coverage_registry_sha256=digest(c),
        original_section326_sha256=digest(original),additional_coverage_windows=0)

def audit():
    return audit_reports(OUTPUT_REPORTS)

def build():
    c=registry(reports=INPUT_REPORTS)
    if c!=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8")):raise ValueError("Prior registry changed")
    chosen=check_selection(c,SPEC)
    r=registered(spec=SPEC,prior_path=PRIOR,prior_spec=PARENT,reports=INPUT_REPORTS)
    if r["prior_registry_sha256"]!=digest(c):raise ValueError("Registry binding mismatch")
    return dict(r,selected_chronological_keys=chosen)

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
