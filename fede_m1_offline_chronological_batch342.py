"""Resume chronological coverage and reconcile cumulative candidate transitions."""
import json
from collections import Counter
from fede_m1_offline_diagnostic_batch341 import PUBLIC as PRIOR,FINAL as PRIOR_REGISTRY,SPEC as PARENT,INPUT_REPORTS as OLD_REPORTS,matched_summary
from fede_m1_offline_coverage_registry import ROOT,build as registry,key
from fede_m1_offline_registered_batch import build as registered
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_chronological_batch_section342_2026-12-11.json"
FINAL=ROOT/"reports/fede_m1_coverage_registry_section342_2026-12-11.json"
MATCHED=ROOT/"reports/fede_m1_matched_summary_section342_2026-12-11.json"
AUDIT=ROOT/"reports/fede_m1_cumulative_transitions_section342_2026-12-11.json"
INPUT_REPORTS=OLD_REPORTS+((341,"fede_m1_offline_diagnostic_batch","matched"),)
OUTPUT_REPORTS=INPUT_REPORTS+((342,"fede_m1_offline_chronological_batch","matched"),)
SPEC=dict(PARENT,version="M1_REGISTERED_CHRONOLOGICAL_LOOKBACK_342",parent_sha256=digest(PARENT),
    selection="earliest_two_calendar_eligible_unstudied_windows",prior_evidence_scope="unstudied",
    window_limit=2,window_keys=[["2026-10-16","NY_AM"],["2026-10-18","ASIA_PM"]])

def check_selection(c,spec):
    if c["diagnostic_only_windows"] or c["unstudied_earlier_windows"]:raise ValueError("Unresolved earlier coverage")
    eligible=sorted((w for w in c["windows"] if w["calendar_eligible"] and not w["evidence"]),key=lambda w:w["start"])
    keys=[list(key(w)) for w in eligible[:spec["window_limit"]]]
    if keys!=spec["window_keys"]:raise ValueError("Not earliest unstudied windows")
    return keys

def cumulative(reports):
    seen=set();windows=set();cuts=set();transitions=Counter();removed=Counter();added=Counter()
    paired_changes=Counter();blocked=[];missing=[];sources=[];covered=0
    for section,r in reports:
        if r["spec_sha256"]!=digest(r["spec"]):raise ValueError("Spec mismatch")
        both=[a for a,b in zip(r["windows"]["5"],r["windows"]["10"],strict=True)
            if a["status"]==b["status"]=="complete"]
        if len(both)!=r["matched_complete_windows"]:raise ValueError("Coverage mismatch")
        for w in both:
            if key(w) in windows:raise ValueError("Repeated matched window")
            windows.add(key(w))
        cmp=r.get("candidate_comparison")
        sources.append(dict(section=section,report_sha256=digest(r),matched_windows=len(both),candidate_transitions_available=cmp is not None))
        if cmp is None:
            missing.append(dict(section=section,windows=[list(key(w)) for w in both]));continue
        covered+=len(both)
        wc=[x["cut"] for w in both for x in w["review_hashes"]]
        if len(set(wc))!=len(wc) or cuts.intersection(wc):raise ValueError("Duplicate decision cuts")
        cuts.update(wc)
        t=Counter();g=Counter();n=Counter();current=set();bc=set()
        for row in cmp["unpaired_budget_cuts"]:
            cut=row["cut"]
            if cut not in wc or cut in bc:raise ValueError("Invalid blocked cut")
            bc.add(cut);blocked.append(dict(section=section,**row))
        for x in cmp["records"]:
            k=(x["cut"],x["record_id"])
            if k in seen or x["cut"] not in wc or x["cut"] in bc:raise ValueError("Invalid candidate identity")
            seen.add(k);current.add(x["cut"])
            t[("eligible" if x["before_eligible"] else "excluded")+"_to_"+("eligible" if x["after_eligible"] else "excluded")]+=1
            gone=x["removed_exclusions"];new=x["added_exclusions"]
            if len(set(gone))!=len(gone) or len(set(new))!=len(new) or set(gone)&set(new):raise ValueError("Invalid exclusion transition")
            g.update(gone);n.update(new)
            if "htf_context_insufficient" in gone:
                paired_changes["htf_removed_with_direction_added" if "15m_direction_not_aligned" in new else "htf_removed_without_direction_added"]+=1
        if current|bc!=set(wc):raise ValueError("Incomplete cutoff coverage")
        if (len(cmp["records"]),dict(t),dict(g),dict(n))!=(cmp["matched_candidates"],cmp["transitions"],cmp["removed_exclusions"],cmp["added_exclusions"]):
            raise ValueError("Transition summary mismatch")
        transitions.update(t);removed.update(g);added.update(n)
    return dict(version="M1_CUMULATIVE_TRANSITIONS_342",source_reports=sources,matched_windows=len(windows),
        windows_with_candidate_transitions=covered,windows_without_candidate_transitions=missing,
        decision_cuts=len(cuts),matched_candidate_observations=len(seen),transitions=dict(transitions),
        removed_exclusions=dict(removed),added_exclusions=dict(added),paired_htf_changes=dict(paired_changes),
        unpaired_budget_cuts=blocked,independent_evaluation=False,source_fidelity_certified=False,execution_authorized=False)

def audit():
    return cumulative([(n,json.loads((ROOT/f"reports/{stem}_section{n}_2026-12-11.json").read_text(encoding="utf-8")))
        for n,stem,kind in OUTPUT_REPORTS if kind=="matched"])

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
