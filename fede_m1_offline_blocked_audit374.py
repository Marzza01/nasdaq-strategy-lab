"""Causal eligibility-only diagnostics for official frequency-blocked cuts."""
from collections import Counter,defaultdict
from datetime import timedelta
from hashlib import sha256
import json
from fede_m1_offline_htf_upgrade373 import FINAL,AUDIT,OUTPUT_REPORTS,SPEC as PARENT,audit
from fede_m1_offline_coverage_registry import build as registry,key
from fede_m1_offline_cohort import ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,Observer,ResearchBudget,history_for,ticks,MIN,FLAGS,POLICY
from fede_m1_offline_bracket import run,V2_MODES
from fede_m1_offline_policy_v2 import evaluate,POLICY_SHA256
from fede_2026_bound_context_review import digest
PUBLIC=ROOT/"reports/fede_m1_offline_blocked_audit_section374_2026-12-12.json"
SPEC=dict(version="M1_BLOCKED_CAUSAL_AUDIT_374",parent_sha256=digest(PARENT),selection="earliest_two_blocked_windows",
    window_keys=[["2026-09-20","ASIA_PM"],["2026-10-05","ASIA_PM"]],lookbacks=[5,10],policy_sha256=POLICY_SHA256,
    diagnostic_future_path_access=False,diagnostic_execution=False,official_policy_changed=False,source_rule_confirmed=False)

def plan(c,a):
    source={n:ROOT/f"reports/{stem}_section{n}_2026-12-11.json" for n,stem,kind in OUTPUT_REPORTS if kind in ("matched","matched_upgrade")}
    by_name={x["report"]:x["sha256"] for x in c["source_reports"]}
    grouped=defaultdict(list);seen=set();reports={}
    blocked_hash=digest(dict(status="budget_consumed",**FLAGS))
    for x in a["unpaired_budget_cuts"]:
        cut=x["cut"];n=x["section"]
        if cut in seen or x["before"]!="budget_consumed" or x["after"]!="budget_consumed":raise ValueError("Invalid official blocked cut")
        seen.add(cut)
        if n not in reports:
            p=source[n];r=json.loads(p.read_text(encoding="utf-8"))
            if digest(r)!=by_name[p.name] or r["spec_sha256"]!=digest(r["spec"]):raise ValueError("Report binding mismatch")
            reports[n]=r
        r=reports[n];windows={}
        for d in ("5","10"):
            found=[w for w in r["windows"][d] if any(z["cut"]==cut for z in w["review_hashes"])]
            if len(found)!=1:raise ValueError("Missing unique blocked window")
            w=found[0];h=next(z["results"] for z in w["review_hashes"] if z["cut"]==cut)
            if h!={k:blocked_hash for k in V2_MODES}:raise ValueError("Blocked decision hash mismatch")
            if w["status"]!="complete" or any(not any(f["cut"]<cut for f in w["fills"][k]) for k in V2_MODES):raise ValueError("No prior position consuming budget")
            windows[d]=w
        if key(windows["5"])!=key(windows["10"]):raise ValueError("Window mismatch")
        grouped[(n,*key(windows["5"]))].append(cut)
    result=[]
    for (n,day,session),cuts in grouped.items():
        r=reports[n];ws={d:next(w for w in r["windows"][d] if key(w)==(day,session)) for d in ("5","10")}
        if any(w["counts"]["fixed"].get("budget_consumed",0)!=len(cuts) for w in ws.values()):raise ValueError("Blocked count mismatch")
        result.append(dict(section=n,day=day,session=session,cuts=sorted(cuts),report_sha256=digest(r),windows=ws))
    return sorted(result,key=lambda w:w["cuts"][0])

