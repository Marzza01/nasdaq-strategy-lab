"""Audit target paths for all expanded Asia PM inversion identities, not entry gates."""
from collections import Counter
from datetime import timedelta
from hashlib import sha256
import json
import numpy as np
from fede_2026_asia_pm_candidates import ROOT, DATA, load, contiguous, aggregate, OPEN, END, MIN
from fede_2026_asia_pm_prior_htf import start_for, full_session, session_zones, ObservedHistory
from fede_2026_asia_pm_unfiltered_context import PRIVATE as CONTEXT
from fede_2026_asia_pm_scenario_review import inversion_key
from fede_2026_ifvg import detect_ifvg_events
from fede_2026_source_schedule import NY

PUBLIC=ROOT/"reports/fede_2026_asia_pm_expanded_target_path_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_expanded_target_path_inventory.json"
TFS=(1,2,3,5,15)
DEFINITIONS=("geometric","untouched","far_edge_not_reached")

def prepare(zones,history,end):
    """First observed post-formation contact and far edge, timestamped at close."""
    result=[]
    for z in zones:
        a,b=history.segment(z["formed"],end)
        h,l=history.high[a:b],history.low[a:b]
        touches=np.flatnonzero((h>=z["lower"]) & (l<=z["upper"]))
        edges=np.flatnonzero(l<=z["lower"] if z["direction"]==1 else h>=z["upper"])
        result.append({**z,
            "first_touch":history.times[a+int(touches[0])]+MIN if len(touches) else None,
            "first_edge":history.times[a+int(edges[0])]+MIN if len(edges) else None})
    return result

def path_counts(zones,current,target,cut):
    if current==target:
        raise ValueError("Zero-length path")
    lo,hi=sorted((current,target))
    matches=[z for z in zones if z["formed"]<=cut and z["lower"]<hi and z["upper"]>lo]
    untouched=[z for z in matches if z["first_touch"] is None or z["first_touch"]>cut]
    unfilled=[z for z in matches if z["first_edge"] is None or z["first_edge"]>cut]
    def identity(z):
        return {"formed":z["formed"].isoformat(),"direction":z["direction"],
                "lower":z["lower"],"upper":z["upper"]}
    return {"geometric":len(matches),"untouched":len(untouched),"far_edge_not_reached":len(unfilled),
            "single_zone":{k:identity(v[0]) if len(v)==1 else None
                           for k,v in zip(DEFINITIONS,(matches,untouched,unfilled))}}

def review_target(t,bars,history,cut,direction):
    price=t["price"]
    if direction*(price-bars[cut-1]["close"])<=0 or not t["references"]:
        raise ValueError("Invalid directional target")
    origin=bars[0]["timestamp"]
    flags=[]
    for x in t["references"]:
        r=x["reference"]
        if r["side"]!=direction or r["price"]!=price:
            raise ValueError("Target reference mismatch")
        if x["source"]=="current":
            start=r["available"]
            if not 0<=start<=cut:
                raise ValueError("Future current reference")
            field="high" if direction==1 else "low"
            hit=any(direction*(b[field]-price)>=0 for b in bars[start:cut])
        elif x["source"]=="prior":
            from datetime import datetime
            when=datetime.fromisoformat(r["available"])
            hit=history.reached({**r,"available":when},origin+cut*MIN)
        else:
            raise ValueError("Unknown target provenance")
        if type(x["observed_reached"]) is not bool or hit!=x["observed_reached"]:
            raise ValueError("Target reach mismatch")
        flags.append(hit)
    if t["all_observed_unreached"]!=not_any(flags):
        raise ValueError("Target aggregate mismatch")
    return not_any(flags)

def not_any(flags):
    return not any(flags)

