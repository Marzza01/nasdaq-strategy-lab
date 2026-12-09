"""Causal local-leg path sensitivity, not a source-approved leg or entry rule."""
from collections import Counter
from datetime import datetime,timedelta
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,aggregate,OPEN,END,MIN
from fede_2026_asia_pm_prior_htf import start_for,session_zones,ObservedHistory
from fede_2026_asia_pm_structure_context import pivots
from fede_2026_asia_pm_unfiltered_context import PRIVATE as CONTEXT
from fede_2026_asia_pm_preinversion_path import PRIVATE as PREPATH,identity,trigger_relation
from fede_2026_asia_pm_adjudication import PRIVATE as PACKETS
from fede_2026_asia_pm_expanded_target_path import prepare,path_counts,DEFINITIONS
from fede_2026_asia_pm_scenario_review import inversion_key
from fede_2026_ifvg import detect_ifvg_events
from fede_2026_source_schedule import NY

PUBLIC=ROOT/"reports/fede_2026_asia_pm_local_leg_path_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_local_leg_path_inventory.json"
TFS=(1,5,15)
WIDTHS=(1,2)
ANCHORS=("formation","inversion_bar_start")
CONFIGS=tuple(f"{tf}m_w{w}" for tf in TFS for w in WIDTHS)+("latest_reclaim_penetration","latest_reclaim_close")

def pivot_anchor(refs,cut,direction):
    # A bearish setup's opposing bullish leg starts at a low; bullish starts at a high.
    known=[r for r in refs if r["available"]<=cut and r["side"]==direction]
    if not known:
        return None
    latest=max(known,key=lambda r:r["pivot"])
    return {"start":latest["pivot"],"available":latest["available"]}

def reclaim_anchors(records,cut):
    known=[r for r in records if r["reclaim"]<=cut]
    if not known:
        return None,None
    latest=max(r["reclaim"] for r in known)
    tied=[r for r in known if r["reclaim"]==latest]
    # If simultaneous recoveries disagree on penetration, do not invent a tie order.
    starts={r["penetration"]-1 for r in tied}
    if any(not 0<=x<latest for x in starts):
        raise ValueError("Invalid recovery clock")
    return ({"start":next(iter(starts)),"available":latest} if len(starts)==1 else None,
            {"start":latest,"available":latest})

def local_zones(zones,origin,start,cut,tf):
    return [z for z in zones if z["formed"]<=origin+cut*MIN and
            z["formed"]-3*tf*MIN>=origin+start*MIN]

def evaluate(zones,origin,anchor,cut,tf,direction,trigger,price,targets):
    if anchor is None:
        return {"state":"unavailable","anchor":None,"targets":[]}
    if not 0<=anchor["start"]<=anchor["available"]<=cut:
        raise ValueError("Noncausal anchor")
    eligible=local_zones(zones,origin,anchor["start"],cut,tf)
    present=any(identity(z)==trigger for z in eligible)
    results=[]
    for t in targets:
        target=t["price"]
        relation=trigger_relation(price,target,direction,trigger[2],trigger[3])
        modes={}
        for mode,group in (("all",eligible),("opposing_only",[z for z in eligible if z["direction"]==-direction])):
            counts=path_counts(group,price,target,origin+cut*MIN)
            modes[mode]={d:{"count":counts[d],"unique_trigger":identity(counts["single_zone"][d])==trigger}
                         for d in DEFINITIONS}
        results.append({"price":target,"relation":relation,"modes":modes})
    return {"state":"trigger_in_leg" if present else "trigger_outside_leg","anchor":anchor,"targets":results}

def index(days):
    out={}; dates=set()
    for day in days:
        d=day["research_date"]
        if d in dates: raise ValueError("Duplicate date")
        dates.add(d)
        for r in day["records"]:
            k=inversion_key(d,r["tf"],r["created"],r["decision"],r["direction"])
            if k in out or r.get("execution_authorized") or r.get("selected_model") is not None or r.get("model") is not None:
                raise ValueError("Duplicate or promoted identity")
            out[k]=r
    return out,dates

def example_check(rows):
    # Same-close inversion diagnostic, not complete path count and not exact source feed.
    result={}
    for name,day,begin,end,decision in (("M1","2026-08-17","09:24","09:36","09:32"),
                                        ("M2","2026-08-19","09:36","09:50","09:46")):
        origin=datetime.fromisoformat(day+"T"+begin).replace(tzinfo=NY)
        last=datetime.fromisoformat(day+"T"+end).replace(tzinfo=NY)
        bars=[rows[origin+i*MIN] for i in range(int((last-origin).total_seconds()/60)+1)]
        cut=int((datetime.fromisoformat(day+"T"+decision).replace(tzinfo=NY)-origin).total_seconds()/60)
        events=[e for e in detect_ifvg_events(bars,1) if e.signal_direction==-1 and e.inverted_index==cut]
        configs={}
        for w in WIDTHS:
            # Use only the bounded local sample, not an inferred source leg.
            a=pivot_anchor(pivots(bars,1,w,bars[0]["timestamp"]),cut,-1)
            configs[f"1m_w{w}"]={"anchor_clock":(origin+a["start"]*MIN).strftime("%H:%M") if a else None,
                "available_clock":(origin+a["available"]*MIN).strftime("%H:%M") if a else None,
                "same_close_inversions_in_leg":sum(e.created_index-2>=a["start"] for e in events) if a else None}
        result[name]={"same_close_inversions":len(events),"configs":configs}
    return result

