"""Bounded objective alternatives, not a source DOL ranking or trade signal."""
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT, DATA, MIN, load, contiguous
from fede_2026_asia_pm_structure_context import pivots
from fede_2026_m1_m2_joint_geometry import CASES
from fede_2026_m3_destination_poi_review import inventory
from fede_2026_source_schedule import NY

PUBLIC=ROOT/"reports/fede_2026_objective_alternatives_2026-12-10.json"
CUTS="fede_2026_liquidity_poi_cutoff_review_2026-12-10.json"
M3="fede_2026_m3_destination_poi_review_2026-12-09.json"
TFS=(1,5,15,30,60)

def point_inventory(bars,model):
    origin,n,*_,targets=CASES[model]
    cut=len(bars)
    if not bars or cut>n or any(b["timestamp"]!=origin+i*MIN for i,b in enumerate(bars)):
        raise ValueError("Exact bounded prefix required")
    def stamp(i):return (origin+i*MIN).astimezone(NY).isoformat()
    close=bars[-1]["close"]
    candidates={}
    for tf in TFS:
        for width in (1,2):
            for p in pivots(bars,tf,width,origin):
                i=p["pivot"]; px=p["price"]
                if p["side"]!=-1 or p["available"]>cut or px>=close:continue
                if any(b["low"]<=px for b in bars[i+tf:cut]):continue
                candidates.setdefault(px,set()).add((tf,i,width,p["available"]))
    levels=sorted(candidates,reverse=True)
    roles={}
    for i,tf,role in targets:
        if i+tf>cut:raise ValueError("Target unavailable")
        px=min(b["low"] for b in bars[i:i+tf])
        refs=candidates.get(px,set())
        roles[role]={"origin":stamp(i),"tf":tf,"ahead":px<close,
          "unreached_since_formation":not any(b["low"]<=px for b in bars[i+tf:cut]),
          "confirmed_inventory_match":any(t==tf and j==i for t,j,w,a in refs),
          "distinct_levels_nearer":sum(p>px for p in levels),
          "distinct_levels_farther":sum(p<px for p in levels),
          "distance_rank_if_present":levels.index(px)+1 if px in candidates else None,
          "same_price_occurrences":len({(t,j) for t,j,w,a in refs}),
          "source_selected":None}
    return {"cut":stamp(cut),"distinct_unreached_ahead_pivot_prices":len(levels),
      "candidate_occurrences":sum(len({(t,i) for t,i,w,a in refs}) for refs in candidates.values()),
      "roles":roles,"distance_order_is_source_rank":False,"contextual_dol":None}

def zone_inventory(bars,cut,point):
    rows,zones=inventory(bars=bars,decision=cut,direction=1,point=point)
    eligible=[z for z in zones if z["unreached_ahead"]]
    candidate=[z for z in zones if z["tf"]==3 and z["direction"]==-1 and datetime.fromisoformat(z["formed_at"]).astimezone(NY).strftime("%Y-%m-%d %H:%M")=="2026-08-20 09:51"]
    if len(candidate)!=1:raise ValueError("Expected one prior 3m candidate")
    z=candidate[0]; near=z["lower"]
    return {"cut":cut.isoformat(),"unreached_ahead_zone_count":len(eligible),
        "distinct_near_edges":len({x["lower"] for x in eligible}),
        "candidate":{"formed_at":z["formed_at"],"contains_upper_reference":z["relation_to_point"]=="contains",
          "eligible_under_local_inventory":z["unreached_ahead"],
          "distinct_near_edges_closer":len({x["lower"] for x in eligible if x["lower"]<near}),
          "distinct_near_edges_farther":len({x["lower"] for x in eligible if x["lower"]>near}),
          "first_overlap":z["destination_approach"]["first_overlap"],
          "first_far_threshold":z["destination_approach"]["first_far_threshold"],"source_selected":None},
        "native_trigger_available":False,"context_only":True}

def build():
    reports={}; hashes={}
    for name in (CUTS,M3):
        b=(ROOT/"reports"/name).read_bytes()
        reports[name]=json.loads(b.decode("utf-8-sig"));hashes[name]=sha256(b).hexdigest()
        if reports[name]["source_id"]!="IzV6U0RjU7k" or reports[name]["execution_authorized"]:
            raise ValueError("Unexpected source or authorization")
    symbols={}
    for sym in ("NQ","MNQ"):
        path=DATA.with_name(sym+"_1m_sample.csv");h=sha256(path.read_bytes()).hexdigest()
        if any(r["input_hashes"][sym]!=h for r in reports.values()):raise ValueError("Input identity mismatch")
        data=load(path);out={}
        for model in ("M1","M2"):
            origin,*_=CASES[model]
            cuts=sorted({x["cut"] for x in reports[CUTS]["symbols"][sym][model]})
            out[model]=[point_inventory(contiguous(data,origin,int((datetime.fromisoformat(c)-origin)/MIN)),model) for c in cuts]
        start=datetime(2026,8,19,18,tzinfo=NY)
        out["M3"]=[]
        for minute in (54,55,56):
            cut=datetime(2026,8,20,9,minute,tzinfo=NY)
            bars=contiguous(data,start,int((cut-start)/MIN))
            if bars is None:raise ValueError("Incomplete M3 context")
            point=bars[948]["high"]
            out["M3"].append(zone_inventory(bars,cut,point))
        symbols[sym]=out
    return {"source_id":"IzV6U0RjU7k","report_hashes":hashes,"symbols":symbols,
        "source_ranking_confirmed":False,"daily_dol_mandatory_2026":None,"source_decision_assertions":0,
        "execution_authorized":False,"signals":0,"backtest_trades":0,"raw_prices_published":False,
        "scope":"bounded pivot widths 1/2 and timeframes 1/5/15/30/60; M3 minute context only; distance order not ranking quality"}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
