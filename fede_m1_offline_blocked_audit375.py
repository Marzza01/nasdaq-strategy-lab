"""Continue the causal blocked-cut audit without modifying official V2."""
from fede_m1_offline_blocked_audit374 import (ROOT,FINAL,AUDIT,OUTPUT_REPORTS,registry,audit,key,MANIFEST,TAPES,COVERAGE,DATA,load,restore,FLAGS,sha256,json,digest,plan,pair,replay,summarize,PUBLIC as PRIOR,SPEC as PRIOR_SPEC)
PUBLIC=ROOT/"reports/fede_m1_offline_blocked_audit_section375_2026-12-12.json"
SPEC=dict(PRIOR_SPEC,version="M1_BLOCKED_CAUSAL_AUDIT_375",parent_sha256=digest(PRIOR_SPEC),selection="next_two_undiagnosed_blocked_windows",
    window_keys=[["2026-10-12","ASIA_PM"],["2026-10-14","ASIA_PM"]])
PRIOR_SHA256="c1418fab856965ff02852fcc6f6316f426ddf7bdfa1e741a67d510f2b997ef71"

def select_next(items,prior,c,a):
    if digest(prior)!=PRIOR_SHA256 or prior["spec"]!=PRIOR_SPEC or prior["spec_sha256"]!=digest(PRIOR_SPEC):raise ValueError("Prior diagnostic changed")
    if (prior["coverage_sha256"],prior["audit_sha256"])!=(digest(c),digest(a)):raise ValueError("Prior closure binding mismatch")
    if prior["plan"]!=[{k:v for k,v in w.items() if k!="windows"} for w in items]:raise ValueError("Prior plan mismatch")
    if prior["summary"]!=summarize(prior["windows"]):raise ValueError("Prior summary mismatch")
    if [key(w) for w in prior["windows"]]!=[key(w) for w in items[:2]]:raise ValueError("Prior window mismatch")
    for w,item in zip(prior["windows"],items[:2],strict=True):
        if [z["cut"] for z in w["records"]]!=item["cuts"] or w["report_sha256"]!=item["report_sha256"]:raise ValueError("Prior cut mismatch")
    selected=items[2:4]
    if set(key(w) for w in selected)&set(key(w) for w in prior["windows"]):raise ValueError("Duplicate diagnostic window")
    return selected

def build():
    c=json.loads(FINAL.read_text(encoding="utf-8"));a=json.loads(AUDIT.read_text(encoding="utf-8"))
    if c!=registry(reports=OUTPUT_REPORTS) or a!=audit():raise ValueError("Frozen closure changed")
    if (c["studied_windows"],c["v2_matched_complete_windows"],len(a["unpaired_budget_cuts"]))!=(86,86,17):raise ValueError("Frozen scope mismatch")
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));cov=COVERAGE.read_bytes();baseline=sha256(DATA.read_bytes()).hexdigest()
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"] or (m["manifest_sha256"],baseline)!=(c["manifest_sha256"],c["baseline_sha256"]):raise ValueError("Archive mismatch")
    items=plan(c,a)
    if len(items)!=6 or sum(len(w["cuts"]) for w in items)!=17:raise ValueError("Blocked plan mismatch")
    prior=json.loads(PRIOR.read_text(encoding="utf-8"))
    selected=select_next(items,prior,c,a)
    if [list(key(w)) for w in selected]!=SPEC["window_keys"]:raise ValueError("Selection mismatch")
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"));windows=[]
    for w in selected:
        i,meta=next((i,x) for i,x in enumerate(m["rows"]) if key(x)==key(w))
        r=replay(restore(private[i],meta),raw,w);windows.append(r)
        print("WINDOW",r["day"],r["session"],json.dumps(summarize([r])),flush=True)
    if sha256(DATA.read_bytes()).hexdigest()!=baseline or c!=registry(reports=OUTPUT_REPORTS) or a!=audit():raise ValueError("Official archive changed")
    return dict(spec=SPEC,spec_sha256=digest(SPEC),coverage_sha256=digest(c),audit_sha256=digest(a),baseline_sha256=baseline,
        plan=[{k:v for k,v in w.items() if k!="windows"} for w in items],windows=windows,summary=summarize(windows),
        prior_report_sha256=digest(prior),cumulative_summary=summarize(prior["windows"]+windows),
        diagnostic_only=True,official_results_changed=False,independent_evaluation=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("SUMMARY",json.dumps(r["summary"]),flush=True)
