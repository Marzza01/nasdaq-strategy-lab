"""Joint geometry of documented M1/M2 comparators; no source selection or signals."""
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,aggregate,MIN
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs,detect_ifvg_events
from fede_2026_asia_pm_structure_context import pivots

PUBLIC=ROOT/"reports/fede_2026_m1_m2_joint_geometry_2026-12-10.json"
CASES={"M1":(datetime(2026,8,16,18,tzinfo=NY),933,30,29,(926,931),(910,927,930),((889,1,"final"),)),
       "M2":(datetime(2026,8,19,7,tzinfo=NY),167,5,32,(164,),(),((45,5,"final"),(162,1,"intermediate")))}

def inspect(bars,model):
    origin,n,tf,poi_index,trigger_indices,highs,targets=CASES[model]
    if len(bars)!=n or bars[0]["timestamp"]!=origin or any(b["timestamp"]!=bars[0]["timestamp"]+i*MIN for i,b in enumerate(bars)):
        raise ValueError("Exact completed comparator prefix required")
    def clk(i):return None if i is None else (bars[0]["timestamp"]+i*MIN).astimezone(NY).isoformat()
    def first(start,pred):return next((i for i in range(start,n) if pred(bars[i])),None)
    def end(i):return clk(i+1) if i is not None else None
    def relation(a,b):return None if a is None or b is None else "before" if a<b else "same_bar" if a==b else "after"
    a=aggregate(bars[:n//tf*tf],tf)
    poi=next((g for g in detect_fvgs(a,tf) if g.created_index==poi_index and g.direction==-1),None)
    if poi is None:raise ValueError("Previously documented POI absent")
    ready=(poi_index+1)*tf
    contact=first(ready,lambda b:b["high"]>=poi.lower and b["low"]<=poi.upper)
    far=first(ready,lambda b:b["high"]>=poi.upper)
    close_through=first(ready,lambda b:b["close"]>poi.upper)
    poi_data={"tf_minutes":tf,"available_at":clk(ready),"first_overlap_available_at":end(contact),
        "first_far_edge_available_at":end(far),"first_strict_close_above_available_at":end(close_through),
        "decision_close_below_zone":bars[-1]["close"]<poi.lower,"source_selected":None}
    target_data={}
    for i,width,role in targets:
        px=min(b["low"] for b in bars[i:i+width])
        confirmation={str(w):[r["available"] for r in pivots(bars,width,w,bars[0]["timestamp"]) if r["pivot"]==i and r["side"]==-1] for w in (1,2)}
        hit=first(i+width,lambda b:b["low"]<=px)
        target_data[role]={"origin":clk(i),"tf_minutes":width,"bar_available_at":clk(i+width),
            "pivot_available_at":{w:[clk(k) for k in v] for w,v in confirmation.items()},
            "first_reach_after_formation_available_at":end(hit),
            "strictly_below_decision_close":px<bars[-1]["close"],
            "source_selected":None}
    target_order=None
    if len(targets)==2:
        final=min(b["low"] for b in bars[targets[0][0]:targets[0][0]+targets[0][1]])
        middle=bars[targets[1][0]]["low"]
        target_order=final<middle<bars[-1]["close"]
    events=[e for e in detect_ifvg_events(bars,1) if e.signal_direction==-1 and e.inverted_index==n-1 and e.created_index in trigger_indices]
    if sorted(e.created_index for e in events)!=list(trigger_indices):raise ValueError("Previously documented inversions absent")
    trigger_rows=[]
    for e in events:
        ci=e.created_index
        wick=first(ci+1,lambda b:b["low"]<e.lower)
        body=first(ci+1,lambda b:b["close"]<e.lower)
        trigger_rows.append({"formation_bar":clk(ci),"formation_available_at":clk(ci+1),
          "first_wick_beyond_available_at":end(wick),"first_strict_close_beyond_available_at":end(body),
          "wick_and_close_same_bar":wick==body,"formation_vs_poi_first_contact":relation(ci,contact),
          "wick_vs_poi_first_contact":relation(wick,contact),"close_vs_poi_first_contact":relation(body,contact),
          "source_selected":None})
    combinations=[]
    for i in highs:
        px=bars[i]["high"]
        breach=first(i+1,lambda b:b["high"]>px)
        reclaim=first(breach,lambda b:b["close"]<px) if breach is not None else None
        confirms={str(w):[r["available"] for r in pivots(bars,1,w,bars[0]["timestamp"]) if r["pivot"]==i and r["side"]==1] for w in (1,2)}
        for e in events:
            ci=e.created_index
            combinations.append({"reference_bar":clk(i),"reference_bar_available_at":clk(i+1),
              "pivot_confirmed_by_breach_start":{w:any(k<=breach for k in ks) if breach is not None else None for w,ks in confirms.items()},
              "first_breach_available_at":end(breach),"first_reclaim_available_at":end(reclaim),
              "breach_vs_poi_first_contact":relation(breach,contact),
              "trigger_formation_bar":clk(ci),"trigger_formation_vs_first_breach":relation(ci,breach),
              "trigger_available_by_breach_start":ci+1<=breach if breach is not None else None,
              "reclaim_vs_strict_close_comparator":relation(reclaim,n-1),
              "source_selection_confirmed":False})
    return {"cut":clk(n),"completed_minutes":n,"poi":poi_data,"triggers":trigger_rows,
        "sweep_trigger_combinations":combinations,"targets":target_data,
        "intermediate_final_strict_order":target_order,"same_bar_order_resolved":False,
        "source_sweep_selected":None,"source_trigger_selected":None,"source_target_selected":None,
        "source_trade_confirmed":False,"execution_authorized":False}

def build():
    paths={sym:DATA.with_name(sym+"_1m_sample.csv") for sym in ("NQ","MNQ")}
    results={}
    for sym,path in paths.items():
        rows=load(path)
        results[sym]={}
        for model,(origin,n,*_) in CASES.items():
            b=contiguous(rows,origin,n)
            if b is None:raise ValueError("Missing comparator prefix")
            results[sym][model]=inspect(b,model)
    names=("fede_2026_m1_poi_target_crosscheck_2026-12-08.json","fede_2026_m1_swing_identity_review_2026-12-09.json",
        "fede_2026_m2_poi_target_crosscheck_2026-12-08.json","fede_2026_m2_ifvg_annotation_sequence_2026-12-09.json",
        "fede_2026_target_drawing_reconciliation_2026-12-09.json")
    hashes={sym:sha256(p.read_bytes()).hexdigest() for sym,p in paths.items()}
    for name in (names[0],names[2]):
        prior=json.loads((ROOT/"reports"/name).read_text(encoding="utf-8"))
        if any(prior["input_hashes"][sym]!=h for sym,h in hashes.items()):
            raise ValueError("Prior comparator input hash differs")
    return {"source_id":"IzV6U0RjU7k","input_hashes":hashes,
      "matching_prior_minute_inputs":True,
      "cross_feed_chronology_identical":results["NQ"]==results["MNQ"],
      "prior_report_hashes":{n:sha256((ROOT/"reports"/n).read_bytes()).hexdigest() for n in names},
      "symbols":results,"combinations_are_not_independent_trades":True,
      "strict_close_historical_comparator_only":True,"raw_prices_published":False,
      "source_2026_trigger_rule_confirmed":False,"source_assertions_added":0,
      "execution_authorized":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