def build():
    rows=load()
    dates=sorted({t.astimezone(NY).date()+timedelta(days=int(t.astimezone(NY).hour>=18))
                  for t in rows if t.astimezone(NY).hour!=17})
    history=ObservedHistory(rows)
    cohort=json.loads(CONTEXT.read_text(encoding="utf-8"))
    indexed={d["research_date"]:d for d in cohort}
    if len(indexed)!=len(cohort) or set(indexed)!={d.isoformat() for d in dates}:
        raise ValueError("Cohort dates mismatch")
    counts=Counter()
    stats={scope:{d:Counter() for d in DEFINITIONS} for scope in ("current","current_plus_prior")}
    sensitivity={d:Counter() for d in DEFINITIONS}
    details=[]
    for i,day in enumerate(dates):
        bars=contiguous(rows,start_for(day),END)
        if bars is None:
            raise ValueError("Missing evening prefix")
        origin=bars[0]["timestamp"]
        prior=full_session(rows,dates[i-1]) if i else None
        counts["dates"]+=1
        counts["dates_with_full_prior"]+=prior is not None
        current={tf:prepare(session_zones(bars,tf),history,origin+END*MIN) for tf in TFS}
        previous={tf:prepare(session_zones(prior,tf),history,origin+END*MIN) if prior else [] for tf in TFS}
        expected=set()
        for tf in (1,5,15):
            for e in detect_ifvg_events(aggregate(bars,tf),tf):
                c=(e.created_index+1)*tf;cut=(e.inverted_index+1)*tf
                if OPEN<=cut<END:
                    expected.add(inversion_key(day.isoformat(),tf,c,cut,e.signal_direction))
        seen=set(); records=[]
        for r in indexed[day.isoformat()]["records"]:
            tf,c,cut,direction=(r[k] for k in ("tf","created","decision","direction"))
            key=inversion_key(day.isoformat(),tf,c,cut,direction)
            if key in seen or key not in expected or r["model"] is not None or r["execution_authorized"]:
                raise ValueError("Invalid cohort identity")
            seen.add(key)
            counts["inversions"]+=1
            counts["inversions_prior_unavailable"]+=prior is None
            counts["inversions_without_target"]+=not r["targets"]
            reviewed=[];eligible={scope:{d:False for d in DEFINITIONS} for scope in stats}
            target_prices=set()
            for t in r["targets"]:
                price=t["price"]
                if price in target_prices:
                    raise ValueError("Duplicate price")
                target_prices.add(price)
                unreached=review_target(t,bars,history,cut,direction)
                counts["target_price_inversions"]+=1
                counts["observed_unreached_target_price_inversions"]+=unreached
                paths={"current":{str(k):path_counts(v,bars[cut-1]["close"],price,origin+cut*MIN) for k,v in current.items()},
                       "current_plus_prior":{str(k):path_counts(v+previous[k],bars[cut-1]["close"],price,origin+cut*MIN) for k,v in current.items()} if prior else None}
                for scope,values in paths.items():
                    if values is None:
                        continue
                    for definition in DEFINITIONS:
                        options=[k for k,v in values.items() if v[definition]==1]
                        if not unreached:
                            continue
                        ss=stats[scope][definition]
                        ss["unreached_prices_reviewed"]+=1
                        ss["same_tf_single"]+=str(tf) in options
                        ss["any_tf_single"]+=bool(options)
                        ss["multiple_tf_single"]+=len(options)>1
                        ss["alternative_only"]+=bool(options) and str(tf) not in options
                        eligible[scope][definition]|=bool(options)
                if unreached and prior:
                    for definition in DEFINITIONS:
                        a=paths["current"][str(tf)][definition]
                        b=paths["current_plus_prior"][str(tf)][definition]
                        ss=sensitivity[definition]
                        ss["paired_unreached_prices"]+=1
                        ss["count_changed"]+=a!=b
                        ss["single_lost"]+=a==1 and b!=1
                        ss["single_gained"]+=a!=1 and b==1
                reviewed.append({"price":price,"observed_unreached":unreached,"paths":paths})
            for scope,values in eligible.items():
                if scope=="current_plus_prior" and prior is None:
                    continue
                for definition,flag in values.items():
                    stats[scope][definition]["inversions_with_any_tf_single"]+=flag
            records.append({"tf":tf,"created":c,"decision":cut,"direction":direction,
                "targets":reviewed,"prior_full_session_available":prior is not None,
                "selected_target":None,"selected_timeframe":None,"visual_clarity":None,
                "model":None,"execution_authorized":False})
        if seen!=expected:
            raise ValueError("Incomplete cohort")
        details.append({"research_date":day.isoformat(),"records":records})
    return {"source_hashes":{"MNQ":sha256(DATA.read_bytes()).hexdigest(),"context":sha256(CONTEXT.read_bytes()).hexdigest()},
        "counts":dict(counts),"unreached_path_counts":{k:{d:dict(v) for d,v in x.items()} for k,x in stats.items()},
        "same_tf_history_sensitivity":{k:dict(v) for k,v in sensitivity.items()},
        "scope":"all archived directional target-price/inversion combinations; current prefix and optional immediately previous complete observed session; 1/2/3/5/15m full buckets; observed lifecycle through decision",
        "prior_missing_not_zero":True,"geometric_single_not_visual_clarity":True,"source_rule_adjudicated":False,
        "raw_prices_published":False,"signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
