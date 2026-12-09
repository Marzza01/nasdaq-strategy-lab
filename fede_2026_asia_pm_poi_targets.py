"""Causal POI and target geometry for Asia PM. No target or entry selection."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta, time
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT, DATA, load, contiguous, aggregate, inspect_day, OPEN, END
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs

PUBLIC=ROOT/"reports/fede_2026_asia_pm_poi_targets_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_poi_targets_inventory.json"
PATH_TFS=(1,5,15)
POI_TFS=(5,15,60)

def zones(bars):
    result={}
    for tf in sorted(set(PATH_TFS+POI_TFS)):
        n=len(bars)//tf*tf
        result[tf]=[(g,(g.created_index+1)*tf) for g in detect_fvgs(aggregate(bars[:n],tf),tf)] if n else []
    return result

def lifecycle(g, formed, bars, cut):
    if not 0<=formed<=cut<=len(bars):
        raise ValueError("Invalid zone cutoff")
    touch=edge=None
    for i in range(formed,cut):
        b=bars[i]
        if touch is None and b["high"]>=g.lower and b["low"]<=g.upper:
            touch=i+1
        if edge is None and (b["low"]<=g.lower if g.direction==1 else b["high"]>=g.upper):
            edge=i+1
        if touch is not None and edge is not None:
            break
    return touch,edge

def pivot_refs(bars):
    result=[]
    for tf in (5,15):
        n=len(bars)//tf*tf
        agg=aggregate(bars[:n],tf) if n else []
        for i in range(2,len(agg)-2):
            neighbors=agg[i-2:i]+agg[i+1:i+3]
            for side,field in ((1,"high"),(-1,"low")):
                value=agg[i][field]
                if all(side*(value-x[field])>0 for x in neighbors):
                    result.append({"name":f"{tf}m_pivot_{i}_{field}","side":side,
                        "price":value,"available":(i+3)*tf,"tf":tf})
    return result

def target_refs(levels,pivots,bars,cut,direction):
    if not 0<cut<=len(bars):
        raise ValueError("Invalid target cutoff")
    current=bars[cut-1]["close"]
    fixed=[{"name":l["level"],"side":l["side"],"price":l["price"],
            "available":l["available_minute"],"tf":None} for l in levels]
    # Only most recent confirmed pivot per timeframe/side, an explicit proxy.
    latest=[]
    for tf in (5,15):
        candidates=[r for r in pivots if r["tf"]==tf and r["side"]==direction and r["available"]<=cut]
        if candidates:
            latest.append(max(candidates,key=lambda r:r["available"]))
    grouped=defaultdict(list)
    for r in fixed+latest:
        if r["side"]!=direction or r["available"]>cut or direction*(r["price"]-current)<=0:
            continue
        field="high" if direction==1 else "low"
        touched=any(direction*(b[field]-r["price"])>=0 for b in bars[r["available"]:cut])
        grouped[r["price"]].append({**r,"reached_since_available":touched})
    return [{"price":price,"references":refs,"all_references_unreached":all(not r["reached_since_available"] for r in refs)}
            for price,refs in sorted(grouped.items())]

def inspect(bars,levels):
    z=zones(bars)
    pivots=pivot_refs(bars)
    records=[]
    for l in levels:
        if not l["reclaim_in_source_window"]:
            continue
        pen=l["penetration"]
        direction=-l["side"]
        for pair in l["pairs"]:
            cut=pair["inverted_available_minute"]
            if not 0<=pen<cut<END or l["reclaim"]+1>cut:
                raise ValueError("Invalid chronology")
            current=bars[cut-1]["close"]
            pois=[]
            for tf in POI_TFS:
                for g,formed in z[tf]:
                    # Zone exists at penetration bar start; no same-close invention.
                    if formed>pen or g.direction!=direction:
                        continue
                    touch,edge=lifecycle(g,formed,bars,cut)
                    if any(b["high"]>=g.lower and b["low"]<=g.upper for b in bars[pen:cut]):
                        pois.append({"tf":tf,"formed":formed,"first_touch":touch,"far_edge_reached":edge,
                            "first_touch_in_event":touch is not None and touch>pen,
                            "close_beyond_near_edge":current>g.upper if direction==1 else current<g.lower,
                            "lower":g.lower,"upper":g.upper})
            targets=target_refs(levels,pivots,bars,cut,direction)
            for target in targets:
                lo,hi=sorted((current,target["price"]))
                path={}
                for tf in PATH_TFS:
                    hits=[lifecycle(g,formed,bars,cut) for g,formed in z[tf]
                          if formed<=cut and g.lower<hi and g.upper>lo]
                    path[str(tf)]={"geometric":len(hits),"untouched":sum(t is None for t,e in hits),
                                   "far_edge_not_reached":sum(e is None for t,e in hits)}
                target["path"]=path
            records.append({"level":l["level"],"direction":direction,"penetration_bar":pen,
                "decision":cut,"ifvg_tf":pair["tf"],"ifvg_created":pair["created_available_minute"],
                "pois":pois,"targets":targets,"selected_poi":None,"selected_target":None,"execution_authorized":False})
    return records

def build():
    rows=load()
    dates=sorted({t.astimezone(NY).date()+timedelta(days=int(t.astimezone(NY).hour>=18))
                  for t in rows if t.astimezone(NY).hour!=17})
    counts=Counter()
    poi_tf=Counter()
    path_counts=Counter()
    details=[]
    for i,day in enumerate(dates):
        start=datetime.combine(day-timedelta(days=1),time(18),NY)
        bars=contiguous(rows,start,END)
        prior=contiguous(rows,datetime.combine(dates[i-1]-timedelta(days=1),time(18),NY),1380) if i else None
        if bars is None:
            continue
        records=inspect(bars,inspect_day(bars,prior))
        counts["dates"]+=1
        for r in records:
            counts["associations"]+=1
            counts["with_poi_touch"]+=bool(r["pois"])
            counts["with_first_poi_touch_in_event"]+=any(p["first_touch_in_event"] for p in r["pois"])
            counts["with_first_touch_and_close_beyond_near_edge"]+=any(p["first_touch_in_event"] and p["close_beyond_near_edge"] for p in r["pois"])
            counts["with_directional_target"]+=bool(r["targets"])
            untouched=[t for t in r["targets"] if t["all_references_unreached"]]
            counts["with_unreached_target"]+=bool(untouched)
            counts["with_poi_touch_and_unreached_target"]+=bool(r["pois"] and untouched)
            counts["target_price_references"]+=len(r["targets"])
            counts["unreached_target_price_references"]+=len(untouched)
            for tf in POI_TFS:
                poi_tf[str(tf)]+=any(p["tf"]==tf for p in r["pois"])
            for definition in ("geometric","untouched","far_edge_not_reached"):
                path_counts[definition]+=sum(t["path"][str(r["ifvg_tf"])][definition]==1 for t in untouched)
        details.append({"research_date":day.isoformat(),"records":records})
    return {"input_sha256":sha256(DATA.read_bytes()).hexdigest(),"counts":dict(counts),
        "associations_with_poi_touch_by_tf":dict(poi_tf),
        "unreached_target_associations_single_path_gap_on_ifvg_tf":dict(path_counts),
        "scope":"MNQ 18:00 prefix FVGs only; prior full observed extremes, opening range, latest width-2 confirmed 5m/15m swing per side; no prior-session FVGs",
        "poi_reaction_adjudicated":False,"target_ranking_adjudicated":False,
        "visual_clarity_adjudicated":False,"source_rule_confirmed":False,
        "raw_prices_published":False,"signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
