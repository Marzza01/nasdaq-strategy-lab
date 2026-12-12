"""Frozen economic audit inventory; no new simulations or source promotion."""
from collections import Counter
from fractions import Fraction
import json
from fede_m1_offline_htf_upgrade373 import FINAL,AUDIT,OUTPUT_REPORTS,audit
from fede_m1_offline_coverage_registry import build as registry,key
from fede_m1_offline_cohort import ROOT,FLAGS
from fede_m1_offline_bracket import V2_MODES
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_economic_inventory_section379_2026-12-12.json"
FILES=((320,"fede_m1_opening_risk_audit_section320_2026-12-11.json","compact"),
       (331,"fede_m1_offline_risk_section331_2026-12-11.json","detailed"),
       (377,"fede_m1_offline_risk_section377_2026-12-12.json","detailed"),
       (378,"fede_m1_offline_risk_section378_2026-12-12.json","detailed"))
RISK="insufficient_risk_budget"
FILL="offline_bracket_scenario"
STATUSES={"no_eligible_scenario","budget_consumed",RISK,FILL}
SPEC=dict(version="M1_ECONOMIC_INVENTORY_379",scope="all_registered_V2_economic_decisions",lookbacks=[5,10],prior_audits=[n for n,_,_ in FILES],diagnostic_blocked_cases_separate=True,source_rule_confirmed=False)

def inventory(c,reports,evidence):
    refs={x["report"]:x["sha256"] for x in c["source_reports"]}
    if len(refs)!=len(c["source_reports"]):raise ValueError("Duplicate report")
    cases={};official={};totals={d:Counter() for d in ("5","10")};fills={d:[] for d in totals}
    for w in c["windows"]:
        if not w["calendar_eligible"]:continue
        for d in totals:
            name=w["evidence"]["v2_"+d]["report"];r=reports[name]
            if digest(r)!=refs[name]:raise ValueError("Official report changed")
            ws=r["windows"];found=[x for x in (ws[d] if isinstance(ws,dict) else ws) if key(x)==key(w)]
            if len(found)!=1:raise ValueError("Window identity mismatch")
            v=found[0];counts=v["counts"]["fixed"]
            if v["status"]!="complete" or set(counts)-STATUSES or any(v["counts"][m]!=counts for m in V2_MODES):raise ValueError("Unknown status or mode mismatch")
            review={x["cut"]:x["results"] for x in v["review_hashes"]}
            if len(review)!=len(v["review_hashes"]) or sum(counts.values())!=len(review) or any(set(h)!=set(V2_MODES) for h in review.values()):raise ValueError("Decision coverage mismatch")
            if any(v["fills"][m]!=v["fills"]["fixed"] for m in V2_MODES) or len(v["fills"]["fixed"])!=counts.get(FILL,0):raise ValueError("Fill mismatch")
            totals[d].update(counts)
            fills[d].extend(dict(day=w["day"],session=w["session"],**f) for f in v["fills"]["fixed"])
            if not counts.get(FILL,0) and not counts.get(RISK,0):continue
            k=(d,*key(w))
            cases[k]=dict(lookback_days=int(d),day=w["day"],session=w["session"],official_report=name,official_report_sha256=refs[name],
                history_sha256=v["history_sha256"],decision_cuts=len(review),expected={s:counts.get(s,0) for s in (FILL,RISK)},fills=v["fills"]["fixed"],audited=[])
            for cut,h in review.items():
                if (d,cut) in official:raise ValueError("Duplicate official cut")
                official[d,cut]=(k,h)
    for d,counts in totals.items():
        if sum(counts.values())!=c["configurations"]["v2_"+d+"_fixed"]["decisions"]:raise ValueError("Registry count mismatch")
        if sorted(fills[d],key=lambda x:x["cut"])!=c["configurations"]["v2_"+d+"_fixed"]["fills"]:raise ValueError("Registry fill mismatch")
    seen=set();audit_refs=[]
    for section,name,level in FILES:
        r=evidence[name]
        if any(r[k] is not False for k in FLAGS):raise ValueError("Source promotion")
        original=r["followup_sha256"] if section==320 else r["prior_report_sha256"]
        if original not in refs.values():raise ValueError("Audit not bound to official report")
        if section!=320 and (r["spec_sha256"]!=digest(r["spec"]) or r["baseline_sha256"]!=c["baseline_sha256"]):raise ValueError("Audit identity mismatch")
        if section==320:
            if not r["all_prior_result_hashes_match"] or r["economics"]!=c["economics"]:raise ValueError("Compact audit mismatch")
            rows=[dict(lookback_days=5,cut=x["cut"],status=x["results"]["fixed"]["status"],modes=x["results"]) for x in r["decisions"] if x["results"]["fixed"]["status"] in (FILL,RISK)]
        else:
            if not r["all_original_result_hashes_match"]:raise ValueError("Unverified audit")
            rows=r["records"]
        for row in rows:
            d=str(row["lookback_days"]);cut=row["cut"];status=row["status"]
            if (d,cut) in seen or status not in (FILL,RISK):raise ValueError("Duplicate or unknown audit case")
            seen.add((d,cut));k,h=official[d,cut];case=cases[k];modes=row["modes"]
            if set(modes)!=set(V2_MODES) or any(modes[m]["result_sha256"]!=h[m] or modes[m]["status"]!=status for m in V2_MODES):raise ValueError("Audited result hash mismatch")
            for m,z in modes.items():
                unit=Fraction(z["risk_per_contract_usd_exact"]);cap=Fraction(z["budget_usd_exact"]);n=z["contracts"]
                if n!=cap//unit or Fraction(z["planned_total_risk_usd_exact"])!=n*unit:raise ValueError("Audited arithmetic mismatch")
                if status==RISK and (n!=0 or "net_usd" in z):raise ValueError("Invalid rejected case")
                if status==FILL:
                    f=next(x for x in case["fills"] if x["cut"]==cut)
                    if n<1 or (z["net_usd"],z["exit_reason"],z["break_even_activated"],z["partial_contracts_filled"])!=(f["net_usd"],f["reason"],f["break_even_activated"],f["partial_contracts_filled"]):raise ValueError("Audited fill mismatch")
                    if level=="detailed" and (not z["stop_path_verified"] or not z["arithmetic_exact"]):raise ValueError("Missing detailed stop proof")
                elif level=="detailed" and (not z["arithmetic_exact"] or not z["opening_path_not_needed"]):raise ValueError("Missing detailed risk proof")
            case["audited"].append(dict(cut=cut,status=status,level=level,section=section,audit_report=name,result_hashes=h))
        audit_refs.append(dict(section=section,report=name,sha256=digest(r),economic_cases=len(rows)))
    summary={d:dict(totals[d]) for d in totals};levels=Counter();remaining=Counter()
    for case in cases.values():
        for status,n in case["expected"].items():
            found=[x for x in case["audited"] if x["status"]==status]
            if len(found)>n:raise ValueError("Audit count exceeds official")
            for x in found:levels[x["level"]]+=1
            remaining[status]+=n-sum(x["level"]=="detailed" for x in found)
        case["pending_detailed"]={s:n-sum(x["status"]==s and x["level"]=="detailed" for x in case["audited"]) for s,n in case["expected"].items()}
    return dict(status_counts=summary,windows=sorted(cases.values(),key=lambda w:(w["day"],w["session"],w["lookback_days"])),
        audit_reports=audit_refs,summary=dict(economic_cases=sum(totals[d][s] for d in totals for s in (RISK,FILL)),detailed_cases=levels["detailed"],
        compact_only_cases=levels["compact"],unreviewed_cases=sum(remaining.values())-levels["compact"],pending_detailed=dict(remaining),
        unique_economic_windows=len({(k[1],k[2]) for k in cases}),mode_results_required=3*sum(totals[d][s] for d in totals for s in (RISK,FILL))))

