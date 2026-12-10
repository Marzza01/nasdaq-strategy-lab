"""Prefix-only liquidity, POI and target comparison. Not source adjudication."""
from itertools import combinations
from hashlib import sha256
import json
from fede_2026_m1_m2_joint_geometry import CASES, PUBLIC as JOINT
from fede_2026_asia_pm_candidates import ROOT,DATA,MIN,load,contiguous,aggregate
from fede_2026_asia_pm_structure_context import pivots
from fede_2026_ifvg import detect_fvgs
from fede_2026_source_schedule import NY

PUBLIC=ROOT/"reports/fede_2026_liquidity_poi_cutoff_review_2026-12-10.json"

def inspect(bars,model,gap_index,policy):
    origin,n,tf,poi_index,trigger_indices,highs,targets=CASES[model]
    if gap_index not in trigger_indices or policy not in ("wick_observed","strict_close"):
        raise ValueError("Unknown comparator")
    if not bars or len(bars)>n or bars[0]["timestamp"]!=origin or any(b["timestamp"]!=origin+i*MIN for i,b in enumerate(bars)):
        raise ValueError("Exact contiguous completed prefix required")
    cut=len(bars)
    def clk(i):return (origin+i*MIN).astimezone(NY).isoformat() if i is not None else None
    def first(start,pred):return next((i for i in range(start,cut) if pred(bars[i])),None)
    def known(i):return clk(i+1) if i is not None else None
    gap=next((g for g in detect_fvgs(bars,1) if g.created_index==gap_index and g.direction==1),None)
    if gap is None:raise ValueError("Gap not available in prefix")
    criterion=(lambda b:b["low"]<gap.lower) if policy=="wick_observed" else (lambda b:b["close"]<gap.lower)
    if first(gap_index+1,criterion)!=cut-1:raise ValueError("Cut must be first observed comparator")
    a=aggregate(bars[:cut//tf*tf],tf)
    poi=next((g for g in detect_fvgs(a,tf) if g.created_index==poi_index and g.direction==-1),None)
    if poi is None:raise ValueError("POI not available")
    ready=(poi_index+1)*tf
    contact=first(ready,lambda b:b["low"]<=poi.upper and b["high"]>=poi.lower)
    far=first(ready,lambda b:b["high"]>=poi.upper)
    close_beyond=first(ready,lambda b:b["close"]>poi.upper)
    refs={}
    for i in highs:
        if i>=cut:continue
        px=bars[i]["high"]
        breach=first(i+1,lambda b:b["high"]>px)
        reclaim=first(breach,lambda b:b["close"]<px) if breach is not None else None
        refs[i]={"bar":clk(i),"available_at":clk(i+1),"breach_observed":known(breach),"reclaim_observed":known(reclaim),
            "pivot_confirmed_at_breach_start":{str(w):any(r["pivot"]==i and r["side"]==1 and r["available"]<=breach for r in pivots(bars,1,w,origin)) if breach is not None else None for w in (1,2)},
            "gap_available_before_breach_bar":gap_index+1<=breach if breach is not None else None,
            "breach_same_bar_as_poi_contact":breach==contact if breach is not None and contact is not None else None}
    pairs=[]
    for i,j in combinations(refs,2):
        p,q=refs[i],refs[j]
        pairs.append({"reference_bars":[p["bar"],q["bar"]],
            "distinct_price_levels":bars[i]["high"]!=bars[j]["high"],
            "both_breached_by_cut":all(r["breach_observed"] is not None for r in (p,q)),
            "both_reclaimed_by_cut":all(r["reclaim_observed"] is not None for r in (p,q)),
            "both_width1_confirmed_before_breach":all(r["pivot_confirmed_at_breach_start"]["1"] is True for r in (p,q)),
            "gap_available_before_both_breaches":all(r["gap_available_before_breach_bar"] is True for r in (p,q)),
            "source_pair_selected":None})
    trows={}
    for i,width,role in targets:
        if i+width>cut:raise ValueError("Target not formed by cutoff")
        px=min(b["low"] for b in bars[i:i+width])
        reached=first(i+width,lambda b:b["low"]<=px)
        trows[role]={"origin":clk(i),"available_at":clk(i+width),"first_reach":known(reached),
            "ahead_of_cut_close":px<bars[-1]["close"],"source_selected":None}
    return {"cut":clk(cut),"gap_formation_bar":clk(gap_index),"policy":policy,
        "poi":{"available_at":clk(ready),"first_overlap":known(contact),"first_far_edge":known(far),
               "first_close_beyond":known(close_beyond),"cut_close_below":bars[-1]["close"]<poi.lower,
               "contact_and_comparator_same_bar":contact==cut-1,"source_selected":None},
        "references":list(refs.values()),"pairs":pairs,"targets":trows,
        "source_selection":None,"intrabar_order_resolved":False,"execution_authorized":False}

def build():
    prior_bytes=JOINT.read_bytes()
    prior=json.loads(prior_bytes.decode("utf-8-sig"))
    if prior["source_id"]!="IzV6U0RjU7k" or prior["source_assertions_added"] or prior["execution_authorized"]:
        raise ValueError("Expected unresolved joint review")
    symbols={}
    for sym in ("NQ","MNQ"):
        p=DATA.with_name(sym+"_1m_sample.csv")
        if sha256(p.read_bytes()).hexdigest()!=prior["input_hashes"][sym]:raise ValueError("Input hash changed")
        data=load(p);symbols[sym]={}
        for model in ("M1","M2"):
            origin,n,*_=CASES[model]
            rows=[]
            for tr in prior["symbols"][sym][model]["triggers"]:
                from datetime import datetime
                idx=int((datetime.fromisoformat(tr["formation_bar"])-origin).total_seconds()//60)
                for policy,key in (("wick_observed","first_wick_beyond_available_at"),("strict_close","first_strict_close_beyond_available_at")):
                    cut=int((datetime.fromisoformat(tr[key])-origin).total_seconds()//60)
                    rows.append(inspect(contiguous(data,origin,cut),model,idx,policy))
            symbols[sym][model]=rows
    if symbols["NQ"]!=symbols["MNQ"]:raise ValueError("Comparator feeds disagree")
    return {"source_id":"IzV6U0RjU7k","joint_report_sha256":sha256(prior_bytes).hexdigest(),"input_hashes":prior["input_hashes"],
            "symbols":symbols,"m3":"native_30s_missing; no minute substitute","source_assertions_added":0,
            "source_rule_confirmed":False,"execution_authorized":False,"signals":0,"backtest_trades":0,
            "scope":"bounded local comparators; pairs and feed copies not independent trades; no source ranking"}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
