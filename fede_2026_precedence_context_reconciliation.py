"""Join bounded local market chronology to unresolved source opportunity history."""
from datetime import datetime,time
from hashlib import sha256
from collections import Counter
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,MIN,load,contiguous
from fede_2026_ifvg import detect_ifvg_events
from fede_2026_opportunity_ledger_review import review
from fede_2026_scenario_precedence import review_2026_session_opportunities
from fede_2026_source_schedule import NY
from fede_2026_m1_m2_joint_geometry import CASES

PUBLIC=ROOT/"reports/fede_2026_precedence_context_reconciliation_2026-12-10.json"
OBJECTIVES="fede_2026_objective_alternatives_2026-12-10.json"
SOURCE_CASES="fede_2026_source_case_review_matrix_2026-12-08.json"
DRAWINGS="fede_2026_target_drawing_reconciliation_2026-12-09.json"
CUTS="fede_2026_liquidity_poi_cutoff_review_2026-12-10.json"

def market_prefix(bars,start,cut):
    if not bars or bars[-1]["timestamp"]+MIN!=cut or any(b["timestamp"]!=bars[0]["timestamp"]+i*MIN for i,b in enumerate(bars)):
        raise ValueError("Exact completed contiguous prefix required")
    if not bars[0]["timestamp"]<=start<cut:
        raise ValueError("Session opening must be covered")
    events=[]
    for e in detect_ifvg_events(bars,1):
        origin=bars[e.created_index]["timestamp"]
        bar=bars[e.inverted_index]["timestamp"]
        if start<=bar<cut:
            events.append({"formation":origin.astimezone(NY).isoformat(),
                "observed_at":(bar+MIN).astimezone(NY).isoformat(),
                "direction":"bullish" if e.signal_direction==1 else "bearish",
                "formed_before_session":origin<start})
    counts=Counter(e["observed_at"] for e in events)
    return {"completed_session_minutes":int((cut-start)/MIN),
        "historical_strict_close_events":len(events),
        "distinct_observation_clocks":len(counts),
        "events_strictly_before_cut":sum(datetime.fromisoformat(e["observed_at"])<cut for e in events),
        "events_at_cut":sum(datetime.fromisoformat(e["observed_at"])==cut for e in events),
        "multi_gap_clocks":sum(n>1 for n in counts.values()),
        "direction_counts":dict(sorted(Counter(e["direction"] for e in events).items())),
        "formed_before_session_count":sum(e["formed_before_session"] for e in events),
        "events":events,"market_coverage_is_not_opportunity_coverage":True}

def source_snapshot(model,cut,objectives,case,drawing):
    if case["date"]!=cut.astimezone(NY).date().isoformat() or drawing["date"]!=case["date"]:
        raise ValueError("Case date mismatch")
    if any(v["decision_time_assertion"] is not None for v in case["fields"].values()):
        raise ValueError("Unresolved source case required")
    if drawing["contextual_dol"] is not None or drawing["exact_selected_tp_at_decision"] is not None:
        raise ValueError("Unresolved target identity required")
    if model=="M3":
        if objectives["native_trigger_available"] or objectives["candidate"]["source_selected"] is not None:
            raise ValueError("Unresolved native trigger required")
    else:
        if objectives["contextual_dol"] is not None or any(v["source_selected"] is not None for v in objectives["roles"].values()):
            raise ValueError("Unresolved objective identities required")
    # No market geometry or retrospective teaching drawings are converted to events,
    # coverage assertions, suitability or execution claims.
    ledger=review(day=cut.astimezone(NY).date(),session="NY_AM",as_of=cut,events=[],coverage=[])
    precedent=review_2026_session_opportunities(m1=ledger["model_states"]["M1"],m2=ledger["model_states"]["M2"],
        m3=ledger["model_states"]["M3"],trade_already_taken=ledger["trade_already_taken"],day_conditions_good=ledger["day_conditions_good"])
    return {"illustrated_model_not_selected":model,
        "contextual_dol":None,"local_target_selection":None,
        "model_states":ledger["model_states"],"covered_source_scopes":ledger["covered_scopes"],
        "prior_execution":ledger["trade_already_taken"],"day_suitability":ledger["day_conditions_good"],
        "ledger_blockers":ledger["blockers"],"precedence_status":precedent["status"],
        "selected_for_manual_review":precedent["selected_scenario_for_manual_review"],
        "m3_no_entry_fallback_satisfied":precedent["m3_no_entry_fallback_satisfied"],
        "native_m3_trigger_available":False if model=="M3" else None,
        "execution_authorized":False}

def build():
    reports={}; hashes={}
    for name in (OBJECTIVES,SOURCE_CASES,DRAWINGS,CUTS):
        b=(ROOT/"reports"/name).read_bytes();reports[name]=json.loads(b.decode("utf-8-sig"));hashes[name]=sha256(b).hexdigest()
        if reports[name]["source_id"]!="IzV6U0RjU7k" or reports[name]["execution_authorized"]:
            raise ValueError("Unexpected source or execution authorization")
    if reports[SOURCE_CASES]["decision_time_assertions"] or reports[OBJECTIVES]["source_decision_assertions"]:
        raise ValueError("Unexpected source promotion")
    if reports[OBJECTIVES]["report_hashes"][CUTS]!=hashes[CUTS]:
        raise ValueError("Objective parent report mismatch")
    out={}
    for sym in ("NQ","MNQ"):
        path=DATA.with_name(sym+"_1m_sample.csv")
        if sha256(path.read_bytes()).hexdigest()!=reports[CUTS]["input_hashes"][sym]:
            raise ValueError("Market input mismatch")
        data=load(path);out[sym]={}
        for model,rows in reports[OBJECTIVES]["symbols"][sym].items():
            origin=CASES[model][0] if model!="M3" else datetime(2026,8,19,18,tzinfo=NY)
            results=[]
            for obj in rows:
                cut=datetime.fromisoformat(obj["cut"])
                start=datetime.combine(cut.astimezone(NY).date(),time(9,30),NY)
                bars=contiguous(data,origin,int((cut-origin)/MIN))
                if bars is None:raise ValueError("Missing market prefix")
                results.append({"cut_ny":cut.astimezone(NY).isoformat(),
                    "market":market_prefix(bars,start,cut),
                    "source":source_snapshot(model,cut,obj,reports[SOURCE_CASES]["cases"][model],reports[DRAWINGS]["role_review"][model])})
            out[sym][model]=results
    return {"source_id":"IzV6U0RjU7k","report_hashes":hashes,
        "symbols":out,"local_proxy_is_not_source_opportunity":True,
        "source_assertions_added":0,"source_ranking_confirmed":False,
        "execution_authorized":False,"signals":0,"backtest_trades":0,"raw_prices_published":False}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
