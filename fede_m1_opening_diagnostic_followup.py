"""Conditional wiring check on windows with V2 eligibility in section320, not a performance cohort."""
from hashlib import sha256
import json
from fede_m1_opening_diagnostic import PUBLIC as DIAGNOSTIC,SPEC as DIAG_SPEC
from fede_m1_offline_cohort import (ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,replay,MODES,ResearchBudget,FLAGS,SPEC as COHORT_SPEC)
from fede_m1_offline_bracket import V2_MODES
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_opening_followup_section320_2026-12-11.json"
def build():
    d=json.loads(DIAGNOSTIC.read_text(encoding="utf-8"));m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    baseline=sha256(DATA.read_bytes()).hexdigest();cov=COVERAGE.read_bytes()
    if d["spec"]!=DIAG_SPEC or d["spec_sha256"]!=digest(DIAG_SPEC):raise ValueError("Diagnostic spec mismatch")
    if d["complete_windows"]!=d["selected_windows"]:raise ValueError("Incomplete diagnostic")
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"]:
        raise ValueError("Archive identity mismatch")
    if (d["manifest_sha256"],d["baseline_sha256"])!=(m["manifest_sha256"],baseline):raise ValueError("Diagnostic input mismatch")
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"))
    budgets={k:ResearchBudget(COHORT_SPEC["budget_mode"]) for k in MODES};rows=[]
    selected={(r["day"],r["session"]):r for r in d["windows"] if r.get("counts",{}).get("v2_eligible_cuts",0)>0}
    for i,meta in sorted(enumerate(m["rows"]),key=lambda x:x[1]["start"]):
        key=meta["day"],meta["session"]
        if key not in selected:continue
        r=replay(restore(private[i],meta),raw,budgets,policy_version="v2")
        prev=selected[key]
        if r["status"]!="complete" or r["history_sha256"]!=prev["history_sha256"] or r["common"]["candidates"]!=prev["counts"]["all_candidates"]:
            raise ValueError("Follow-up input mismatch")
        rows.append(r)
    if len(rows)!=len(selected) or sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Follow-up incomplete")
    return dict(scope="conditional eligible-window integration, not performance sample",diagnostic_sha256=digest(d),
        modes=V2_MODES,economics=COHORT_SPEC["economics"],budget_mode=COHORT_SPEC["budget_mode"],windows=rows,
        independent_evaluation=False,receipt_clock_simulated=True,contract_authenticated=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps([dict(day=w["day"],session=w["session"],counts=w["counts"],fills=w["fills"]) for w in r["windows"]],indent=2),flush=True)
