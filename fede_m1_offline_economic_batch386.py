"""Final paired causal pre-opening audit and economic coverage closure, using immutable economic inventory."""
from collections import Counter
from datetime import timedelta
import json
from hashlib import sha256
from fede_m1_offline_economic_inventory379 import PUBLIC as PRIOR,inputs,inventory,ROOT,FLAGS,FILL,RISK,V2_MODES,digest,key
from fede_m1_offline_cohort import MANIFEST,TAPES,COVERAGE,DATA,load,restore,Observer,ResearchBudget,history_for,ticks,MIN,POLICY,SPEC as COHORT
from fede_m1_offline_bracket import run
from fede_m1_offline_risk_audit378 import audit as stop_audit
from fede_m1_offline_risk_audit377 import audit as risk_audit
PUBLIC=ROOT/"reports/fede_m1_offline_economic_batch_section386_2026-12-12.json"
PRIOR_SHA="9c2450196eb2251c69c64508d9a1e04a22febee027f4ff5ffacf2fc1d2c0e3b0"
SPEC=dict(version="M1_ECONOMIC_BATCH_386",prior_sha256=PRIOR_SHA,window_keys=[["2026-11-22","ASIA_PM"]],lookbacks=[5,10],source_rule_confirmed=False,previous_batch_sha256="bbe4257dacac1895e6aaea6d5cc11050b97e35771d74307eea90c69bb72db1f6")

from copy import deepcopy
from fede_m1_offline_economic_batch385 import PUBLIC as PREVIOUS,SPEC as PREVIOUS_SPEC,select as previous_select,coverage as previous_coverage,advance as advance385,PREVIOUS as EARLIER
from fede_m1_offline_target_audit import audit as target_audit

def advance(p,prev,reports):
    if digest(prev)!=SPEC["previous_batch_sha256"] or prev["spec"]!=PREVIOUS_SPEC or prev["spec_sha256"]!=digest(PREVIOUS_SPEC):raise ValueError("Previous batch identity mismatch")
    if (prev["prior_inventory_sha256"],prev["coverage_sha256"],prev["audit_sha256"])!=(digest(p),p["coverage_sha256"],p["audit_sha256"]):raise ValueError("Prior binding mismatch")
    earlier=json.loads(EARLIER.read_text(encoding="utf-8"))
    if prev["previous_batch_sha256"]!=digest(earlier):raise ValueError("Earlier chain mismatch")
    p=advance385(p,earlier,reports)
    if prev["cumulative_summary"]!=previous_coverage(p,prev["records"],previous_select(p)):raise ValueError("Previous coverage mismatch")
    updated=deepcopy(p)
    for r in prev["records"]:
        w=next(x for x in updated["windows"] if x["lookback_days"]==r["lookback_days"] and key(x)==key(r))
        d=str(r["lookback_days"]);ws=reports[w["official_report"]]["windows"]
        source=next(x for x in (ws[d] if isinstance(ws,dict) else ws) if key(x)==key(w))
        h=next(x["results"] for x in source["review_hashes"] if x["cut"]==r["cut"])
        if h!={m:z["result_sha256"] for m,z in r["modes"].items()} or r["history_sha256"]!=w["history_sha256"]:raise ValueError("Previous official identity mismatch")
        w["audited"]=[x for x in w["audited"] if x["cut"]!=r["cut"]]
        w["audited"].append(dict(cut=r["cut"],status=r["status"],level="detailed",section=385,audit_report=PREVIOUS.name,result_hashes=h))
        w["pending_detailed"][r["status"]]-=1
        if w["pending_detailed"][r["status"]]<0:raise ValueError("Duplicate previous audit")
    updated["summary"]=prev["cumulative_summary"]
    if sum(sum(w["pending_detailed"].values()) for w in updated["windows"])!=2:raise ValueError("Previous remaining count mismatch")
    return updated

def select(p):
    pending=sorted({key(w) for w in p["windows"] if sum(w["pending_detailed"].values())},key=lambda k:(k[0],0 if k[1]=="NY_AM" else 1))
    if [list(k) for k in pending]!=SPEC["window_keys"]:raise ValueError("Unexpected selection")
    rows=[w for w in p["windows"] if key(w) in pending]
    if len(rows)!=2 or sum(sum(w["pending_detailed"].values()) for w in rows)!=2:raise ValueError("Unexpected economic scope")
    if any(w["pending_detailed"][FILL] or w["pending_detailed"][RISK]!=1 or w["fills"] for w in rows):raise ValueError("Unexpected risk-only scope")
    return rows

