"""Trigger-inclusive path sensitivity at causal pre-inversion snapshots."""
from collections import Counter
from datetime import timedelta, datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT, DATA, load, contiguous, aggregate, inspect_day, OPEN, END, MIN
from fede_2026_asia_pm_prior_htf import start_for, full_session, session_zones, prior_pivots, previous_week, ObservedHistory
from fede_2026_asia_pm_poi_targets import pivot_refs
from fede_2026_asia_pm_unfiltered_context import targets_context
from fede_2026_asia_pm_expanded_target_path import prepare, path_counts, DEFINITIONS
from fede_2026_asia_pm_adjudication import PRIVATE as PACKETS
from fede_2026_asia_pm_scenario_review import inversion_key
from fede_2026_ifvg import detect_ifvg_events
from fede_2026_source_schedule import NY

PUBLIC=ROOT/"reports/fede_2026_asia_pm_preinversion_path_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_preinversion_path_inventory.json"
ANCHORS=("formation","inversion_bar_start","last_minute_before_close")
SCOPES=("current","current_plus_prior")

def identity(z):
    if z is None:
        return None
    return (datetime.fromisoformat(z["formed"]) if isinstance(z["formed"],str) else z["formed"],
            z["direction"],z["lower"],z["upper"])

def trigger_relation(start,target,direction,lower,upper):
    near,far=(lower,upper) if direction==1 else (upper,lower)
    if direction*(target-start)<=0:
        raise ValueError("Non-directional target")
    if direction*(start-far)>=0 or direction*(target-near)<=0:
        return "excluded"
    if direction*(start-near)<=0 and direction*(target-far)>=0:
        return "full_zone"
    return "partial_zone"

def classify_path(zones,start,target,cut,trigger,direction):
    counts=path_counts(zones,start,target,cut)
    relation=trigger_relation(start,target,direction,trigger[2],trigger[3])
    matches=[z for z in zones if identity(z)==trigger and z["formed"]<=cut]
    if len(matches)!=1:
        raise ValueError("Trigger identity not unique and known")
    flags={}
    for d in DEFINITIONS:
        z=counts["single_zone"][d]
        flags[d]="not_single" if z is None else "trigger" if identity(z)==trigger else "other_zone"
    if relation=="excluded" and "trigger" in flags.values():
        raise ValueError("Excluded trigger counted")
    return {"relation":relation,"counts":{d:counts[d] for d in DEFINITIONS},"single_identity":flags}

def reached_by_decision(t,bars,history,cut,direction):
    price=t["price"]
    origin=bars[0]["timestamp"]
    result=[]
    for item in t["references"]:
        r=item["reference"]
        if item["source"]=="current":
            field="high" if direction==1 else "low"
            hit=any(direction*(b[field]-price)>=0 for b in bars[r["available"]:cut])
        elif item["source"]=="prior":
            hit=history.reached({**r,"available":datetime.fromisoformat(r["available"])},origin+cut*MIN)
        else:
            raise ValueError("Unknown provenance")
        result.append(hit)
    return any(result)

