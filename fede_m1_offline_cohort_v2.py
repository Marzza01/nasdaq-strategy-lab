"""Paired V2 comparison with exactly the frozen, exposed section317 cohort."""
from hashlib import sha256
import json
from fede_m1_offline_cohort import (ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,select,
    replay,summary,SPEC as V1_SPEC,MODES,ResearchBudget,FLAGS,PUBLIC as V1_REPORT)
from fede_m1_offline_bracket import V2_SPECS,V2_MODES
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_cohort_v2_section319_2026-12-11.json"
SPEC=dict(V1_SPEC,version="M1_EXPOSED_COHORT_V2",parent_sha256=digest(V1_SPEC),modes=V2_MODES,
    bracket_specs=V2_SPECS)

def compare_window(a,b):
    for k in ("day","session","status","bars","history_sha256","history_minutes","common"):
        if a[k]!=b[k]:raise ValueError("Comparison changed "+k)
    if a["status"]!="complete":raise ValueError("Incomplete comparison")
    if [r["cut"] for r in a["review_hashes"]]!=[r["cut"] for r in b["review_hashes"]]:
        raise ValueError("Comparison cut mismatch")

def build():
    old=json.loads(V1_REPORT.read_text(encoding="utf-8"));m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    cov=COVERAGE.read_bytes();c=json.loads(cov);baseline=sha256(DATA.read_bytes()).hexdigest()
    if old["spec_sha256"]!=digest(V1_SPEC) or old["spec"]!=V1_SPEC:raise ValueError("Prior report spec mismatch")
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=c["baseline_sha256"]:
        raise ValueError("Input identity mismatch")
    if (old["manifest_sha256"],old["baseline_sha256"])!=(m["manifest_sha256"],baseline):raise ValueError("Prior input mismatch")
    chosen=select(m["rows"]);raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"))
    budgets={k:ResearchBudget(SPEC["budget_mode"]) for k in MODES};rows=[]
    for (i,meta),prior in zip(chosen,old["windows"],strict=True):
        r=replay(restore(private[i],meta),raw,budgets,policy_version="v2");compare_window(prior,r);rows.append(r)
        print("V2 WINDOW "+r["day"]+" "+r["session"]+" "+str(r["counts"]),flush=True)
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Baseline changed")
    return dict(spec=SPEC,spec_sha256=digest(SPEC),prior_report_sha256=digest(old),
        manifest_sha256=m["manifest_sha256"],baseline_sha256=baseline,windows=rows,
        selected_windows=len(chosen),complete_windows=len(rows),same_input_cut_comparison=True,
        prior_summaries=old["summaries"],summaries={k:summary([f["net_usd"] for r in rows for f in r["fills"][k]]) for k in MODES},
        source_contract_authenticated=False,receipt_clock_simulated=True,independent_evaluation=False,
        live_feed_connected=False,demo_connected=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r["summaries"],indent=2),flush=True)