def pair(cut,observer_hash,left,right):
    by={}
    for d,choice in (("5",left),("10",right)):
        if choice["policy_sha256"]!=POLICY_SHA256 or any(choice[k] is not False for k in ("source_fidelity_certified","execution_authorized","trade_signal","backtest_trade")):raise ValueError("Invalid diagnostic policy")
        rows=choice["results"];ids={r["record_id"]:r for r in rows}
        if not rows or len(ids)!=len(rows):raise ValueError("Missing or duplicate diagnostic candidates")
        for r in rows:
            if r["cut"]!=cut or r["observer_payload_sha256"]!=observer_hash or r["policy_sha256"]!=POLICY_SHA256:raise ValueError("Candidate binding mismatch")
            if any(r[k] is not False for k in ("execution_authorized","trade_signal","backtest_trade","source_rule_confirmed")) or any(v!="unresolved" for v in r["source_conditions"].values()):raise ValueError("Unexpected source promotion")
            if r["scenario_eligible"]!=(not r["exclusions"]):raise ValueError("Eligibility mismatch")
        by[d]=ids
    if set(by["5"])!=set(by["10"]):raise ValueError("Candidate identities differ")
    result=[]
    for rid in sorted(by["5"]):
        u,v=by["5"][rid],by["10"][rid]
        result.append(dict(record_id=rid,before=u,after=v,before_sha256=digest(u),after_sha256=digest(v),
            removed_exclusions=sorted(set(u["exclusions"])-set(v["exclusions"])),added_exclusions=sorted(set(v["exclusions"])-set(u["exclusions"]))))
    return result

