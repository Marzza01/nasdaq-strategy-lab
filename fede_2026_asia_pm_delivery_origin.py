"""Candle-series origin and CISD anchor sensitivity; historical hypotheses only."""
from collections import Counter
from datetime import date,datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,aggregate,OPEN,END,MIN
from fede_2026_asia_pm_prior_htf import start_for,session_zones,ObservedHistory
from fede_2026_asia_pm_local_leg_path import index,evaluate
from fede_2026_asia_pm_preinversion_path import PRIVATE as PREPATH
from fede_2026_asia_pm_adjudication import PRIVATE as PACKETS
from fede_2026_asia_pm_expanded_target_path import prepare,DEFINITIONS
from fede_2026_asia_pm_scenario_review import inversion_key
from fede_2026_ifvg import detect_ifvg_events
from fede_2026_source_schedule import NY

PUBLIC=ROOT/"reports/fede_2026_asia_pm_delivery_origin_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_delivery_origin_inventory.json"
TFS=(1,5,15)
FREEZES=("formation","inversion_bar_start")
LEVELS=("first_opposite_open","last_opposite_open","last_opposite_close","next_completed_candle_open")
ORIGINS=("run_start","one_preceding_bar")

def opposite_run(bars,tf,cut,direction):
    """Latest contiguous strictly opposing bodies known at cut; doji breaks a run."""
    if direction not in (-1,1) or cut<0 or cut//tf>len(bars):
        raise ValueError("Invalid run cutoff")
    n=cut//tf
    i=next((i for i in range(n-1,-1,-1) if direction*(bars[i]["close"]-bars[i]["open"])<0),None)
    if i is None:
        return None
    first=i
    while first>0 and direction*(bars[first-1]["close"]-bars[first-1]["open"])<0:
        first-=1
    ended=i+1<n
    values={
        "first_opposite_open":bars[first]["open"],
        "last_opposite_open":bars[i]["open"],
        "last_opposite_close":bars[i]["close"],
        "next_completed_candle_open":bars[i+1]["open"] if ended else None}
    return {"start":first*tf,"last":i*tf,"available":(i+1)*tf,
            "ended_by_freeze":ended,"length":i-first+1,
            "levels":values,"next_open_available":(i+2)*tf if ended else None}