def build():
    rows=load()
    dates=sorted({t.astimezone(NY).date()+timedelta(days=int(t.astimezone(NY).hour>=18))
                  for t in rows if t.astimezone(NY).hour!=17})
    history=ObservedHistory(rows)
    sessions={d:full_session(rows,d) for d in dates}
    packets=json.loads(PACKETS.read_text(encoding="utf-8"))
    indexed={d["research_date"]:d for d in packets}
    if len(indexed)!=len(packets) or set(indexed)!={d.isoformat() for d in dates}:
        raise ValueError("Packet date mismatch")
    stats={a:{s:Counter() for s in SCOPES} for a in ANCHORS}
    summary=Counter(); details=[]
    for i,day in enumerate(dates):
        bars=contiguous(rows,start_for(day),END)
        if bars is None:
            raise ValueError("Missing prefix")
        origin=bars[0]["timestamp"]
        prior=sessions[dates[i-1]] if i else None
        levels=inspect_day(bars,prior); pivots=pivot_refs(bars)
        refs=[{**r,"kind":"prior_session_pivot"} for r in prior_pivots(prior)] if prior else []
        week=previous_week(day,sessions)
        if week:
            refs.extend({"kind":"strict_prior_week","side":s,"price":week[f],"available":week["available"]} for s,f in ((1,"high"),(-1,"low")))
        current={tf:prepare(session_zones(bars,tf),history,origin+END*MIN) for tf in (1,5,15)}
        previous={tf:prepare(session_zones(prior,tf),history,origin+END*MIN) if prior else [] for tf in (1,5,15)}
        expected={}
        for tf in (1,5,15):
            for e in detect_ifvg_events(aggregate(bars,tf),tf):
                c=(e.created_index+1)*tf;cut=(e.inverted_index+1)*tf
                if OPEN<=cut<END:
                    expected[inversion_key(day.isoformat(),tf,c,cut,e.signal_direction)]=(e.lower,e.upper)
        seen=set(); records=[]
        for r in indexed[day.isoformat()]["records"]:
            tf,c,cut,direction=(r[k] for k in ("tf","created","decision","direction"))
            key=inversion_key(day.isoformat(),tf,c,cut,direction)
            lo,hi=r["trigger"]["lower"],r["trigger"]["upper"]
            if key in seen or expected.get(key)!=(lo,hi) or r["selected_model"] is not None or r["execution_authorized"]:
                raise ValueError("Packet identity or promotion mismatch")
            seen.add(key); summary["inversions"]+=1
            trigger=(origin+c*MIN,-direction,lo,hi)
            anchors={"formation":c,"inversion_bar_start":cut-tf,"last_minute_before_close":cut-1}
            decision_prices={t["price"] for t in r["targets"] if t["observed_unreached"]}
            views={}
            for name,at in anchors.items():
                if not c<=at<cut:
                    raise ValueError("Invalid pre-inversion anchor")
                price=bars[at-1]["close"]; timestamp=origin+at*MIN
                frozen=targets_context(bars,levels,pivots,refs,history,at,direction)
                frozen=[t for t in frozen if t["all_observed_unreached"]]
                target_views=[]
                for t in frozen:
                    hit=reached_by_decision(t,bars,history,cut,direction)
                    paths={"current":classify_path(current[tf],price,t["price"],timestamp,trigger,direction),
                           "current_plus_prior":classify_path(current[tf]+previous[tf],price,t["price"],timestamp,trigger,direction) if prior else None}
                    for scope,v in paths.items():
                        if v is None: continue
                        s=stats[name][scope]
                        s["frozen_prices"]+=1
                        s["target_reached_by_decision"]+=hit
                        s["also_unreached_decision_inventory"]+=t["price"] in decision_prices
                        s["relation_"+v["relation"]]+=1
                        for definition,kind in v["single_identity"].items():
                            s[definition+"_"+kind]+=1
                            s[definition+"_full_trigger_single"]+=kind=="trigger" and v["relation"]=="full_zone"
                    target_views.append({"price":t["price"],"reached_by_decision":hit,
                        "also_unreached_decision_inventory":t["price"] in decision_prices,"paths":paths})
                for scope in SCOPES:
                    if scope=="current_plus_prior" and prior is None: continue
                    s=stats[name][scope]
                    s["inversions_reviewed"]+=1
                    s["inversions_with_frozen_target"]+=bool(target_views)
                    for definition in DEFINITIONS:
                        s[definition+"_inversions_with_full_trigger_single"]+=any(
                            v["paths"][scope]["relation"]=="full_zone" and
                            v["paths"][scope]["single_identity"][definition]=="trigger" for v in target_views)
                views[name]={"available_minute":at,"targets":target_views}
            records.append({"tf":tf,"created":c,"decision":cut,"direction":direction,"anchors":views,
                            "selected_model":None,"selected_target":None,"execution_authorized":False})
        if seen!=set(expected):
            raise ValueError("Missing packet identities")
        details.append({"research_date":day.isoformat(),"records":records})
    return {"source_hashes":{"MNQ":sha256(DATA.read_bytes()).hexdigest(),"packets":sha256(PACKETS.read_bytes()).hexdigest()},
        "dates":len(details),"counts":dict(summary),"anchor_stats":{a:{s:dict(v) for s,v in x.items()} for a,x in stats.items()},
        "scope":"same-TF paths at formation, inversion-bar start, last completed minute before inversion close; targets independently inventoried and frozen at anchor",
        "cohort_conditioned_on_later_historical_inversion":True,"decision_reach_is_retrospective_only":True,
        "source_path_rule_adjudicated":False,"raw_prices_published":False,"signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