def inputs():
    c=json.loads(FINAL.read_text(encoding="utf-8"));a=json.loads(AUDIT.read_text(encoding="utf-8"))
    if c!=registry(reports=OUTPUT_REPORTS) or a!=audit():raise ValueError("Frozen closure changed")
    reports={x["report"]:json.loads((ROOT/"reports"/x["report"]).read_text(encoding="utf-8")) for x in c["source_reports"]}
    evidence={name:json.loads((ROOT/"reports"/name).read_text(encoding="utf-8")) for _,name,_ in FILES}
    return c,a,reports,evidence

def build():
    c,a,reports,evidence=inputs()
    out=inventory(c,reports,evidence)
    if out["summary"]["economic_cases"]!=35 or out["summary"]["mode_results_required"]!=105:raise ValueError("Unexpected frozen inventory")
    return dict(spec=SPEC,spec_sha256=digest(SPEC),coverage_sha256=digest(c),audit_sha256=digest(a),**out,official_results_changed=False,independent_evaluation=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("SUMMARY",json.dumps(r["summary"]),flush=True)
    print("TOTALS",json.dumps(r["status_counts"]),flush=True)
    for w in r["windows"]:print("WINDOW",w["day"],w["session"],w["lookback_days"],w["expected"],w["pending_detailed"],flush=True)
    print("REPORT_SHA",digest(r),flush=True)
