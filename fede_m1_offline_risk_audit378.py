"""Independent arithmetic and stop-path audit of section362 Asia decisions."""
from collections import Counter
from datetime import timedelta
from fractions import Fraction
from hashlib import sha256
import json
from fede_m1_offline_chronological_batch362 import PUBLIC as PRIOR,SPEC as PARENT
from fede_m1_offline_cohort import ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,Observer,ResearchBudget,history_for,ticks,MIN,FLAGS
from fede_m1_offline_bracket import run,V2_MODES
from fede_m1_opening_risk_audit import compact
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_risk_section378_2026-12-12.json"
SPEC=dict(version="M1_RISK_AUDIT_378",parent_sha256=digest(PARENT),
    scope="all_Asia_PM_Nov18_decisions_both_lookbacks_all_modes",source_rule_confirmed=False)

from fede_m1_offline_risk_audit331 import audit as stop_audit
from fede_m1_offline_htf_upgrade373 import FINAL,AUDIT,OUTPUT_REPORTS,audit as closure_audit
from fede_m1_offline_coverage_registry import build as registry
from fede_m1_offline_cohort import POLICY
CUT="2026-11-19T01:11:00+00:00"

def audit(r,bars,terms):
    if r["status"]!="offline_bracket_scenario":raise ValueError("Expected stop scenario")
    p=r["plan"];s=r["scenario"];a=stop_audit(r,bars,terms)
    for k,t in (("equity_usd_exact","equity_usd"),("risk_percent_exact","risk_percent"),("commission_round_trip_usd_exact","commission_round_trip_usd")):
        if Fraction(p[k])!=Fraction(terms[t]):raise ValueError("Terms mismatch")
    if p["slippage_ticks_per_side"]!=terms["slippage_ticks_per_side"]:raise ValueError("Slippage mismatch")
    side=p["side"];n=p["contracts"];slip=p["slippage_ticks_per_side"]
    entry=ticks(s["entry_price"]);ex=ticks(s["exit_price"]);opening=ticks(bars[0].open)
    raw_exit=ex+side*slip
    raw_gross=Fraction(side*(raw_exit-opening)*n,2)
    slip_cost=Fraction(2*slip*n,2)
    if raw_gross-slip_cost!=Fraction(str(s["gross_after_slippage_usd"])):raise ValueError("Slippage reconciliation mismatch")
    return dict(a,plan=p,opening_ticks=opening,entry_ticks=entry,exit_ticks=ex,raw_exit_ticks=raw_exit,
        raw_gross_usd_exact=str(raw_gross),slippage_cost_usd_exact=str(slip_cost),
        structural_rr_exact=str(Fraction(a["target_distance_ticks"],a["stop_distance_ticks"])),
        automatic_be_review=r.get("automatic_be_review"),partial_review=r.get("partial_review"),
        entry_bar_start=s["entry_bar_start"],exit_bar_start=s["exit_bar_start"],
        structural_stop=r.get("structural_stop"),target_level_id=r.get("target_level_id"))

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
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"))
    i,meta=next((i,r) for i,r in enumerate(m["rows"]) if (r["day"],r["session"])==("2026-11-18","ASIA_PM"))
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
            path=list(t.minute[(cut-t.prefix_start)//MIN:]);results={}
            for mode in V2_MODES:
                def simulate():
                    return run(output=out,prefix_rows=o.rows,htf_history=h,bars=path,
                        management=mode,policy_version="v2",**PARENT["economics"])
                r=budgets[mode].step(cut,simulate)
                if digest(r)!=expected[key][mode]:raise ValueError("Original decision hash mismatch")
                verified+=1;results[mode]=r
            if len({r["status"] for r in results.values()})!=1:raise ValueError("Mode status mismatch")
            status=results["fixed"]["status"];counts[status]+=1;seen.append(key)
            if status=="offline_bracket_scenario":
                if key!=CUT:raise ValueError("Unexpected fill")
                for mode,r in results.items():
                    q=r["scenario"]
                    if w["fills"][mode]!=[dict(cut=key,net_usd=q["net_usd"],reason=q["reason"],break_even_activated=q["break_even_activated"],partial_contracts_filled=q.get("partial_contracts_filled",0))]:raise ValueError("Original fill mismatch")
                if any(r["plan"]!=results["fixed"]["plan"] for r in results.values()):raise ValueError("Plan differs by mode")
                records.append(dict(lookback_days=days,cut=key,status=status,
                    modes={k:audit(v,path,PARENT["economics"]) for k,v in results.items()}))

        if seen!=list(expected) or dict(counts)!=w["counts"]["fixed"]:raise ValueError("Decision coverage mismatch")
        print("VERIFIED",days,len(seen),dict(counts),flush=True)
    if len(records)!=2 or verified!=42:raise ValueError("Unexpected frozen audit coverage")
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Archive changed")
    if c!=registry(reports=OUTPUT_REPORTS) or a!=closure_audit():raise ValueError("Official closure changed")
    return dict(spec=SPEC,spec_sha256=digest(SPEC),prior_report_sha256=digest(old),baseline_sha256=baseline,
        all_original_result_hashes_match=True,verified_mode_results=verified,distinct_audited_risk_cuts=1,coverage_sha256=digest(c),audit_sha256=digest(a),
        records=records,policy_changed=False,independent_evaluation=False,contract_authenticated=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("SPEC",r["spec_sha256"],flush=True)
    for x in r["records"]:print("AUDIT",x["lookback_days"],x["cut"],json.dumps(x["modes"]["fixed"]),flush=True)
    for x in r["records"]:
        print("MANAGEMENT",x["lookback_days"],x["cut"],{k:{f:v.get(f) for f in ("automatic_be_status","partial_status","break_even_activated","partial_contracts_filled")} for k,v in x["modes"].items()},flush=True)