def close_observations(bars,tf,freeze,decision,direction,run):
    if run is None:
        return {k:{"state":"unavailable","first_postfreeze_close":None} for k in LEVELS}
    result={}
    for k,price in run["levels"].items():
        if price is None:
            result[k]={"state":"unavailable","first_postfreeze_close":None}
            continue
        available=run["next_open_available"] if k=="next_completed_candle_open" else run["available"]
        if available>freeze:
            raise ValueError("Future anchor")
        known=any(direction*(bars[j-1]["close"]-price)>0 for j in range(available//tf+1,freeze//tf+1))
        # A completed bar whose START is at/after freeze, never a straddling bar.
        first=next((j*tf for j in range((freeze+tf-1)//tf+1,decision//tf+1)
                    if direction*(bars[j-1]["close"]-price)>0),None)
        state="already_beyond_observed" if known else "not_observed" if first is None else "strictly_before_decision" if first<decision else "same_decision"
        result[k]={"state":state,"first_postfreeze_close":first}
    return result

def leg_origins(run,tf,freeze):
    if run is None:
        return {k:None for k in ORIGINS}
    return {"run_start":{"start":run["start"],"available":freeze},
            "one_preceding_bar":{"start":run["start"]-tf,"available":freeze} if run["start"]>=tf else None}

def examples(rows):
    result={}
    for name,day,start,end,inv in (("M1","2026-08-17","09:24","09:36","09:32"),
                                    ("M2","2026-08-19","09:36","09:50","09:46")):
        origin=datetime.fromisoformat(day+"T"+start).replace(tzinfo=NY)
        last=datetime.fromisoformat(day+"T"+end).replace(tzinfo=NY)
        bars=contiguous(rows,origin,int((last-origin).total_seconds()//60)+1)
        if bars is None: raise ValueError("Example coverage")
        freeze=int((datetime.fromisoformat(day+"T"+inv).replace(tzinfo=NY)-origin).total_seconds()//60)
        events=[e for e in detect_ifvg_events(bars,1) if e.signal_direction==-1 and e.inverted_index==freeze]
        run=opposite_run(bars,1,freeze,-1)
        origins=leg_origins(run,1,freeze)
        result[name]={"same_close_inversions":len(events),
            "origins":{k:{"clock":(origin+a["start"]*MIN).strftime("%H:%M") if a else None,
                          "retained_triplets":sum(e.created_index-2>=a["start"] for e in events) if a else None}
                       for k,a in origins.items()},
            "close_states":{k:v["state"] for k,v in close_observations(bars,1,freeze,freeze+1,-1,run).items()}}
    return result

def build():
    rows=load(); history=ObservedHistory(rows)
    base,dates=index(json.loads(PACKETS.read_text(encoding="utf-8")))
    pre,ds=index(json.loads(PREPATH.read_text(encoding="utf-8")))
    if set(base)!=set(pre) or dates!=ds: raise ValueError("Cohort mismatch")
    stats={f:{str(tf):Counter() for tf in TFS} for f in FREEZES}
    totals=Counter();details=[]
    for day in sorted(dates):
        bars=contiguous(rows,start_for(date.fromisoformat(day)),END)
        if bars is None: raise ValueError("Missing prefix")
        origin=bars[0]["timestamp"]
        candles={tf:aggregate(bars,tf) for tf in TFS}
        zones={tf:prepare(session_zones(bars,tf),history,origin+END*MIN) for tf in TFS}
        expected={}
        for tf in TFS:
            for e in detect_ifvg_events(candles[tf],tf):
                c=(e.created_index+1)*tf;cut=(e.inverted_index+1)*tf
                if OPEN<=cut<END:
                    expected[inversion_key(day,tf,c,cut,e.signal_direction)]=(e.lower,e.upper)
        daykeys={k for k in base if k[0]==day}
        if daykeys!=set(expected): raise ValueError("Incomplete cohort")
        records=[]
        for k in sorted(daykeys):
            _,tf,c,cut,direction=k
            lo,hi=expected[k]
            if (lo,hi)!=(base[k]["trigger"]["lower"],base[k]["trigger"]["upper"]): raise ValueError("Trigger mismatch")
            trigger=(origin+c*MIN,-direction,lo,hi)
            views={}
            totals["inversions"]+=1
            for name,freeze in (("formation",c),("inversion_bar_start",cut-tf)):
                archived=pre[k]["anchors"][name]
                if archived["available_minute"]!=freeze: raise ValueError("Freeze mismatch")
                targets=archived["targets"]
                if len({t["price"] for t in targets})!=len(targets): raise ValueError("Duplicate target")
                run=opposite_run(candles[tf],tf,freeze,direction)
                origins=leg_origins(run,tf,freeze)
                close=close_observations(candles[tf],tf,freeze,cut,direction,run)
                st=stats[name][str(tf)]
                st["inversions"]+=1
                st["run_available"]+=run is not None
                st["run_ended"]+=bool(run and run["ended_by_freeze"])
                if run:
                    a=run["levels"]["next_completed_candle_open"]
                    st["next_open_differs_from_last_close"]+=a is not None and a!=run["levels"]["last_opposite_close"]
                for level,v in close.items(): st[level+"_"+v["state"]]+=1
                st["different_level_states"]+=len({v["state"] for v in close.values() if v["state"]!="unavailable"})>1
                legviews={}
                for kind,a in origins.items():
                    v=evaluate(zones[tf],origin,a,freeze,tf,direction,trigger,bars[freeze-1]["close"],targets)
                    st[kind+"_"+v["state"]]+=1
                    for definition in DEFINITIONS:
                        matches=sum(t["relation"]=="full_zone" and t["modes"]["all"][definition]["unique_trigger"] for t in v["targets"])
                        st[kind+"_"+definition+"_inversions"]+=bool(matches)
                    legviews[kind]=v
                views[name]={"run":run,"close_observations":close,"origins":legviews}
            records.append({"tf":tf,"created":c,"decision":cut,"direction":direction,"views":views,
                            "selected_origin":None,"selected_cisd_level":None,"execution_authorized":False})
        details.append({"research_date":day,"records":records})
    return {"source_hashes":{"MNQ":sha256(DATA.read_bytes()).hexdigest(),"packets":sha256(PACKETS.read_bytes()).hexdigest(),"prepath":sha256(PREPATH.read_bytes()).hexdigest()},
        "dates":len(dates),"counts":dict(totals),"by_freeze_and_tf":{f:{tf:dict(v) for tf,v in z.items()} for f,z in stats.items()},
        "bounded_MNQ_source_example_diagnostic":examples(rows),
        "scope":"same-TF opposing body runs at two causal freezes; four historical level proxies; two local leg origins; pre-frozen target prices",
        "historical_inversion_conditioned_cohort":True,"postfreeze_observations_retrospective":True,
        "cisd_requires_source_context_not_just_body_close":True,"source_origin_adjudicated":False,
        "definitive_cisd_rule_confirmed":False,"raw_prices_published":False,"signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,separators=(",",":"))+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({"counts":r["counts"],"examples":r["bounded_MNQ_source_example_diagnostic"],
        "summary":{f:{tf:{k:v.get(k,0) for k in ("inversions","run_available","run_ended","next_open_differs_from_last_close","different_level_states","run_start_geometric_inversions","one_preceding_bar_geometric_inversions","first_opposite_open_same_decision","last_opposite_close_same_decision")} for tf,v in z.items()} for f,z in r["by_freeze_and_tf"].items()}},indent=2))
