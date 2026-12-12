"""Reusable registered chronological batch; no duplicate prior archive windows."""
import json
from fede_m1_offline_coverage_registry import ROOT,MANIFEST,REPORTS,build as registry,key
from fede_m1_offline_lookback_batch330 import PUBLIC as PRIOR,SPEC as PARENT
from fede_m1_offline_lookback_compare import build as compare,select
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_registered_batch_section332_2026-12-11.json"
FINAL=ROOT/"reports/fede_m1_coverage_registry_after_batch_section332_2026-12-11.json"
SPEC=dict(PARENT,version="M1_REGISTERED_LOOKBACK_332",parent_sha256=digest(PARENT),
    selection="first_two_calendar_eligible_unstudied_windows_after_2026-10-14",start_exclusive="2026-10-14")

def preflight(m,coverage,spec):
    if coverage["manifest_sha256"]!=m["manifest_sha256"]:raise ValueError("Manifest mismatch")
    if (spec["economics"],spec["budget_mode"])!=(coverage["economics"],coverage["budget_mode"]):raise ValueError("Economics mismatch")
    if len(coverage["windows"])!=len(m["rows"]) or {key(w) for w in coverage["windows"]}!={key(w) for w in m["rows"]}:raise ValueError("Registry coverage mismatch")
    by_key={key(w):w for w in coverage["windows"]}
    selected=select(m["rows"],spec=spec)
    scope=spec.get("prior_evidence_scope","unstudied")
    if scope not in ("unstudied","diagnostic_only","v2_five_only"):raise ValueError("Unsupported prior evidence scope")
    for _,w in selected:
        evidence=by_key[key(w)]["evidence"]
        if scope=="unstudied" and evidence:raise ValueError("Previously evaluated window")
        if scope=="diagnostic_only" and (set(evidence)!={"diagnostic_5"} or evidence["diagnostic_5"]["status"]!="complete"):
            raise ValueError("Expected completed diagnostic without prior replay")
        if scope=="v2_five_only" and (evidence.get("v2_5",{}).get("status")!="complete" or "v2_10" in evidence):
            raise ValueError("Expected completed five-day V2 without ten-day replay")
    return selected

def build(*,spec=SPEC,prior_path=PRIOR,prior_spec=PARENT,reports=REPORTS):
    prior=json.loads(prior_path.read_text(encoding="utf-8"))
    if prior["spec"]!=prior_spec or prior["spec_sha256"]!=digest(prior_spec) or spec["parent_sha256"]!=digest(prior_spec):raise ValueError("Parent mismatch")
    for k in ("contract","economics","budget_mode","modes","bracket_specs","lookbacks"):
        if spec[k]!=prior_spec[k]:raise ValueError("Undeclared experiment change")
    coverage=registry(reports=reports);m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    selected=preflight(m,coverage,spec)
    r=compare(spec=spec,include_transitions=True)
    if (r["manifest_sha256"],r["baseline_sha256"])!=(coverage["manifest_sha256"],coverage["baseline_sha256"]):raise ValueError("Archive mismatch")
    for rows in r["windows"].values():
        if [key(w) for w in rows]!=[key(w) for _,w in selected]:raise ValueError("Unexpected selected windows")
    return dict(r,prior_report_sha256=digest(prior),prior_registry_sha256=digest(coverage))

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    after=registry(reports=REPORTS+((332,"fede_m1_offline_registered_batch","matched"),))
    FINAL.write_text(json.dumps(after,indent=2)+chr(10),encoding="utf-8")
    print("SPEC",r["spec_sha256"],flush=True)
    for k,v in r["matched_metrics"].items():print("METRICS",k,json.dumps(v),flush=True)
    print("TRANSITIONS",json.dumps({k:v for k,v in r["candidate_comparison"].items() if k!="records"}),flush=True)
    print("COVERAGE",{k:after[k] for k in ("studied_windows","candidate_observations","v2_five_day_complete_windows","v2_matched_complete_windows","diagnostic_only_windows","unstudied_windows")},flush=True)
    print("RESULTS",{k:{f:v[f] for f in ("decisions","positions","wins","losses","net_usd")} for k,v in after["configurations"].items() if k.endswith("_fixed")},flush=True)
