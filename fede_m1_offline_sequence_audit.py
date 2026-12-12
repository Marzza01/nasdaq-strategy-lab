"""Reconstruct section327 opening sequence exclusions without changing V2."""
from collections import Counter
from datetime import timedelta
from hashlib import sha256
import json
from fede_m1_offline_lookback_extension import PUBLIC as PRIOR,SPEC as PARENT
from fede_m1_offline_cohort import ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,Observer,ResearchBudget,history_for,ticks,MIN,FLAGS
from fede_m1_offline_bracket import run
from fede_2026_model_review_contract import observer_m1_review
from fede_m1_opening_diagnostic import sequence
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_sequence_section328_2026-12-11.json"
SPEC=dict(version="M1_OPENING_SEQUENCE_AUDIT_328",parent_sha256=digest(PARENT),
    nominal_prior_weekdays=5,scope="all_fixed_decisions_in_section327",source_rule_confirmed=False)

def audit_candidate(row,decision):
    if row["record_id"]!=decision["record_id"]:raise ValueError("Candidate mismatch")
    result=sequence(row)
    failed="opening_sequence_missing" in decision["exclusions"]
    if failed and result["category"] in ("weak_sequence_present","missing_expanded_context"):
        raise ValueError("Opening exclusion contradicted by geometry")
    if failed and result["weak_pairs"]:raise ValueError("Unexpected weak pairs")
    return dict(record_id=row["record_id"],sequence_excluded=failed,
        sequence_only=decision["exclusions"]==["opening_sequence_missing"],
        exclusions=decision["exclusions"],diagnostic=result)

def build():
    old=json.loads(PRIOR.read_text(encoding="utf-8"))
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));cov=COVERAGE.read_bytes()
    baseline=sha256(DATA.read_bytes()).hexdigest()
    if old["spec"]!=PARENT or old["spec_sha256"]!=digest(PARENT):raise ValueError("Prior spec mismatch")
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"]:
        raise ValueError("Archive integrity mismatch")
    if (old["manifest_sha256"],old["baseline_sha256"])!=(m["manifest_sha256"],baseline):raise ValueError("Prior archive mismatch")
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"))
    budget=ResearchBudget(PARENT["budget_mode"]);records=[];checked=0;blocked=0
    comparison={(r["cut"],r["record_id"]):r for r in old["candidate_comparison"]["records"]}
    seen_comparison=set()
    for w in old["windows"]["5"]:
        if w["status"]!="complete":raise ValueError("Incomplete prior window")
        i,meta=next((i,r) for i,r in enumerate(m["rows"]) if (r["day"],r["session"])==(w["day"],w["session"]))
        t=restore(private[i],meta)
        o=Observer(day=t.day,session=t.session,feed_id="historical_archive_fixture",contract=PARENT["contract"],input_kind="offline_replay")
        h=history_for(o,raw,SPEC["nominal_prior_weekdays"])
        if h is None or h["payload_sha256"]!=w["history_sha256"]:raise ValueError("History mismatch")
        expected={r["cut"]:r["results"]["fixed"] for r in w["review_hashes"]}
        seen=[]
        for b,v in zip(t.half,t.volume_half,strict=True):
            cut=b.start+timedelta(seconds=30)
            out=o.ingest(dict(start=b.start,received_at=cut,feed_id=o.config["feed_id"],contract=PARENT["contract"],
                **{k+"_ticks":ticks(getattr(b,k)) for k in ("open","high","low","close")},volume=v))
            key=cut.isoformat()
            if key not in expected:continue
            def simulate():
                return run(output=out,prefix_rows=o.rows,htf_history=h,
                    bars=list(t.minute[(cut-t.prefix_start)//MIN:]),management="fixed",policy_version="v2",**PARENT["economics"])
            result=budget.step(cut,simulate)
            if digest(result)!=expected[key]:raise ValueError("Prior fixed decision changed")
            seen.append(key);checked+=1
            if result["status"]=="budget_consumed":
                blocked+=1
            else:
                rows=observer_m1_review(out,prefix_rows=o.rows,htf_history=h)
                by_id={r["record_id"]:r for r in rows}
                decisions=result["eligibility"]["results"]
                if len(by_id)!=len(rows) or set(by_id)!={c["record_id"] for c in decisions}:raise ValueError("Review identity mismatch")
                for c in decisions:
                    rid=c["record_id"];pair=(key,rid)
                    x=comparison[pair]
                    if x["before_eligible"]!=c["scenario_eligible"]:raise ValueError("Eligibility mismatch")
                    if "opening_sequence_missing" in x["removed_exclusions"] or "opening_sequence_missing" in x["added_exclusions"]:
                        raise ValueError("Opening sequence changed across lookbacks")
                    seen_comparison.add(pair)
                    records.append(dict(day=w["day"],session=w["session"],cut=key,**audit_candidate(by_id[rid],c)))
            if len(seen)==len(expected):break
        if seen!=list(expected):raise ValueError("Decision coverage mismatch")
        print("WINDOW",w["day"],w["session"],"verified",len(seen),flush=True)
    if seen_comparison!=set(comparison):raise ValueError("Candidate comparison coverage mismatch")
    failed=[r for r in records if r["sequence_excluded"]]
    if len(failed)!=old["matched_metrics"]["5"]["overlapping_candidate_exclusions"]["opening_sequence_missing"]:raise ValueError("Exclusion count mismatch")
    if blocked!=len(old["candidate_comparison"]["unpaired_budget_cuts"]):raise ValueError("Budget count mismatch")
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Archive changed")
    cats=Counter(r["diagnostic"]["category"] for r in failed);pairs=Counter()
    for r in failed:pairs.update(r["diagnostic"]["pair_failures"])
    return dict(spec=SPEC,spec_sha256=digest(SPEC),prior_report_sha256=digest(old),baseline_sha256=baseline,
        fixed_decision_hashes_verified=checked,budget_blocked_cuts=blocked,reviewed_candidates=len(records),
        sequence_excluded_candidates=len(failed),sequence_only_candidates=sum(r["sequence_only"] for r in failed),
        failure_categories=dict(cats),overlapping_pair_failures=dict(pairs),
        failed_pair_count=sum(r["diagnostic"]["pair_count"] for r in failed),
        exclusions_unchanged_between_lookbacks=True,records=records,policy_changed=False,independent_evaluation=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:v for k,v in r.items() if k!="records"},indent=2),flush=True)