def build():
    rows=load(); history=ObservedHistory(rows)
    paths={"prepath":PREPATH,"context":CONTEXT,"packets":PACKETS}
    indexed={k:index(json.loads(p.read_text(encoding="utf-8"))) for k,p in paths.items()}
    base,dates=indexed["packets"]
    if any(set(a)!=set(base) or ds!=dates for a,ds in indexed.values()):
        raise ValueError("Cohort mismatch")
    stats={a:{c:Counter() for c in CONFIGS} for a in ANCHORS}
    totals=Counter(); details=[]
    for day in sorted(dates):
        from datetime import date
        bars=contiguous(rows,start_for(date.fromisoformat(day)),END)
        if bars is None: raise ValueError("Missing prefix")
        origin=bars[0]["timestamp"]
        zones={tf:prepare(session_zones(bars,tf),history,origin+END*MIN) for tf in TFS}
        refs={(tf,w):pivots(bars,tf,w,origin) for tf in TFS for w in WIDTHS}
        expected={}
        for tf in TFS:
            for e in detect_ifvg_events(aggregate(bars,tf),tf):
                c=(e.created_index+1)*tf;cut=(e.inverted_index+1)*tf
                if OPEN<=cut<END:
                    expected[inversion_key(day,tf,c,cut,e.signal_direction)]=(e.lower,e.upper)
        daykeys={k for k in base if k[0]==day}
        if daykeys!=set(expected): raise ValueError("Incomplete cohort")
        records=[]
        for k in sorted(daykeys):
            _,tf,c,cut,direction=k
            r=base[k];lo,hi=r["trigger"]["lower"],r["trigger"]["upper"]
            if expected[k]!=(lo,hi): raise ValueError("Trigger bounds mismatch")
            trigger=(origin+c*MIN,-direction,lo,hi)
            pp=indexed["prepath"][0][k];ctx=indexed["context"][0][k]
            totals["inversions"]+=1
            views={}
            for name,at in (("formation",c),("inversion_bar_start",cut-tf)):
                av=pp["anchors"][name]
                if av["available_minute"]!=at or not c<=at<cut:
                    raise ValueError("Anchor mismatch")
                targets=av["targets"];price=bars[at-1]["close"]
                # Targets already frozen at this anchor; retrospective reach flags never used.
                if len({t["price"] for t in targets})!=len(targets):
                    raise ValueError("Duplicate target")
                anchors={f"{t}m_w{w}":pivot_anchor(p,at,direction) for (t,w),p in refs.items()}
                a,b=reclaim_anchors(ctx["liquidity"],at)
                anchors.update(latest_reclaim_penetration=a,latest_reclaim_close=b)
                view={}
                for config,anchor in anchors.items():
                    result=evaluate(zones[tf],origin,anchor,at,tf,direction,trigger,price,targets)
                    view[config]=result
                    s=stats[name][config]
                    s["inversions"]+=1
                    s[result["state"]]+=1
                    if anchor is None: continue
                    s["with_frozen_targets"]+=bool(targets)
                    for mode in ("all","opposing_only"):
                        for d in DEFINITIONS:
                            count=sum(t["relation"]=="full_zone" and t["modes"][mode][d]["unique_trigger"] for t in result["targets"])
                            s[f"{mode}_{d}_full_trigger_prices"]+=count
                            s[f"{mode}_{d}_inversions"]+=bool(count)
                totals[name+"_any_all_geometric"]+=any(t["relation"]=="full_zone" and t["modes"]["all"]["geometric"]["unique_trigger"]
                    for v in view.values() for t in v["targets"])
                views[name]=view
            records.append({"tf":tf,"created":c,"decision":cut,"direction":direction,"anchors":views,
                            "selected_leg":None,"selected_model":None,"execution_authorized":False})
        details.append({"research_date":day,"records":records})
    return {"source_hashes":{"MNQ":sha256(DATA.read_bytes()).hexdigest(),**{k:sha256(p.read_bytes()).hexdigest() for k,p in paths.items()}},
        "dates":len(dates),"counts":dict(totals),"configurations":{a:{k:dict(v) for k,v in x.items()} for a,x in stats.items()},
        "bounded_MNQ_source_example_diagnostic":example_check(rows),
        "scope":"current-session same-TF FVGs whose entire formation triplet starts at or after a known pivot/reclaim anchor; frozen pre-inversion targets",
        "historical_inversion_conditioned_cohort":True,"reclaim_references_frozen_at_formation":True,
        "source_leg_adjudicated":False,"raw_prices_published":False,"signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,separators=(",",":"))+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({"counts":r["counts"],"examples":r["bounded_MNQ_source_example_diagnostic"],
          "configs":{a:{k:{z:v.get(z,0) for z in ("unavailable","trigger_in_leg","trigger_outside_leg","all_geometric_inversions","opposing_only_geometric_inversions","all_untouched_inversions")} for k,v in x.items()} for a,x in r["configurations"].items()}},indent=2))
