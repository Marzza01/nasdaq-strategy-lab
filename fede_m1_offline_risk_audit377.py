"""Causal audit of the unique HTF eligibility change, without future execution bars."""
from collections import Counter
from datetime import timedelta
from fractions import Fraction
from hashlib import sha256
import json
from fede_m1_offline_chronological_batch365 import PUBLIC as PRIOR,SPEC as PARENT
from fede_m1_offline_cohort import ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,Observer,ResearchBudget,history_for,ticks,MIN,FLAGS
from fede_m1_offline_bracket import run,V2_MODES
from fede_m1_opening_risk_audit import compact
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_risk_section377_2026-12-12.json"
SPEC=dict(version="M1_RISK_AUDIT_377",parent_sha256=digest(PARENT),
    scope="all_Asia_PM_Nov24_decisions_both_lookbacks_all_modes",source_rule_confirmed=False)

from fede_m1_offline_risk_audit331 import audit as arithmetic
from fede_m1_offline_htf_upgrade373 import FINAL,AUDIT,OUTPUT_REPORTS,audit as closure_audit
from fede_m1_offline_coverage_registry import build as registry
from fede_m1_offline_cohort import POLICY
CUT="2026-11-25T01:17:00+00:00"
RID="1c03495bc945cfe2ac72427ad258c42cf58ae1ce4a45d2274b7f8e307d4d07eb"

def audit(r,bars,terms):
    if r["status"]!="insufficient_risk_budget" or bars or "scenario" in r or "opening_implied_risk_usd_exact" in r:raise ValueError("Not a causal sizing rejection")
    a=arithmetic(r,[],terms);p=r["plan"]
    for k,t in (("equity_usd_exact","equity_usd"),("risk_percent_exact","risk_percent"),("commission_round_trip_usd_exact","commission_round_trip_usd")):
        if Fraction(p[k])!=Fraction(terms[t]):raise ValueError("Terms mismatch")
    if p["slippage_ticks_per_side"]!=terms["slippage_ticks_per_side"]:raise ValueError("Slippage mismatch")
    stop=Fraction(a["stop_distance_ticks"],2);slip=Fraction(terms["slippage_ticks_per_side"]);fee=Fraction(terms["commission_round_trip_usd"])
    return dict(a,plan=p,structural_stop_risk_usd_exact=str(stop),round_trip_slippage_usd_exact=str(slip),round_trip_fee_usd_exact=str(fee),
        shortfall_usd_exact=str(stop+slip+fee-Fraction(p["budget_usd_exact"])),structural_rr_exact=str(Fraction(a["target_distance_ticks"],a["stop_distance_ticks"])),
        structural_stop=r.get("structural_stop"),target_level_id=r.get("target_level_id"),opening_evaluated=False,execution_simulated=False)

