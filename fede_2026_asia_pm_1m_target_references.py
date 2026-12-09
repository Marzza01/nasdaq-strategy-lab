"""Supplemental 1m swing targets and intermediate reference inventory, no selection."""
from collections import Counter,defaultdict
from datetime import date
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,aggregate,MIN,OPEN,END
from fede_2026_asia_pm_prior_htf import start_for,ObservedHistory
from fede_2026_asia_pm_structure_context import pivots
from fede_2026_asia_pm_unfiltered_context import PRIVATE as CONTEXT
from fede_2026_asia_pm_adjudication import PRIVATE as PACKETS
from fede_2026_asia_pm_local_leg_path import index
from fede_2026_asia_pm_expanded_target_path import review_target
from fede_2026_asia_pm_scenario_review import inversion_key
from fede_2026_ifvg import detect_ifvg_events

PUBLIC=ROOT/"reports/fede_2026_asia_pm_1m_target_references_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_1m_target_references_inventory.json"

def inventory(bars,refs,cut,direction):
    if not 0<cut<=len(bars) or direction not in (-1,1):raise ValueError("Invalid cutoff or direction")
    close=bars[cut-1]["close"];field="high" if direction==1 else "low"
    groups=defaultdict(list)
    for width,rs in refs.items():
        for r in rs:
            p,at,price=r["pivot"],r["available"],r["price"]
            if not 0<=p<at:raise ValueError("Invalid pivot")
            if at>cut or r["side"]!=direction or direction*(price-close)<=0:continue
            since_origin=next((i+1 for i in range(p+1,cut) if direction*(bars[i][field]-price)>=0),None)
            since_known=next((i+1 for i in range(at,cut) if direction*(bars[i][field]-price)>=0),None)
            groups[price].append({"width":width,"pivot":p,"available":at,
                "first_reach_since_origin":since_origin,"first_reach_since_available":since_known})
    return [{"price":price,"references":rs,
      "all_unreached_since_available":all(r["first_reach_since_available"] is None for r in rs),
      "all_unreached_since_origin":all(r["first_reach_since_origin"] is None for r in rs)}
      for price,rs in sorted(groups.items(),key=lambda x:direction*x[0])]

def pairs(close,direction,intermediate,final):
    # Both price references strictly favorable; intermediate cannot equal final.
    return [{"final_price":t,"intermediate_prices":[p for p in intermediate if 0<direction*(p-close)<direction*(t-close)]}
      for t in final]