def coverage(p,records,selected):
    expected={(w["lookback_days"],*key(w)):w for w in selected}
    seen=set();counts=Counter();upgrades=0
    for r in records:
        k=(r["lookback_days"],*key(r));w=expected[k];identity=(k,r["cut"])
        if identity in seen or r["status"] not in (FILL,RISK):raise ValueError("Duplicate or invalid audit record")
        seen.add(identity);counts[k,r["status"]]+=1
        if set(r["modes"])!=set(V2_MODES):raise ValueError("Missing management mode")
        if any(not z["arithmetic_exact"] or z["status"]!=r["status"] for z in r["modes"].values()):raise ValueError("Incomplete arithmetic")
        prior=[a for a in w["audited"] if a["cut"]==r["cut"]]
        if prior:
            if len(prior)!=1 or prior[0]["level"]!="compact" or prior[0]["status"]!=r["status"] or prior[0]["result_hashes"]!={m:z["result_sha256"] for m,z in r["modes"].items()}:raise ValueError("Invalid compact upgrade")
            upgrades+=1
    if any(counts[k,s]!=n for k,w in expected.items() for s,n in w["pending_detailed"].items()):raise ValueError("Incomplete coverage")
    summary=dict(p["summary"]);summary["detailed_cases"]+=len(records);summary["compact_only_cases"]-=upgrades;summary["unreviewed_cases"]-=len(records)-upgrades
    summary["pending_detailed"]={s:n-sum(r["status"]==s for r in records) for s,n in summary["pending_detailed"].items()}
    return summary

def close(p,records,selected,reports,c):
    summary=coverage(p,records,selected)
    if summary["detailed_cases"]!=35 or summary["unreviewed_cases"] or summary["compact_only_cases"] or any(summary["pending_detailed"].values()):raise ValueError("Incomplete economic closure")
    rows=deepcopy(p["windows"])
    for r in records:
        w=next(w for w in rows if w["lookback_days"]==r["lookback_days"] and key(w)==key(r))
        if any(a["cut"]==r["cut"] for a in w["audited"]):raise ValueError("Duplicate final case")
        w["audited"].append(dict(cut=r["cut"],status=r["status"],level="detailed",section=386,audit_report=PUBLIC.name,result_hashes={m:z["result_sha256"] for m,z in r["modes"].items()}))
        w["pending_detailed"][r["status"]]-=1
    seen=set();mode_keys=set();counts=Counter();fills=set();risk_sets={5:set(),10:set()};closed=[]
    for w in rows:
        d=str(w["lookback_days"]);ws=reports[w["official_report"]]["windows"]
        original=next(x for x in (ws[d] if isinstance(ws,dict) else ws) if key(x)==key(w))
        if any(w["pending_detailed"].values()) or Counter(a["status"] for a in w["audited"])!=Counter({k:v for k,v in w["expected"].items() if v}):raise ValueError("Incomplete window")
        for a in w["audited"]:
            identity=(w["lookback_days"],a["cut"])
            if identity in seen or a["level"]!="detailed":raise ValueError("Duplicate or incomplete case")
            seen.add(identity);counts[a["status"]]+=1
            h=next(x["results"] for x in original["review_hashes"] if x["cut"]==a["cut"])
            if a["result_hashes"]!=h or set(h)!=set(V2_MODES):raise ValueError("Official hash mismatch")
            for mode in h:mode_keys.add((*identity,mode))
            if a["status"]==FILL:fills.add(identity)
            elif a["status"]==RISK:risk_sets[w["lookback_days"]].add(a["cut"])
            else:raise ValueError("Unknown status")
            closed.append(dict(day=w["day"],session=w["session"],lookback_days=w["lookback_days"],official_report=w["official_report"],**a))
    if counts!={FILL:14,RISK:21} or len(seen)!=35 or len(mode_keys)!=105:raise ValueError("Unexpected closure counts")
    if fills!={(d,f["cut"]) for d in (5,10) for f in c["configurations"][f"v2_{d}_fixed"]["fills"]}:raise ValueError("Fill identity mismatch")
    if len(risk_sets[5])!=10 or len(risk_sets[10])!=11 or risk_sets[5]-risk_sets[10] or risk_sets[10]-risk_sets[5]!={"2026-11-25T01:17:00+00:00"}:raise ValueError("Risk identity mismatch")
    return dict(summary=summary,case_records=sorted(closed,key=lambda x:(x["cut"],x["lookback_days"])),unique_mode_records=len(mode_keys),shared_risk_cuts=sorted(risk_sets[5]&risk_sets[10]),ten_day_only_risk_cuts=sorted(risk_sets[10]-risk_sets[5]),distinct_fill_cuts=sorted({cut for _,cut in fills}))