def build():
    old=json.loads(PRIOR.read_text(encoding="utf-8"));m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    cov=COVERAGE.read_bytes();baseline=sha256(DATA.read_bytes()).hexdigest()
    if old["spec"]!=PARENT or old["spec_sha256"]!=digest(PARENT):raise ValueError("Prior spec mismatch")
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"]:
        raise ValueError("Archive integrity mismatch")
    if (old["manifest_sha256"],old["baseline_sha256"])!=(m["manifest_sha256"],baseline):raise ValueError("Prior archive mismatch")
    c=json.loads(FINAL.read_text(encoding="utf-8"));a=json.loads(AUDIT.read_text(encoding="utf-8"))
    if c!=registry(reports=OUTPUT_REPORTS) or a!=closure_audit():raise ValueError("Frozen closure changed")
    if next(x["sha256"] for x in c["source_reports"] if x["report"]==PRIOR.name)!=digest(old):raise ValueError("Original report changed")
    changes=[x for x in old["candidate_comparison"]["records"] if x["before_eligible"]!=x["after_eligible"]]
    if len(changes)!=1 or (changes[0]["cut"],changes[0]["record_id"])!=(CUT,RID) or a["transitions"]["excluded_to_eligible"]!=1:raise ValueError("Transition mismatch")
    transition=[];candidate_hashes=0
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"))
    i,meta=next((i,r) for i,r in enumerate(m["rows"]) if (r["day"],r["session"])==("2026-11-24","ASIA_PM"))
    t=restore(private[i],meta);records=[];verified=0
    for days in (5,10):
        w=next(w for w in old["windows"][str(days)] if (w["day"],w["session"])==(meta["day"],meta["session"]))
        if w["status"]!="complete":raise ValueError("Prior incomplete window")
        o=Observer(day=t.day,session=t.session,feed_id="historical_archive_fixture",contract=PARENT["contract"],input_kind="offline_replay")
        h=history_for(o,raw,days)
        if h is None or h["payload_sha256"]!=w["history_sha256"]:raise ValueError("History mismatch")
        budgets={k:ResearchBudget(PARENT["budget_mode"]) for k in V2_MODES}
        expected={x["cut"]:x["results"] for x in w["review_hashes"]}
        seen=[];counts=Counter()
        for b,v in zip(t.half,t.volume_half,strict=True):
            cut=b.start+timedelta(seconds=30)
            if cut>=t.start+timedelta(minutes=POLICY["opening_window_minutes"]):break
            out=o.ingest(dict(start=b.start,received_at=cut,feed_id=o.config["feed_id"],contract=PARENT["contract"],
                **{k+"_ticks":ticks(getattr(b,k)) for k in ("open","high","low","close")},volume=v))
            key=cut.isoformat()
            candidates=[z for x in out["payload"]["observations"] if x["cadence"]==60 for z in x["candidate_geometry"]]
            if not any("ifvg_first_strict_close" in z["comparators"] for z in candidates):continue
            if key not in expected:raise ValueError("Unexpected cut")
            path=[];results={}
            for mode in V2_MODES:
                def simulate():
                    return run(output=out,prefix_rows=o.rows,htf_history=h,bars=path,
                        management=mode,policy_version="v2",**PARENT["economics"])
                r=budgets[mode].step(cut,simulate)
                if digest(r)!=expected[key][mode]:raise ValueError("Original decision hash mismatch")
                verified+=1;results[mode]=r
            if len({r["status"] for r in results.values()})!=1:raise ValueError("Mode status mismatch")
            status=results["fixed"]["status"];counts[status]+=1;seen.append(key)
            field="before" if days==5 else "after"
            rr={x["record_id"]:x for x in results["fixed"]["eligibility"]["results"]}
            matches=[x for x in old["candidate_comparison"]["records"] if x["cut"]==key]
            if set(rr)!={x["record_id"] for x in matches}:raise ValueError("Candidate set mismatch")
            for x in matches:
                if digest(rr[x["record_id"]])!=x[field+"_result_sha256"]:raise ValueError("Candidate hash mismatch")
                candidate_hashes+=1
            if key==CUT:
                transition.append(dict(lookback_days=days,candidate=rr[RID],official_status=status))
            if status=="insufficient_risk_budget":
                if days!=10 or key!=CUT or any(r["record_id"]!=RID for r in results.values()):raise ValueError("Unexpected rejection")
                if any(r["plan"]!=results["fixed"]["plan"] for r in results.values()):raise ValueError("Plan differs by mode")
                records.append(dict(lookback_days=days,cut=key,status=status,
                    modes={k:audit(v,path,PARENT["economics"]) for k,v in results.items()}))

        if seen!=list(expected) or dict(counts)!=w["counts"]["fixed"]:raise ValueError("Decision coverage mismatch")
        print("VERIFIED",days,len(seen),dict(counts),flush=True)
    if len(records)!=1 or len(transition)!=2 or verified!=36:raise ValueError("Unexpected frozen audit coverage")
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Archive changed")
    if c!=registry(reports=OUTPUT_REPORTS) or a!=closure_audit():raise ValueError("Official closure changed")
    return dict(spec=SPEC,spec_sha256=digest(SPEC),prior_report_sha256=digest(old),baseline_sha256=baseline,
        all_original_result_hashes_match=True,verified_mode_results=verified,distinct_audited_risk_cuts=1,candidate_hashes_verified=candidate_hashes,transition=transition,coverage_sha256=digest(c),audit_sha256=digest(a),future_execution_bars_supplied=False,
        records=records,policy_changed=False,independent_evaluation=False,contract_authenticated=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("SPEC",r["spec_sha256"],flush=True)
    for x in r["records"]:print("AUDIT",x["lookback_days"],x["cut"],json.dumps(x["modes"]["fixed"]),flush=True)
    for x in r["records"]:
        print("MANAGEMENT",x["lookback_days"],x["cut"],{k:{f:v.get(f) for f in ("automatic_be_status","partial_status","break_even_activated","partial_contracts_filled")} for k,v in x["modes"].items()},flush=True)
