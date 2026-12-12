"""Upgrade the earliest diagnostic-only windows with registered V2 replay."""
import json
from fede_m1_offline_diagnostic_batch340 import PUBLIC as PRIOR,FINAL as PRIOR_REGISTRY,SPEC as PARENT,INPUT_REPORTS as OLD_REPORTS,matched_summary
from fede_m1_offline_coverage_registry import ROOT,build as registry,key
from fede_m1_offline_registered_batch import build as registered
from fede_m1_opening_diagnostic import PUBLIC as DIAG,SPEC as DIAG_SPEC
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_diagnostic_batch_section341_2026-12-11.json"
FINAL=ROOT/"reports/fede_m1_coverage_registry_section341_2026-12-11.json"
MATCHED=ROOT/"reports/fede_m1_matched_summary_section341_2026-12-11.json"
INPUT_REPORTS=OLD_REPORTS+((340,"fede_m1_offline_diagnostic_batch","matched"),)
SPEC=dict(PARENT,version="M1_REGISTERED_DIAGNOSTIC_LOOKBACK_341",parent_sha256=digest(PARENT),
    selection="final_completed_diagnostic_only_window",prior_evidence_scope="diagnostic_only",
    include_candidate_result_hashes=True,window_limit=1,window_keys=[["2026-09-29","ASIA_PM"]])

def check_selection(c,spec):
    eligible=[w for w in c["windows"] if w["calendar_eligible"] and set(w["evidence"])=={"diagnostic_5"} and w["evidence"]["diagnostic_5"]["status"]=="complete"]
    eligible.sort(key=lambda w:w["start"])
    keys=[list(key(w)) for w in eligible[:spec["window_limit"]]]
    if keys!=spec["window_keys"]:raise ValueError("Not earliest diagnostic-only windows")
    return keys

def reconcile_diagnostic(r,diag):
    if diag["spec"]!=DIAG_SPEC or diag["spec_sha256"]!=digest(DIAG_SPEC):raise ValueError("Diagnostic spec mismatch")
    if (diag["manifest_sha256"],diag["baseline_sha256"])!=(r["manifest_sha256"],r["baseline_sha256"]):raise ValueError("Diagnostic archive mismatch")
    ds={key(w):w for w in diag["windows"]}
    if len(ds)!=len(diag["windows"]):raise ValueError("Duplicate diagnostic window")
    cmp=r["candidate_comparison"]
    matched={(x["cut"],x["record_id"]):x for x in cmp["records"]}
    if len(matched)!=len(cmp["records"]):raise ValueError("Duplicate candidate comparison")
    blocked={x["cut"] for x in cmp["unpaired_budget_cuts"]}
    out=[]
    for w in r["windows"]["5"]:
        d=ds[key(w)]
        if d["status"]!="complete" or w["status"]!="complete":raise ValueError("Incomplete diagnostic upgrade")
        if (w["bars"],w["history_sha256"],w["common"]["candidates"],w["common"]["candidate_cuts"])!=(d["bars"],d["history_sha256"],d["counts"]["all_candidates"],d["counts"]["all_candidate_cuts"]):
            raise ValueError("Diagnostic observation mismatch")
        cuts={x["cut"] for x in w["review_hashes"]}
        if cuts!={x["cut"] for x in d["records"]}:raise ValueError("Diagnostic cutoff mismatch")
        checked=0;skipped=0
        for x in d["records"]:
            if x["cut"] in blocked:
                skipped+=1;continue
            y=matched[(x["cut"],x["record_id"])]
            if x["results"]["v2"]["eligible"]!=y["before_eligible"]:raise ValueError("Diagnostic eligibility mismatch")
            if x["results"]["v2"]["sha256"]!=y["before_result_sha256"] or x["results"]["v2"]["exclusions"]!=y["before_exclusions"]:
                raise ValueError("Diagnostic candidate result mismatch")
            checked+=1
        out.append(dict(day=w["day"],session=w["session"],candidate_observations=w["common"]["candidates"],
            decision_cuts=len(cuts),strict_candidate_eligibility_matched=checked,strict_candidates_budget_blocked=skipped,
            history_sha256_exact=True,observation_counts_exact=True,cutoffs_exact=True,
            full_candidate_result_hashes_reconstructed=(skipped==0),
            strict_candidate_hashes_matched=checked))
    return out

def build():
    c=registry(reports=INPUT_REPORTS)
    if c!=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8")):raise ValueError("Prior registry changed")
    chosen=check_selection(c,SPEC)
    r=registered(spec=SPEC,prior_path=PRIOR,prior_spec=PARENT,reports=INPUT_REPORTS)
    if r["prior_registry_sha256"]!=digest(c):raise ValueError("Registry binding mismatch")
    diag=json.loads(DIAG.read_text(encoding="utf-8"))
    return dict(r,selected_diagnostic_keys=chosen,original_diagnostic_report_sha256=digest(diag),
        diagnostic_reconciliation=reconcile_diagnostic(r,diag))

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    after=registry(reports=INPUT_REPORTS+((341,"fede_m1_offline_diagnostic_batch","matched"),))
    before=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
    if (after["studied_windows"],after["candidate_observations"])!=(before["studied_windows"],before["candidate_observations"]):
        raise ValueError("Diagnostic upgrade double counted observations")
    if after["diagnostic_only_windows"]!=0 or after["v2_five_day_complete_windows"]!=after["studied_windows"] or after["unstudied_earlier_windows"]:
        raise ValueError("Diagnostic closure incomplete")
    FINAL.write_text(json.dumps(after,indent=2)+chr(10),encoding="utf-8")
    m=matched_summary(after);MATCHED.write_text(json.dumps(m,indent=2)+chr(10),encoding="utf-8")
    print("SPEC",r["spec_sha256"],flush=True)
    for k,v in r["matched_metrics"].items():print("METRICS",k,json.dumps(v),flush=True)
    print("TRANSITIONS",json.dumps({k:v for k,v in r["candidate_comparison"].items() if k!="records"}),flush=True)
    print("RECONCILIATION",json.dumps(r["diagnostic_reconciliation"]),flush=True)
    print("COVERAGE",{k:after[k] for k in ("studied_windows","candidate_observations","v2_five_day_complete_windows","v2_matched_complete_windows","diagnostic_only_windows","unstudied_windows")},flush=True)
    print("MATCHED",json.dumps(m["modes"]["fixed"]),flush=True)
    print("RESULTS",{k:{f:v[f] for f in ("decisions","positions","wins","losses","net_usd")} for k,v in after["configurations"].items() if k.endswith("_fixed")},flush=True)