def build():
    c,a,reports,evidence=inputs();p=json.loads(PRIOR.read_text(encoding="utf-8"))
    if digest(p)!=PRIOR_SHA or p["coverage_sha256"]!=digest(c) or p["audit_sha256"]!=digest(a):raise ValueError("Prior identity mismatch")
    if any(p[k]!=v for k,v in inventory(c,reports,evidence).items()):raise ValueError("Prior inventory mismatch")
    base_sha=digest(p);prev=json.loads(PREVIOUS.read_text(encoding="utf-8"));p=advance(p,prev,reports)
    selected=select(p);m=json.loads(MANIFEST.read_text(encoding="utf-8"));cov=COVERAGE.read_bytes();baseline=sha256(DATA.read_bytes()).hexdigest()
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"] or (m["manifest_sha256"],baseline)!=(c["manifest_sha256"],c["baseline_sha256"]):raise ValueError("Archive mismatch")
    if COHORT["economics"]!=c["economics"] or COHORT["budget_mode"]!=c["budget_mode"]:raise ValueError("Terms mismatch")
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"));records=[];verified=0
    for item in selected:
        days=item["lookback_days"];d=str(days);old=reports[item["official_report"]];ws=old["windows"]
        w=next(w for w in (ws[d] if isinstance(ws,dict) else ws) if key(w)==key(item))
        i,meta=next((i,x) for i,x in enumerate(m["rows"]) if key(x)==key(item));t=restore(private[i],meta)
        o=Observer(day=t.day,session=t.session,feed_id="historical_archive_fixture",contract=COHORT["contract"],input_kind="offline_replay")
        h=history_for(o,raw,days)
        if h is None or h["payload_sha256"]!=w["history_sha256"]:raise ValueError("History mismatch")
        budgets={k:ResearchBudget(c["budget_mode"]) for k in V2_MODES}
        expected={x["cut"]:x["results"] for x in w["review_hashes"]};seen=[];counts=Counter()
        fills={f["cut"]:f for f in w["fills"]["fixed"]}
        for b,v in zip(t.half,t.volume_half,strict=True):
            cut=b.start+timedelta(seconds=30)
            if cut>=t.start+timedelta(minutes=POLICY["opening_window_minutes"]):break
            out=o.ingest(dict(start=b.start,received_at=cut,feed_id=o.config["feed_id"],contract=COHORT["contract"],**{k+"_ticks":ticks(getattr(b,k)) for k in ("open","high","low","close")},volume=v))
            cs=[z for x in out["payload"]["observations"] if x["cadence"]==60 for z in x["candidate_geometry"]]
            if not any("ifvg_first_strict_close" in z["comparators"] for z in cs):continue
            k=cut.isoformat()
            if k not in expected:raise ValueError("Unexpected cut")
            path=[];results={}
            for mode,budget in budgets.items():
                def simulate():
                    return run(output=out,prefix_rows=o.rows,htf_history=h,bars=path,management=mode,policy_version="v2",**c["economics"])
                z=budget.step(cut,simulate)
                if digest(z)!=expected[k][mode]:raise ValueError("Original result mismatch")
                verified+=1;results[mode]=z
            status=results["fixed"]["status"];counts[status]+=1;seen.append(k)
            if any(z["status"]!=status for z in results.values()):raise ValueError("Mode status mismatch")
            if status not in (FILL,RISK):continue
            if any(z["plan"]!=results["fixed"]["plan"] for z in results.values()):raise ValueError("Mode plan mismatch")
            if status==FILL:
                for mode,z in results.items():
                    q=z["scenario"]
                    if dict(cut=k,net_usd=q["net_usd"],reason=q["reason"],break_even_activated=q["break_even_activated"],partial_contracts_filled=q.get("partial_contracts_filled",0))!=fills[k]:raise ValueError("Original fill mismatch")
            fn=(target_audit if fills[k]["reason"]=="target" else stop_audit) if status==FILL else risk_audit
            modes={mode:fn(z,path,c["economics"]) for mode,z in results.items()}
            records.append(dict(day=item["day"],session=item["session"],lookback_days=days,cut=k,status=status,official_report=item["official_report"],history_sha256=h["payload_sha256"],modes=modes))
        if seen!=list(expected) or dict(counts)!=w["counts"]["fixed"]:raise ValueError("Official coverage mismatch")
        print("WINDOW",item["day"],item["session"],days,dict(counts),flush=True)
    closure=close(p,records,selected,reports,c);summary=closure["summary"]
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Archive changed")
    c2,a2,_,_=inputs()
    if c2!=c or a2!=a:raise ValueError("Official closure changed")
    return dict(spec=SPEC,spec_sha256=digest(SPEC),prior_inventory_sha256=base_sha,previous_batch_sha256=digest(prev),coverage_sha256=digest(c),audit_sha256=digest(a),baseline_sha256=baseline,verified_mode_results=verified,records=records,cumulative_summary=summary,economic_closure=closure,official_results_changed=False,independent_evaluation=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    for x in r["records"]:print("AUDIT",x["day"],x["lookback_days"],x["cut"],json.dumps(x["modes"]["fixed"]),flush=True)
    print("SUMMARY",json.dumps(r["cumulative_summary"]),flush=True)
    print("VERIFIED",r["verified_mode_results"],"REPORT_SHA",digest(r),flush=True)