def build():
    rows=load();history=ObservedHistory(rows)
    paths={"context":CONTEXT,"packets":PACKETS}
    indexed={k:index(json.loads(p.read_text(encoding="utf-8"))) for k,p in paths.items()}
    base,dates=indexed["packets"];ctx,ds=indexed["context"]
    if ds!=dates or set(ctx)!=set(base):raise ValueError("Cohort mismatch")
    stats=Counter();groups={k:Counter() for k in ("linked","unlinked")};details=[]
    for day in sorted(dates):
        bars=contiguous(rows,start_for(date.fromisoformat(day)),END)
        if bars is None:raise ValueError("Missing prefix")
        refs={w:pivots(bars,1,w,bars[0]["timestamp"]) for w in (1,2)}
        expected={}
        for tf in (1,5,15):
            for e in detect_ifvg_events(aggregate(bars,tf),tf):
                c=(e.created_index+1)*tf;cut=(e.inverted_index+1)*tf
                if OPEN<=cut<END:expected[inversion_key(day,tf,c,cut,e.signal_direction)]=(e.lower,e.upper)
        keys={k for k in base if k[0]==day}
        if keys!=set(expected):raise ValueError("Identity mismatch")
        records=[]
        for k in sorted(keys):
            _,tf,c,cut,direction=k
            if expected[k]!=(base[k]["trigger"]["lower"],base[k]["trigger"]["upper"]):raise ValueError("Bounds mismatch")
            old=ctx[k]["targets"]
            old_unreached={t["price"] for t in old if review_target(t,bars,history,cut,direction)}
            old_prices={t["price"] for t in old}
            if len(old_prices)!=len(old):raise ValueError("Duplicate archived target price")
            formation=inventory(bars,refs,c,direction)
            at=inventory(bars,refs,cut,direction)
            known_at_formation={(r["width"],r["pivot"]) for t in formation for r in t["references"]}
            # Identity membership at formation includes only then-favorable pivots.
            for t in at:
                for r in t["references"]:
                    r["available_by_formation"]=r["available"]<=c
                    r["also_favorable_at_formation"]=(r["width"],r["pivot"]) in known_at_formation
            one={t["price"] for t in at if t["all_unreached_since_origin"]}
            one_av={t["price"] for t in at if t["all_unreached_since_available"]}
            new=one-old_prices
            # Conservative merged reach: if a baseline or 1m reference at same price was reached, do not call the combined price all-unreached.
            merged=(old_unreached|one)-(old_prices-old_unreached)-({t["price"] for t in at}-one)
            close=bars[cut-1]["close"]
            pair_rows=pairs(close,direction,sorted(one & merged,key=lambda p:direction*p),sorted(old_unreached & merged,key=lambda p:direction*p))
            pair_n=sum(len(t["intermediate_prices"]) for t in pair_rows)
            for st in (stats,groups["linked" if ctx[k]["archived_linked"] else "unlinked"]):
                st["inversions"]+=1
                st["with_1m_directional"]+=bool(at)
                st["with_1m_unreached_since_origin"]+=bool(one)
                st["with_1m_unreached_since_available"]+=bool(one_av)
                st["with_1m_unreached_at_formation"]+=any(t["all_unreached_since_origin"] for t in formation)
                st["with_new_1m_unreached_price"]+=bool(new)
                st["with_old_unreached"]+=bool(old_unreached)
                st["with_merged_unreached"]+=bool(merged)
                st["new_coverage"]+=bool(merged) and not old_unreached
                st["lost_coverage_conservative_merge"]+=bool(old_unreached) and not merged
                st["with_reach_disagreement_same_price"]+=bool((one & (old_prices-old_unreached))|((({t["price"] for t in at}-one)&old_unreached)))
                st["with_newly_confirmed_unreached_1m"]+=any(t["all_unreached_since_origin"] and any(not r["available_by_formation"] for r in t["references"]) for t in at)
                st["with_distinct_intermediate_final_pair"]+=pair_n>0
                st["1m_unreached_price_associations"]+=len(one)
                st["new_1m_unreached_price_associations"]+=len(new)
                st["intermediate_final_pairs"]+=pair_n
            records.append({"tf":tf,"created":c,"decision":cut,"direction":direction,
              "formation_1m":formation,"decision_1m":at,"merged_unreached_prices":sorted(merged),
              "intermediate_1m_vs_archived_final_pairs":pair_rows,
              "selected_target":None,"selected_intermediate":None,"break_even_authorized":False,
              "selected_model":None,"execution_authorized":False})
        details.append({"research_date":day,"records":records})
    return {"source_hashes":{"MNQ":sha256(DATA.read_bytes()).hexdigest(),**{k:sha256(p.read_bytes()).hexdigest() for k,p in paths.items()}},
      "dates":len(dates),"counts":dict(stats),"by_archived_link":{k:dict(v) for k,v in groups.items()},
      "scope":"all confirmed strict 1m pivots widths 1/2 from current observed 18:00 prefix; favorable price references at formation and decision; conservative exact-price merge with archived targets; distinct 1m intermediate and archived final price pairs",
      "historical_inversion_conditioned_cohort":True,"pair_geometry_not_management_rule":True,
      "source_target_selected":False,"break_even_rule_confirmed":False,"raw_prices_published":False,
      "signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,separators=(",",":"))+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
