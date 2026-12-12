"""Recover the earliest omitted windows, frozen before replay."""
import json
from fede_m1_offline_coverage_registry import ROOT,MANIFEST,REPORTS,build as registry,key
from fede_m1_offline_registered_batch import PUBLIC as PRIOR,FINAL as PRIOR_REGISTRY,SPEC as PARENT,build as registered
from fede_m1_offline_lookback_compare import select
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_gap_batch_section333_2026-12-11.json"
FINAL=ROOT/"reports/fede_m1_coverage_registry_section333_2026-12-11.json"
INPUT_REPORTS=REPORTS+((332,"fede_m1_offline_registered_batch","matched"),)
SPEC=dict(PARENT,version="M1_REGISTERED_GAP_LOOKBACK_333",parent_sha256=digest(PARENT),
    selection="earliest_two_previously_unstudied_calendar_eligible_windows_before_coverage_frontier",
    window_keys=[["2026-09-15","ASIA_PM"],["2026-09-18","NY_AM"]])
SPEC.pop("start_exclusive")

def check_gap_selection(coverage,spec):
    last=max(w["start"] for w in coverage["windows"] if w["observations"] is not None)
    eligible=sorted((w for w in coverage["windows"] if w["start"]<last and w["calendar_eligible"] and not w["evidence"]),key=lambda w:w["start"])
    chosen=[list(key(w)) for w in eligible[:spec["window_limit"]]]
    if chosen!=spec["window_keys"]:raise ValueError("Frozen selection is not earliest omitted eligible windows")
    return chosen

def build():
    c=registry(reports=INPUT_REPORTS)
    if c!=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8")):raise ValueError("Prior registry changed")
    chosen=check_gap_selection(c,SPEC)
    r=registered(spec=SPEC,prior_path=PRIOR,prior_spec=PARENT,reports=INPUT_REPORTS)
    if r["prior_registry_sha256"]!=digest(c):raise ValueError("Registry binding mismatch")
    return dict(r,selected_gap_keys=chosen,prior_earlier_unstudied=len(c["unstudied_earlier_windows"]))

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    after=registry(reports=INPUT_REPORTS+((333,"fede_m1_offline_gap_batch","matched"),))
    FINAL.write_text(json.dumps(after,indent=2)+chr(10),encoding="utf-8")
    print("SPEC",r["spec_sha256"],flush=True)
    for k,v in r["matched_metrics"].items():print("METRICS",k,json.dumps(v),flush=True)
    print("TRANSITIONS",json.dumps({k:v for k,v in r["candidate_comparison"].items() if k!="records"}),flush=True)
    print("COVERAGE",{k:after[k] for k in ("studied_windows","candidate_observations","v2_five_day_complete_windows","v2_matched_complete_windows","diagnostic_only_windows","unstudied_windows")},flush=True)
    print("GAPS",after["unstudied_earlier_windows"],flush=True)
    print("RESULTS",{k:{f:v[f] for f in ("decisions","positions","wins","losses","net_usd")} for k,v in after["configurations"].items() if k.endswith("_fixed")},flush=True)
