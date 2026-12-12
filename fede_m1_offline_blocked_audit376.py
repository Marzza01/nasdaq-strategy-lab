"""Complete the separate causal diagnostic for all official frequency blocks."""
from fede_m1_offline_blocked_audit375 import (ROOT,FINAL,AUDIT,OUTPUT_REPORTS,registry,audit,key,MANIFEST,TAPES,COVERAGE,DATA,load,restore,FLAGS,sha256,json,digest,plan,pair,replay,summarize,PUBLIC as PRIOR,SPEC as PRIOR_SPEC,PRIOR as FIRST,select_next)
PUBLIC=ROOT/"reports/fede_m1_offline_blocked_audit_section376_2026-12-12.json"
SPEC=dict(PRIOR_SPEC,version="M1_BLOCKED_CAUSAL_AUDIT_376",parent_sha256=digest(PRIOR_SPEC),selection="final_two_undiagnosed_blocked_windows",
    window_keys=[["2026-10-15","ASIA_PM"],["2026-11-18","ASIA_PM"]])
PRIOR_SHA256="0d91ca1889f14050305a7bd3bbb9502c84353604095817a528cc43531b6c64d4"

def verify_windows(items,windows):
    if [key(w) for w in windows]!=[key(w) for w in items]:raise ValueError("Window coverage mismatch")
    seen=set();ids=set()
    for w,item in zip(windows,items,strict=True):
        if [z["cut"] for z in w["records"]]!=item["cuts"] or w["report_sha256"]!=item["report_sha256"]:raise ValueError("Cut coverage mismatch")
        if w["official_hashes_verified"]!=6*w["official_decisions_per_mode"]:raise ValueError("Official hash coverage mismatch")
        for z in w["records"]:
            if z["cut"] in seen or z["official_status"]!="budget_consumed" or z["diagnostic_only"] is not True or z["diagnostic_execution"] is not False:raise ValueError("Invalid blocked record")
            seen.add(z["cut"])
            if any(z[k] is not False for k in FLAGS):raise ValueError("Unexpected execution or source promotion")
            if set(z["history_sha256"])!={"5","10"} or any(z["history_sha256"][d]!=item["windows"][d]["history_sha256"] for d in ("5","10")):raise ValueError("History binding mismatch")
            for d in ("5","10"):
                expected=next(x["results"] for x in item["windows"][d]["review_hashes"] if x["cut"]==z["cut"])
                if z["official_result_hashes"][d]!=expected:raise ValueError("Official blocked hash mismatch")
            left=dict(policy_sha256=SPEC["policy_sha256"],source_fidelity_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,results=[x["before"] for x in z["candidates"]])
            right=dict(left,results=[x["after"] for x in z["candidates"]])
            if z["candidates"]!=pair(z["cut"],z["observer_payload_sha256"],left,right):raise ValueError("Diagnostic candidate mismatch")
            for x in z["candidates"]:
                k=(z["cut"],x["record_id"])
                if k in ids:raise ValueError("Duplicate candidate")
                ids.add(k)
    return seen

def select_final(items,first,prior,c,a):
    chosen=select_next(items,first,c,a)
    if digest(prior)!=PRIOR_SHA256 or prior["spec"]!=PRIOR_SPEC or prior["spec_sha256"]!=digest(PRIOR_SPEC):raise ValueError("Prior diagnostic changed")
    if prior["prior_report_sha256"]!=digest(first) or (prior["coverage_sha256"],prior["audit_sha256"])!=(digest(c),digest(a)):raise ValueError("Prior chain mismatch")
    if prior["plan"]!=first["plan"] or prior["summary"]!=summarize(prior["windows"]) or prior["cumulative_summary"]!=summarize(first["windows"]+prior["windows"]):raise ValueError("Prior summary mismatch")
    verify_windows(items[:2],first["windows"])
    verify_windows(chosen,prior["windows"])
    seen={key(w) for w in first["windows"]+prior["windows"]}
    remaining=[w for w in items if key(w) not in seen]
    if len(remaining)!=2 or sum(len(w["cuts"]) for w in remaining)!=6:raise ValueError("Expected final six blocked cuts")
    return remaining

def close(items,windows):
    seen=verify_windows(items,windows)
    if seen!={cut for w in items for cut in w["cuts"]} or len(seen)!=17:raise ValueError("Incomplete diagnostic closure")
    return summarize(windows)

def build():
    c=json.loads(FINAL.read_text(encoding="utf-8"));a=json.loads(AUDIT.read_text(encoding="utf-8"))
    if c!=registry(reports=OUTPUT_REPORTS) or a!=audit():raise ValueError("Frozen closure changed")
    if (c["studied_windows"],c["v2_matched_complete_windows"],len(a["unpaired_budget_cuts"]))!=(86,86,17):raise ValueError("Frozen scope mismatch")
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));cov=COVERAGE.read_bytes();baseline=sha256(DATA.read_bytes()).hexdigest()
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"] or (m["manifest_sha256"],baseline)!=(c["manifest_sha256"],c["baseline_sha256"]):raise ValueError("Archive mismatch")
    items=plan(c,a)
    if len(items)!=6 or sum(len(w["cuts"]) for w in items)!=17:raise ValueError("Blocked plan mismatch")
    prior=json.loads(PRIOR.read_text(encoding="utf-8"))
    first=json.loads(FIRST.read_text(encoding="utf-8"))
    selected=select_final(items,first,prior,c,a)
    if [list(key(w)) for w in selected]!=SPEC["window_keys"]:raise ValueError("Selection mismatch")
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"));windows=[]
    for w in selected:
        i,meta=next((i,x) for i,x in enumerate(m["rows"]) if key(x)==key(w))
        r=replay(restore(private[i],meta),raw,w);windows.append(r)
        print("WINDOW",r["day"],r["session"],json.dumps(summarize([r])),flush=True)
    if sha256(DATA.read_bytes()).hexdigest()!=baseline or c!=registry(reports=OUTPUT_REPORTS) or a!=audit():raise ValueError("Official archive changed")
    return dict(spec=SPEC,spec_sha256=digest(SPEC),coverage_sha256=digest(c),audit_sha256=digest(a),baseline_sha256=baseline,
        plan=[{k:v for k,v in w.items() if k!="windows"} for w in items],windows=windows,summary=summarize(windows),
        prior_report_sha256=digest(prior),first_report_sha256=digest(first),cumulative_summary=close(items,first["windows"]+prior["windows"]+windows),
        diagnostic_only=True,official_results_changed=False,independent_evaluation=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("SUMMARY",json.dumps(r["summary"]),flush=True)
