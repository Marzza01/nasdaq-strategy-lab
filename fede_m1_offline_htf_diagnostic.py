"""Reconstruct exposed cohort HTF insufficiency; no policy or execution changes."""
from collections import Counter
from datetime import datetime,timedelta
from hashlib import sha256
import json
from fede_m1_offline_cohort_journal import PUBLIC as PRIOR,SPEC as PARENT
from fede_m1_offline_cohort import ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,Observer,ResearchBudget,history_for,ticks,MIN,FLAGS
from fede_m1_offline_bracket import run
from fede_2026_model_review_contract import validate_htf_history
from fede_2026_htf_session_continuity import inspect
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_htf_diagnostic_section325_2026-12-11.json"
SPEC=dict(version="M1_HTF_DIAGNOSTIC_325",parent_sha256=digest(PARENT),days=[5,10,20],
    timeframes=[15,60,240],anchor="session18",pivot_width=1,neighbor_policy="within_session",
    compare_only=True,source_rule_confirmed=False)

def variants(parts,cut):
    return {str(tf):inspect(parts,tf,1,"session18",cut,False) for tf in SPEC["timeframes"]}

def compact(v):
    return {k:{f:x[f] for f in ("state","completed_buckets","confirmed_highs","confirmed_lows")} for k,x in v.items()}

def diagnose(base,alternatives):
    missing=[k for k,v in base.items() if v["state"]=="insufficient"]
    for k,v in base.items():
        if (v["state"]=="insufficient")!=(v["confirmed_highs"]<2 or v["confirmed_lows"]<2):
            raise ValueError("Unexpected pivot sufficiency")
    return dict(missing_timeframes=missing,missing_pivot_types={
        k:[name for name in ("highs","lows") if base[k]["confirmed_"+name]<2] for k in missing},
        recovered={str(d):None if v is None else all(x["state"]!="insufficient" for x in v.values())
                   for d,v in alternatives.items()})

def build():
    old=json.loads(PRIOR.read_text(encoding="utf-8"));m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    cov=COVERAGE.read_bytes();baseline=sha256(DATA.read_bytes()).hexdigest()
    if old["spec"]!=PARENT or old["spec_sha256"]!=digest(PARENT):raise ValueError("Prior spec mismatch")
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"]:
        raise ValueError("Archive integrity mismatch")
    if (old["manifest_sha256"],old["baseline_sha256"])!=(m["manifest_sha256"],baseline):raise ValueError("Prior archive mismatch")
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"))
    budget=ResearchBudget(PARENT["budget_mode"]);rows=[];checked=0
    for w in old["windows"]:
        if w["status"]!="complete":continue
        i,meta=next((i,r) for i,r in enumerate(m["rows"]) if (r["day"],r["session"])==(w["day"],w["session"]))
        t=restore(private[i],meta)
        o=Observer(day=t.day,session=t.session,feed_id="historical_archive_fixture",contract=PARENT["contract"],input_kind="offline_replay")
        histories={d:history_for(o,raw,d) for d in SPEC["days"]}
        if histories[5] is None or histories[5]["payload_sha256"]!=w["history_sha256"]:raise ValueError("Baseline history mismatch")
        expected={r["cut"]:r["results"]["fixed"] for r in w["review_hashes"]}
        seen=[]
        for b,v in zip(t.half,t.volume_half,strict=True):
            cut=b.start+timedelta(seconds=30)
            out=o.ingest(dict(start=b.start,received_at=cut,feed_id=o.config["feed_id"],contract=PARENT["contract"],
                **{k+"_ticks":ticks(getattr(b,k)) for k in ("open","high","low","close")},volume=v))
            key=cut.isoformat()
            if key not in expected:continue
            def simulate():
                return run(output=out,prefix_rows=o.rows,htf_history=histories[5],
                    bars=list(t.minute[(cut-t.prefix_start)//MIN:]),management="fixed",policy_version="v2",**PARENT["economics"])
            result=budget.step(cut,simulate)
            if digest(result)!=expected[key]:raise ValueError("Prior fixed result changed")
            seen.append(key);checked+=1
            candidates=result.get("eligibility",{}).get("results",[])
            failed=[c for c in candidates if "htf_context_insufficient" in c["exclusions"]]
            if failed:
                vs={}
                current=[dict(timestamp=b.start,open=b.open,high=b.high,low=b.low,close=b.close)
                         for b in t.minute if b.start+MIN<=cut]
                for d,h in histories.items():
                    if h is None:vs[d]=None;continue
                    parts,plan=validate_htf_history(h,config_sha256=o.config_sha256,input_kind="offline_replay",
                        feed_id=o.config["feed_id"],contract=PARENT["contract"],origin=t.prefix_start,cut=cut)
                    parts[-1].extend(current)
                    vs[d]=compact(variants(parts,cut))
                state=[vs[5][str(tf)]["state"] for tf in SPEC["timeframes"]]
                if any(c["htf_states"]!=state for c in failed):raise ValueError("HTF comparator mismatch")
                info=diagnose(vs[5],{d:vs[d] for d in (10,20)})
                # V2 also uses this exclusion when the candidate has no valid ladder side.
                # If all states are sufficient, that is necessarily the non-pivot branch.
                if not info["missing_timeframes"]:
                    info["recovered"]={str(d):None for d in (10,20)}
                info["cause"]="pivot_deficit_present" if info["missing_timeframes"] else "invalid_or_missing_candidate_side"
                rows.append(dict(day=w["day"],session=w["session"],cut=key,
                    candidate_count=len(failed),htf_only_candidates=sum(c["exclusions"]==["htf_context_insufficient"] for c in failed),
                    candidate_ids=[c["record_id"] for c in failed],variants_by_days=vs,**info))
            if len(seen)==len(expected):break
        if seen!=list(expected):raise ValueError("Decision coverage mismatch")
        print("WINDOW",w["day"],w["session"],"decisions",len(seen),"HTF cuts",sum(r["day"]==w["day"] and r["session"]==w["session"] for r in rows),flush=True)
    if sum(r["candidate_count"] for r in rows)!=old["overlapping_candidate_exclusions"].get("htf_context_insufficient",0):
        raise ValueError("Exclusion total mismatch")
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Archive changed")
    missing=Counter();types=Counter()
    for r in rows:
        for tf in r["missing_timeframes"]:missing[tf]+=r["candidate_count"]
        for tf,names in r["missing_pivot_types"].items():
            for n in names:types[tf+"m_"+n]+=r["candidate_count"]
    return dict(spec=SPEC,spec_sha256=digest(SPEC),prior_report_sha256=digest(old),baseline_sha256=baseline,
        fixed_decision_hashes_verified=checked,affected_cuts=len(rows),affected_candidates=sum(r["candidate_count"] for r in rows),
        htf_only_candidates=sum(r["htf_only_candidates"] for r in rows),missing_timeframes=dict(missing),missing_pivot_types=dict(types),
        pivot_deficit_candidates=sum(r["candidate_count"] for r in rows if r["missing_timeframes"]),
        side_only_candidates=sum(r["candidate_count"] for r in rows if not r["missing_timeframes"]),
        lookbacks={str(d):dict(available_cuts=sum(r["recovered"][str(d)] is not None for r in rows),
            recovered_cuts=sum(r["recovered"][str(d)] is True for r in rows),
            recovered_candidates=sum(r["candidate_count"] for r in rows if r["recovered"][str(d)] is True)) for d in (10,20)},
        rows=rows,policy_changed=False,independent_evaluation=False,**FLAGS)

if __name__=="__main__":
    r=build()
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:v for k,v in r.items() if k!="rows"},indent=2),flush=True)