def replay(t,raw,item):
    o=Observer(day=t.day,session=t.session,feed_id="historical_archive_fixture",contract=PARENT["contract"],input_kind="offline_replay")
    if (o.prefix_start,o.start,o.end)!=(t.prefix_start,t.start,t.end):raise ValueError("Tape clock mismatch")
    histories={str(d):history_for(o,raw,d) for d in SPEC["lookbacks"]}
    for d,h in histories.items():
        if h is None or h["payload_sha256"]!=item["windows"][d]["history_sha256"]:raise ValueError("History mismatch")
    budgets={d:{k:ResearchBudget(PARENT["budget_mode"]) for k in V2_MODES} for d in histories}
    expected={d:{r["cut"]:r["results"] for r in w["review_hashes"]} for d,w in item["windows"].items()}
    if list(expected["5"])!=list(expected["10"]):raise ValueError("Decision cuts mismatch")
    verified=0;seen=[];records=[];counts={d:Counter() for d in histories}
    for b,v in zip(t.half,t.volume_half,strict=True):
        cut=b.start+timedelta(seconds=30)
        if cut>=t.start+timedelta(minutes=POLICY["opening_window_minutes"]):break
        out=o.ingest(dict(start=b.start,received_at=cut,feed_id=o.config["feed_id"],contract=PARENT["contract"],
            **{k+"_ticks":ticks(getattr(b,k)) for k in ("open","high","low","close")},volume=v))
        cs=[c for x in out["payload"]["observations"] if x["cadence"]==60 for c in x["candidate_geometry"]]
        if not any("ifvg_first_strict_close" in c["comparators"] for c in cs):continue
        k=cut.isoformat()
        if k not in expected["5"]:raise ValueError("Unexpected official decision cut")
        seen.append(k);choices={};official={}
        for d,h in histories.items():
            results={}
            for mode,budget in budgets[d].items():
                def simulate():
                    if k in item["cuts"]:raise ValueError("Blocked cut attempted simulation")
                    return run(output=out,prefix_rows=o.rows,htf_history=h,bars=list(t.minute[(cut-t.prefix_start)//MIN:]),
                        management=mode,policy_version="v2",**PARENT["economics"])
                z=budget.step(cut,simulate)
                if digest(z)!=expected[d][k][mode]:raise ValueError("Official decision hash mismatch")
                verified+=1;results[mode]=z
            if len({z["status"] for z in results.values()})!=1:raise ValueError("Mode status mismatch")
            status=results["fixed"]["status"];counts[d][status]+=1
            if (status=="budget_consumed")!=(k in item["cuts"]):raise ValueError("Blocked selection mismatch")
            if status=="budget_consumed":
                choices[d]=evaluate(output=out,prefix_rows=o.rows,htf_history=h)
                official[d]={mode:digest(z) for mode,z in results.items()}
        if choices:
            paired=pair(k,out["payload_sha256"],choices["5"],choices["10"])
            if {x["record_id"] for x in paired}!={c["record_id"] for c in cs}:raise ValueError("Observer candidate mismatch")
            records.append(dict(cut=k,observer_payload_sha256=out["payload_sha256"],official_status="budget_consumed",
                official_result_hashes=official,history_sha256={d:h["payload_sha256"] for d,h in histories.items()},candidates=paired,
                diagnostic_only=True,diagnostic_execution=False,**FLAGS))
    if seen!=list(expected["5"]) or [x["cut"] for x in records]!=item["cuts"]:raise ValueError("Incomplete decision coverage")
    if any(dict(counts[d])!=item["windows"][d]["counts"]["fixed"] for d in histories):raise ValueError("Official counts changed")
    return dict(day=item["day"],session=item["session"],section=item["section"],report_sha256=item["report_sha256"],
        official_hashes_verified=verified,official_decisions_per_mode=len(seen),official_counts={d:dict(x) for d,x in counts.items()},records=records)

def summarize(windows):
    t=Counter();removed=Counter();added=Counter();cuts=0;eligible_cuts=Counter()
    for w in windows:
        for r in w["records"]:
            cuts+=1
            for d,field in (("5","before"),("10","after")):
                eligible_cuts[d]+=int(any(x[field]["scenario_eligible"] for x in r["candidates"]))
            for x in r["candidates"]:
                u,v=x["before"],x["after"]
                t[("eligible" if u["scenario_eligible"] else "excluded")+"_to_"+("eligible" if v["scenario_eligible"] else "excluded")]+=1
                removed.update(x["removed_exclusions"]);added.update(x["added_exclusions"])
    return dict(blocked_cuts_diagnosed=cuts,paired_candidates=sum(t.values()),transitions=dict(t),removed_exclusions=dict(removed),
        added_exclusions=dict(added),diagnostically_eligible_cuts=dict(eligible_cuts),official_hashes_verified=sum(w["official_hashes_verified"] for w in windows))

def build():
    c=json.loads(FINAL.read_text(encoding="utf-8"));a=json.loads(AUDIT.read_text(encoding="utf-8"))
    if c!=registry(reports=OUTPUT_REPORTS) or a!=audit():raise ValueError("Frozen closure changed")
    if (c["studied_windows"],c["v2_matched_complete_windows"],len(a["unpaired_budget_cuts"]))!=(86,86,17):raise ValueError("Frozen scope mismatch")
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));cov=COVERAGE.read_bytes();baseline=sha256(DATA.read_bytes()).hexdigest()
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"] or (m["manifest_sha256"],baseline)!=(c["manifest_sha256"],c["baseline_sha256"]):raise ValueError("Archive mismatch")
    items=plan(c,a)
    if len(items)!=6 or sum(len(w["cuts"]) for w in items)!=17:raise ValueError("Blocked plan mismatch")
    selected=items[:2]
    if [list(key(w)) for w in selected]!=SPEC["window_keys"]:raise ValueError("Selection mismatch")
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"));windows=[]
    for w in selected:
        i,meta=next((i,x) for i,x in enumerate(m["rows"]) if key(x)==key(w))
        r=replay(restore(private[i],meta),raw,w);windows.append(r)
        print("WINDOW",r["day"],r["session"],json.dumps(summarize([r])),flush=True)
    if sha256(DATA.read_bytes()).hexdigest()!=baseline or c!=registry(reports=OUTPUT_REPORTS) or a!=audit():raise ValueError("Official archive changed")
    return dict(spec=SPEC,spec_sha256=digest(SPEC),coverage_sha256=digest(c),audit_sha256=digest(a),baseline_sha256=baseline,
        plan=[{k:v for k,v in w.items() if k!="windows"} for w in items],windows=windows,summary=summarize(windows),
        diagnostic_only=True,official_results_changed=False,independent_evaluation=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("SUMMARY",json.dumps(r["summary"]),flush=True)
