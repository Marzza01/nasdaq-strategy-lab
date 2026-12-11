"""Reconstruct the conditional historical followup and expose compact risk evidence.
No policy changes, raw bars in reports, or source certification.
"""
from datetime import timedelta
from fractions import Fraction
from hashlib import sha256
import json
from fede_m1_opening_diagnostic_followup import PUBLIC as FOLLOWUP
from fede_m1_opening_diagnostic import PUBLIC as DIAG
from fede_m1_offline_cohort import (ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,Observer,
    history_for,ticks,ResearchBudget,FLAGS,MIN,SPEC as COHORT)
from fede_m1_offline_bracket import run,V2_MODES
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_opening_risk_audit_section320_2026-12-11.json"

def compact(r):
    out=dict(status=r["status"],result_sha256=digest(r))
    if "plan" not in r:return out
    p=r["plan"]
    if digest(p)!=r["plan_sha256"]:raise ValueError("Plan hash mismatch")
    unit=Fraction(p["planned_risk_per_contract_usd_exact"])
    budget=Fraction(p["budget_usd_exact"])
    n=p["contracts"]
    if n!=budget//unit or Fraction(p["planned_total_risk_usd_exact"])!=n*unit:
        raise ValueError("Risk size mismatch")
    out.update(contracts=n,budget_usd_exact=str(budget),risk_per_contract_usd_exact=str(unit),
        planned_total_risk_usd_exact=str(n*unit),plan_sha256=r["plan_sha256"],
        stop_distance_ticks=p["side"]*(p["decision_close_ticks"]-p["stop_ticks"]),
        target_distance_ticks=p["side"]*(p["target_ticks"]-p["decision_close_ticks"]))
    if "declared_risk_review" in r:
        q=r["declared_risk_review"]
        if not q["planned_risk_within_cap"] or q["planned_total_risk_usd_exact"]!=str(n*unit):
            raise ValueError("Independent risk arithmetic mismatch")
        out["declared_risk_review_matches"]=True
    if "opening_implied_risk_usd_exact" in r:
        out["opening_implied_risk_usd_exact"]=r["opening_implied_risk_usd_exact"]
    if "automatic_be_review" in r:out["automatic_be_status"]=r["automatic_be_review"]["status"]
    if "partial_review" in r:out["partial_status"]=r["partial_review"]["status"]
    if "scenario" in r:
        s=r["scenario"]
        gross=Fraction(str(s["gross_after_slippage_usd"]))
        fee=Fraction(str(s["commission_round_trip_usd"]))
        net=Fraction(str(s["net_usd"]))
        if gross-fee!=net or s["contracts"]!=n:raise ValueError("Scenario economics mismatch")
        out.update(exit_reason=s["reason"],exit_bar_end=s["exit_bar_end"],
            gross_usd=float(gross),commission_usd=float(fee),net_usd=float(net),
            break_even_activated=s["break_even_activated"],partial_contracts_filled=s.get("partial_contracts_filled",0))
    return out

def build():
    f=json.loads(FOLLOWUP.read_text(encoding="utf-8"));d=json.loads(DIAG.read_text(encoding="utf-8"))
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));cov=COVERAGE.read_bytes()
    baseline=sha256(DATA.read_bytes()).hexdigest()
    if f["diagnostic_sha256"]!=digest(d) or f["modes"]!=V2_MODES or f["economics"]!=COHORT["economics"] or f["budget_mode"]!=COHORT["budget_mode"]:
        raise ValueError("Followup binding mismatch")
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"]:
        raise ValueError("Input integrity mismatch")
    if (d["manifest_sha256"],d["baseline_sha256"])!=(m["manifest_sha256"],baseline):raise ValueError("Diagnostic data mismatch")
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"));rows=[]
    budgets={k:ResearchBudget(f["budget_mode"]) for k in V2_MODES}
    for w in f["windows"]:
        matches=[(i,r) for i,r in enumerate(m["rows"]) if (r["day"],r["session"])==(w["day"],w["session"])]
        if len(matches)!=1:raise ValueError("Window mismatch")
        i,meta=matches[0];t=restore(private[i],meta)
        o=Observer(day=t.day,session=t.session,feed_id="historical_archive_fixture",contract=d["spec"]["contract"],input_kind="offline_replay")
        h=history_for(o,raw,d["spec"]["nominal_prior_weekdays"])
        if h is None or h["payload_sha256"]!=w["history_sha256"]:raise ValueError("History mismatch")
        expected={x["cut"]:x["results"] for x in w["review_hashes"]};seen=[]
        for b,v in zip(t.half,t.volume_half,strict=True):
            cut=b.start+timedelta(seconds=30)
            out=o.ingest(dict(start=b.start,received_at=cut,feed_id=o.config["feed_id"],contract=o.config["contract"],
                **{k+"_ticks":ticks(getattr(b,k)) for k in ("open","high","low","close")},volume=v))
            key=cut.isoformat()
            if key not in expected:continue
            results={}
            for mode in V2_MODES:
                def simulate():
                    return run(output=out,prefix_rows=o.rows,htf_history=h,bars=list(t.minute[(cut-t.prefix_start)//MIN:]),
                        management=mode,policy_version="v2",**f["economics"])
                r=budgets[mode].step(cut,simulate)
                if digest(r)!=expected[key][mode]:raise ValueError("Prior result changed")
                results[mode]=compact(r)
            seen.append(key);rows.append(dict(cut=key,results=results))
            if len(seen)==len(expected):break
        if seen!=list(expected):raise ValueError("Decision cut mismatch")
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Baseline changed")
    return dict(scope="conditional exposed historical replay integrity and risk audit",
        followup_sha256=digest(f),diagnostic_sha256=digest(d),all_prior_result_hashes_match=True,
        economics=f["economics"],decisions=rows,independent_evaluation=False,
        contract_authenticated=False,receipt_clock_simulated=True,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2),flush=True)
