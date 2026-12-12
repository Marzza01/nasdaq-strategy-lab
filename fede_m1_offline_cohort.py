"""Predeclared exposed archive integration cohort; not independent validation."""
from collections import Counter,defaultdict
from datetime import date,timedelta
from fractions import Fraction
from hashlib import sha256
import json
from fede_m1_offline_session import (ResearchBudget,history_for,MANIFEST,TAPES,COVERAGE,DATA,ROOT,load,restore,Observer,MIN,ticks,FLAGS,POLICY)
from fede_m1_offline_bracket import run,SPEC_SHA256,BE_SPEC_SHA256,PARTIAL_SPEC_SHA256
from fede_2026_bound_context_review import digest
from fede_live_market_calendar import review as calendar

PUBLIC=ROOT/"reports/fede_m1_offline_cohort_section317_2026-12-11.json"
MODES={"fixed":SPEC_SHA256,"auto_be":BE_SPEC_SHA256,"partial_be":PARTIAL_SPEC_SHA256}
SPEC=dict(version="M1_EXPOSED_COHORT_V1",selection="first_two_NY_civil_dates_with_both_manifest_windows_and_calendar_permission",
    nominal_prior_weekdays=5,contract="MNQZ2026",budget_mode="one_each_session",
    modes=MODES,economics=dict(equity_usd="10000",risk_percent="0.5",commission_round_trip_usd="1.50",slippage_ticks_per_side=1),
    equity="fixed_not_compounded",untouched_holdout=False,source_rule_confirmed=False)

def select(rows):
    dates=defaultdict(list)
    for i,r in enumerate(rows):dates[r["day"]].append((i,r))
    chosen=[]
    for d,items in sorted(dates.items()):
        if {r["session"] for _,r in items}!={"NY_AM","ASIA_PM"} or len(items)!=2:continue
        if not all(calendar(date.fromisoformat(d),r["session"],SPEC["contract"])["calendar_permits_observation"] for _,r in items):continue
        chosen.extend(sorted(items,key=lambda x:x[1]["start"]))
        if len(chosen)==4:break
    if len(chosen)!=4:raise ValueError("Insufficient paired dates")
    return chosen

def summary(nets):
    values=[Fraction(str(n)) for n in nets];equity=peak=dd=Fraction(0)
    for n in values:
        equity+=n;peak=max(peak,equity);dd=max(dd,peak-equity)
    return dict(positions=len(values),wins=sum(n>0 for n in values),losses=sum(n<0 for n in values),
        flats=sum(n==0 for n in values),net_usd=float(equity),
        closed_position_drawdown_usd=float(dd),win_rate=float(sum(n>0 for n in values)/len(values)) if values else None)

def replay(t,raw,budgets,*,policy_version="v1",decision_sink=None,nominal_prior_weekdays=5):
    if type(nominal_prior_weekdays) is not int or nominal_prior_weekdays not in (5,10,20):raise ValueError("Unsupported cohort history")
    o=Observer(day=t.day,session=t.session,feed_id="historical_archive_fixture",contract=SPEC["contract"],input_kind="offline_replay")
    if (o.prefix_start,o.start,o.end)!=(t.prefix_start,t.start,t.end):raise ValueError("Tape clock mismatch")
    h=history_for(o,raw,nominal_prior_weekdays)
    if h is None:return dict(day=t.day.isoformat(),session=t.session,status="missing_history",**FLAGS)
    common=Counter();counts={k:Counter() for k in MODES};reasons=Counter();fills={k:[] for k in MODES};hashes=[]
    for b,v in zip(t.half,t.volume_half):
        cut=b.start+timedelta(seconds=30)
        out=o.ingest(dict(start=b.start,received_at=cut,feed_id=o.config["feed_id"],contract=SPEC["contract"],
            **{k+"_ticks":ticks(getattr(b,k)) for k in ("open","high","low","close")},volume=v))
        candidates=[c for x in out["payload"]["observations"] if x["cadence"]==60 for c in x["candidate_geometry"]]
        if not candidates:continue
        common["candidate_cuts"]+=1;common["candidates"]+=len(candidates)
        if cut>=t.start+timedelta(minutes=POLICY["opening_window_minutes"]):
            common["outside_v1_window"]+=1;continue
        if not any("ifvg_first_strict_close" in c["comparators"] for c in candidates):
            common["no_current_strict_close"]+=1;continue
        results={}
        for mode in MODES:
            def simulate():
                return run(output=out,prefix_rows=o.rows,htf_history=h,
                    bars=list(t.minute[(cut-t.prefix_start)//MIN:]),management=mode,policy_version=policy_version,**SPEC["economics"])
            r=budgets[mode].step(cut,simulate)
            counts[mode][r["status"]]+=1;results[mode]=r
            if mode=="fixed":
                for c in r.get("eligibility",{}).get("results",[]):reasons.update(c["exclusions"])
            if r["status"]=="offline_bracket_scenario":
                s=r["scenario"]
                fills[mode].append(dict(cut=cut.isoformat(),net_usd=s["net_usd"],reason=s["reason"],
                    break_even_activated=s["break_even_activated"],partial_contracts_filled=s.get("partial_contracts_filled",0)))
        # Management does not alter eligibility, opening veto, or filled trade count.
        if len({r["status"] for r in results.values()})!=1:raise ValueError("Management changed entry status")
        if results["fixed"]["status"]!="budget_consumed":
            if any(r["eligibility"]!=results["fixed"]["eligibility"] for r in results.values()):
                raise ValueError("Management changed eligibility")
        if decision_sink is not None:
            decision_sink(cut=cut,observer_payload_sha256=out["payload_sha256"],history_sha256=h["payload_sha256"],results=results)
        hashes.append(dict(cut=cut.isoformat(),results={k:digest(r) for k,r in results.items()}))
    if len(o.rows)!=420:raise ValueError("Incomplete replay")
    return dict(day=t.day.isoformat(),session=t.session,status="complete",bars=len(o.rows),
        history_sha256=h["payload_sha256"],history_minutes=len(h["payload"]["minutes"]),
        common=dict(common),fixed_exclusions=dict(reasons),counts={k:dict(v) for k,v in counts.items()},
        fills=fills,review_hashes=hashes,**FLAGS)

def build():
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));cov=COVERAGE.read_bytes();c=json.loads(cov)
    baseline=sha256(DATA.read_bytes()).hexdigest()
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=c["baseline_sha256"]:
        raise ValueError("Input identity mismatch")
    selected=select(m["rows"])
    print("FROZEN COHORT "+str([(r["day"],r["session"]) for _,r in selected]),flush=True)
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"))
    budgets={k:ResearchBudget(SPEC["budget_mode"]) for k in MODES};rows=[]
    for i,meta in selected:
        r=replay(restore(private[i],meta),raw,budgets);rows.append(r)
        print("WINDOW "+r["day"]+" "+r["session"]+" "+r["status"]+" "+str(r.get("counts")),flush=True)
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Baseline changed")
    complete=[r for r in rows if r["status"]=="complete"]
    return dict(spec=SPEC,spec_sha256=digest(SPEC),manifest_sha256=m["manifest_sha256"],baseline_sha256=baseline,
        selected_windows=len(rows),complete_windows=len(complete),windows=rows,
        summaries={k:summary([f["net_usd"] for r in complete for f in r["fills"][k]]) for k in MODES},
        source_contract_authenticated=False,receipt_clock_simulated=True,independent_evaluation=False,
        live_feed_connected=False,demo_connected=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:r[k] for k in ("spec_sha256","selected_windows","complete_windows","summaries")},indent=2))
