"""Causal cross-market level breach inventory, not a source-adjudicated SMT rule."""
from collections import Counter
from datetime import datetime, timedelta, time
from hashlib import sha256
from pathlib import Path
import json

from fede_2026_asia_pm_candidates import ROOT, DATA, load, contiguous, inspect_day, OPEN, END
from fede_2026_source_schedule import NY

SYMBOLS=("MNQ","NQ","ES")
PUBLIC=ROOT/"reports/fede_2026_asia_pm_smt_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_smt_inventory.json"

def first_breach(bars, reference, side, start):
    """First strict extreme beyond fixed reference, available at bar close.
    A gap beyond a level is not necessarily an intersecting sweep.
    """
    if bars is None or reference is None:
        return None
    field="high" if side==1 else "low"
    for i in range(start,len(bars)):
        if side*(bars[i][field]-reference)>0:
            return i+1
    return None

def state_at(a,b,cutoff,known=True):
    if not known:
        return "unavailable"
    x=a is not None and a<=cutoff
    y=b is not None and b<=cutoff
    return "both" if x and y else "first_only" if x else "second_only" if y else "neither"

def compare_level(prefixes,priors,level):
    side=level["side"]
    start=level["available_minute"]
    firsts={}
    prices={}
    for sym in SYMBOLS:
        source=prefixes[sym][:OPEN] if start==OPEN and prefixes[sym] is not None else priors[sym] if start==0 else None
        if prefixes[sym] is None or source is None:
            firsts[sym]=None
            continue
        field="high" if side==1 else "low"
        reference=(max if side==1 else min)(b[field] for b in source)
        prices[sym]=reference
        firsts[sym]=first_breach(prefixes[sym],reference,side,start)
    if "MNQ" not in prices or prices["MNQ"]!=level["price"]:
        raise ValueError("MNQ level identity mismatch")
    def states(cut):
        return {a+"_"+b:state_at(firsts[a],firsts[b],cut,a in prices and b in prices)
                for a,b in (("NQ","ES"),("MNQ","ES"),("MNQ","NQ"))}
    pen=level["penetration"]+1
    rec=level["reclaim"]+1
    pairs=[{"tf":p["tf"],"created":p["created_available_minute"],
            "decision":p["inverted_available_minute"],"states":states(p["inverted_available_minute"])}
           for p in level["pairs"]]
    return {"level":level["level"],"side":side,"penetration":pen,"reclaim":rec,
            "reference_available":sorted(prices),"first_breach_available":firsts,
            "states_at_penetration":states(pen),"states_at_reclaim":states(rec),
            "pairs":pairs,"manual_smt_direction":None,"objective_expiry_adjudicated":False,
            "execution_authorized":False}

def build():
    paths={s:DATA.with_name(s+"_1m_sample.csv") for s in SYMBOLS}
    data={s:load(p) for s,p in paths.items()}
    dates=sorted({t.astimezone(NY).date()+timedelta(days=int(t.astimezone(NY).hour>=18))
                  for t in data["MNQ"] if t.astimezone(NY).hour!=17})
    counts=Counter()
    states={p:{phase:Counter() for phase in ("penetration","reclaim","ifvg")} for p in ("NQ_ES","MNQ_ES","MNQ_NQ")}
    detail=[]
    for i,day in enumerate(dates):
        start=datetime.combine(day-timedelta(days=1),time(18),NY)
        prev=datetime.combine(dates[i-1]-timedelta(days=1),time(18),NY) if i else None
        prefixes={s:contiguous(data[s],start,END) for s in SYMBOLS}
        priors={s:contiguous(data[s],prev,1380) if prev else None for s in SYMBOLS}
        counts["dates"]+=1
        counts["all_three_contiguous_prefixes"]+=all(v is not None for v in prefixes.values())
        counts["all_three_full_prior_sessions"]+=all(v is not None for v in priors.values())
        if prefixes["MNQ"] is None:
            continue
        observations=[]
        for level in inspect_day(prefixes["MNQ"],priors["MNQ"]):
            if not level["reclaim_in_source_window"]:
                continue
            row=compare_level(prefixes,priors,level)
            observations.append(row)
            counts["reclaim_references"]+=1
            counts["ifvg_associations"]+=len(row["pairs"])
            for pair,phases in states.items():
                phases["penetration"][row["states_at_penetration"][pair]]+=1
                phases["reclaim"][row["states_at_reclaim"][pair]]+=1
                for x in row["pairs"]:
                    phases["ifvg"][x["states"][pair]]+=1
            counts["nq_es_one_sided_at_reclaim"]+=row["states_at_reclaim"]["NQ_ES"] in ("first_only","second_only")
            counts["nq_es_one_sided_associations"]+=sum(x["states"]["NQ_ES"] in ("first_only","second_only") for x in row["pairs"])
        detail.append({"research_date":day.isoformat(),"observations":observations})
    report={"input_sha256":{s:sha256(p.read_bytes()).hexdigest() for s,p in paths.items()},
        "counts":dict(counts),"states_by_market_pair":{p:{k:dict(v) for k,v in phases.items()} for p,phases in states.items()},
        "scope":"fixed corresponding prior full observed session or 18:00-20:00 range extremes; cumulative strict wick breaches by cutoff",
        "missing_prefix_policy":"whole 18:00-21:30 prefix completeness is offline cohort filter, not live information",
        "mnq_nq_not_independent_confirmation":True,"swing_matching_adjudicated":False,
        "direction_adjudicated":False,"objective_expiry_adjudicated":False,"definitive_2026_smt_confirmed":False,
        "raw_prices_published":False,"signals":0,"backtest_trades":0}
    return report,detail

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
