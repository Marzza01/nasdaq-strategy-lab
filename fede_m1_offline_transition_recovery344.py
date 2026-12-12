"""Recover section 326 comparison detail without adding archive coverage."""
import json
from fede_m1_offline_lookback_compare import PUBLIC as ORIGINAL,SPEC,build as replay
from fede_m1_offline_chronological_batch343 import OUTPUT_REPORTS,FINAL as PRIOR_REGISTRY,AUDIT as PRIOR_AUDIT,cumulative
from fede_m1_offline_coverage_registry import ROOT,build as registry
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_transition_recovery_section344_2026-12-11.json"
AUDIT=ROOT/"reports/fede_m1_cumulative_transitions_section344_2026-12-11.json"

def reconcile(original,reproduced):
    if original["spec"]!=SPEC or original["spec_sha256"]!=digest(SPEC):raise ValueError("Original spec mismatch")
    if "candidate_comparison" in original:raise ValueError("Original already contains comparison")
    if "candidate_comparison" not in reproduced:raise ValueError("Missing recovered comparison")
    if {k:v for k,v in reproduced.items() if k!="candidate_comparison"}!=original:
        raise ValueError("Original report not exactly reproduced")
    return dict(version="M1_TRANSITION_RECOVERY_344",original_section=326,
        original_report_sha256=digest(original),original_fields_exact=True,
        original_field_count=len(original),reproduced_report=reproduced,
        additional_coverage_windows=0,independent_evaluation=False,source_fidelity_certified=False,execution_authorized=False)

def audit(recovery):
    original=json.loads(ORIGINAL.read_text(encoding="utf-8"))
    if recovery!=reconcile(original,recovery["reproduced_report"]):raise ValueError("Recovery binding mismatch")
    before=registry(reports=OUTPUT_REPORTS)
    if before!=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8")):raise ValueError("Registry changed")
    reports=[(n,json.loads((ROOT/f"reports/{stem}_section{n}_2026-12-11.json").read_text(encoding="utf-8")))
        for n,stem,kind in OUTPUT_REPORTS if kind=="matched"]
    if cumulative(reports)!=json.loads(PRIOR_AUDIT.read_text(encoding="utf-8")):raise ValueError("Prior audit changed")
    if sum(n==326 for n,_ in reports)!=1:raise ValueError("Recovery source missing or duplicated")
    a=cumulative([(n,recovery["reproduced_report"] if n==326 else r) for n,r in reports])
    if a["matched_windows"]!=before["v2_matched_complete_windows"] or a["windows_without_candidate_transitions"]:
        raise ValueError("Incomplete audit")
    return dict(a,recovery_sha256=digest(recovery),coverage_registry_sha256=digest(before),
        original_section326_sha256=digest(original),additional_coverage_windows=0)

def build():
    original=json.loads(ORIGINAL.read_text(encoding="utf-8"))
    r=replay(spec=SPEC,include_transitions=True)
    return reconcile(original,r)

if __name__=="__main__":
    r=build()
    a=audit(r)
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    AUDIT.write_text(json.dumps(a,indent=2)+chr(10),encoding="utf-8")
    print("ORIGINAL",r["original_field_count"],r["original_report_sha256"],r["original_fields_exact"],flush=True)
    print("RECOVERED",json.dumps({k:v for k,v in r["reproduced_report"]["candidate_comparison"].items() if k!="records"}),flush=True)
    print("AUDIT",json.dumps({k:v for k,v in a.items() if k not in ("source_reports","unpaired_budget_cuts")}),"BLOCKED",len(a["unpaired_budget_cuts"]),flush=True)
