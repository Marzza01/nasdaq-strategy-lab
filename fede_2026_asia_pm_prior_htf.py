"""Prior-session HTF context for Asia PM, aggregate publication only."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta, time
from hashlib import sha256
import json
import numpy as np
from fede_2026_asia_pm_candidates import ROOT, DATA, load, contiguous, aggregate, inspect_day, END, MIN
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs

PUBLIC=ROOT/"reports/fede_2026_asia_pm_prior_htf_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_prior_htf_inventory.json"
TFS=(15,60,240)

def start_for(day):
    return datetime.combine(day-timedelta(days=1),time(18),NY)

def full_session(rows,day):
    return contiguous(rows,start_for(day),1380)

def session_zones(bars,tf):
    if bars is None:
        return []
    n=len(bars)//tf*tf
    return [{"tf":tf,"direction":g.direction,"lower":g.lower,"upper":g.upper,
             "formed":bars[(g.created_index+1)*tf-1]["timestamp"]+MIN}
            for g in detect_fvgs(aggregate(bars[:n],tf),tf)] if n else []

def daily_zones(sessions):
    result=[]
    for a,b,c in zip(sessions,sessions[1:],sessions[2:]):
        if any(x is None for x in (a,b,c)):
            continue
        ah,al=max(x["high"] for x in a),min(x["low"] for x in a)
        ch,cl=max(x["high"] for x in c),min(x["low"] for x in c)
        if ah<cl:
            direction,lo,hi=1,ah,cl
        elif ch<al:
            direction,lo,hi=-1,ch,al
        else:
            continue
        result.append({"tf":1380,"direction":direction,"lower":lo,"upper":hi,
                       "formed":c[-1]["timestamp"]+MIN})
    return result

def prior_pivots(bars):
    result=[]
    if bars is None:
        return result
    for tf in (60,240):
        n=len(bars)//tf*tf
        agg=aggregate(bars[:n],tf)
        for width in (1,2):
            for i in range(width,len(agg)-width):
                neighbors=agg[i-width:i]+agg[i+1:i+width+1]
                for side,field in ((1,"high"),(-1,"low")):
                    v=agg[i][field]
                    if all(side*(v-x[field])>0 for x in neighbors):
                        result.append({"tf":tf,"width":width,"side":side,"price":v,
                            "available":agg[i+width]["timestamp"]+tf*MIN})
    return result

def previous_week(day,by_date):
    # A deliberately strict Mon-Fri observed-session proxy, not calendar certification.
    monday=day-timedelta(days=day.weekday()+7)
    days=[monday+timedelta(days=i) for i in range(5)]
    week=[by_date.get(d) for d in days]
    if any(b is None for b in week):
        return None
    return {"high":max(x["high"] for b in week for x in b),
            "low":min(x["low"] for b in week for x in b),
            "available":week[-1][-1]["timestamp"]+MIN}

class ObservedHistory:
    def __init__(self,rows):
        self.times=sorted(rows)
        self.high=np.array([rows[t]["high"] for t in self.times])
        self.low=np.array([rows[t]["low"] for t in self.times])
        from bisect import bisect_left
        self.search=bisect_left

    def segment(self,start,end):
        if start>end:
            raise ValueError("Future reference")
        a=self.search(self.times,start);b=self.search(self.times,end)
        return a,b

    def zone_state(self,z,cut):
        a,b=self.segment(z["formed"],cut)
        h,l=self.high[a:b],self.low[a:b]
        contact=bool(np.any((h>=z["lower"])&(l<=z["upper"])))
        far=bool(np.any(l<=z["lower"] if z["direction"]==1 else h>=z["upper"]))
        return contact,far

    def reached(self,ref,cut):
        a,b=self.segment(ref["available"],cut)
        return bool(np.any(self.high[a:b]>=ref["price"] if ref["side"]==1 else self.low[a:b]<=ref["price"]))

def inspect(bars,levels,zones,refs,history):
    out=[]
    origin=bars[0]["timestamp"]
    for level in levels:
        if not level["reclaim_in_source_window"]:
            continue
        pen=level["penetration"]
        ptime=origin+pen*MIN
        direction=-level["side"]
        for pair in level["pairs"]:
            cut=pair["inverted_available_minute"]
            ctime=origin+cut*MIN
            current=bars[cut-1]["close"]
            contacts=[]
            for z in zones:
                if z["formed"]>ptime or z["direction"]!=direction:
                    continue
                if not any(b["high"]>=z["lower"] and b["low"]<=z["upper"] for b in bars[pen:cut]):
                    continue
                before,far_before=history.zone_state(z,ptime)
                _,far_now=history.zone_state(z,ctime)
                contacts.append({"tf":z["tf"],"formed":z["formed"].isoformat(),
                    "lower":z["lower"],"upper":z["upper"],"direction":z["direction"],
                    "contact_before_event":before,"far_edge_before_event":far_before,
                    "far_edge_by_decision":far_now,"first_observed_contact_in_event":not before,
                    "close_beyond_near_edge":current>z["upper"] if direction==1 else current<z["lower"]})
            targets=defaultdict(list)
            for r in refs:
                if r["available"]>ctime or r["side"]!=direction or direction*(r["price"]-current)<=0:
                    continue
                targets[r["price"]].append({"kind":r["kind"],"tf":r.get("tf"),
                    "width":r.get("width"),"available":r["available"].isoformat(),
                    "reached_in_observed_bars":history.reached(r,ctime)})
            out.append({"level":level["level"],"ifvg_tf":pair["tf"],"created":pair["created_available_minute"],
                "decision":cut,"penetration":pen,"direction":direction,"prior_poi_contacts":contacts,
                "targets":[{"price":price,"refs":v,"all_observed_unreached":all(not x["reached_in_observed_bars"] for x in v)}
                           for price,v in sorted(targets.items())],
                "selected_poi":None,"selected_target":None,"execution_authorized":False})
    return out

def build():
    rows=load()
    dates=sorted({t.astimezone(NY).date()+timedelta(days=int(t.astimezone(NY).hour>=18))
                  for t in rows if t.astimezone(NY).hour!=17})
    sessions={day:full_session(rows,day) for day in dates}
    daily=daily_zones(list(sessions.values()))
    history=ObservedHistory(rows)
    stats=Counter(); by_tf=Counter(); first_tf=Counter(); details=[]
    for i,day in enumerate(dates):
        bars=contiguous(rows,start_for(day),END)
        if bars is None:
            continue
        prior=sessions[dates[i-1]] if i else None
        zones=[z for z in daily if z["formed"]<=bars[0]["timestamp"]]
        refs=[]
        stats["dates"]+=1
        stats["prior_full_dates"]+=prior is not None
        if prior:
            for tf in TFS:
                zones.extend(session_zones(prior,tf))
            refs.extend({**r,"kind":"prior_session_pivot"} for r in prior_pivots(prior))
        week=previous_week(day,sessions)
        stats["strict_prior_week_dates"]+=week is not None
        if week:
            refs.extend({"kind":"previous_observed_full_mon_fri_week","side":side,
                         "price":week[field],"available":week["available"]} for side,field in ((1,"high"),(-1,"low")))
        records=inspect(bars,inspect_day(bars,prior),zones,refs,history)
        for r in records:
            stats["associations"]+=1
            pois=r["prior_poi_contacts"]
            stats["with_prior_poi_contact"]+=bool(pois)
            stats["with_first_observed_contact"]+=any(z["first_observed_contact_in_event"] for z in pois)
            stats["with_first_contact_and_close_beyond_near_edge"]+=any(z["first_observed_contact_in_event"] and z["close_beyond_near_edge"] for z in pois)
            stats["with_contact_far_edge_not_previously_reached"]+=any(not z["far_edge_before_event"] for z in pois)
            stats["with_prior_target"]+=bool(r["targets"])
            stats["with_observed_unreached_prior_target"]+=any(t["all_observed_unreached"] for t in r["targets"])
            stats["target_price_associations"]+=len(r["targets"])
            stats["unreached_target_price_associations"]+=sum(t["all_observed_unreached"] for t in r["targets"])
            for tf in (*TFS,1380):
                by_tf[str(tf)]+=any(z["tf"]==tf for z in pois)
                first_tf[str(tf)]+=any(z["tf"]==tf and z["first_observed_contact_in_event"] for z in pois)
        details.append({"research_date":day.isoformat(),"records":records})
    return {"input_sha256":sha256(DATA.read_bytes()).hexdigest(),"counts":dict(stats),
        "daily_geometry_zones_total_sample":len(daily),"contact_associations_by_tf":dict(by_tf),
        "first_observed_contact_associations_by_tf":dict(first_tf),
        "scope":"previous complete observed session 15m/1H/4H FVGs and 1H/4H pivots, all available strict full-session Daily triples, strict previous observed Mon-Fri week extremes",
        "observed_history_only":True,"calendar_validated":False,"no_missing_price_imputation":True,
        "poi_reaction_adjudicated":False,"target_selected":False,"definitive_2026_rule_confirmed":False,
        "raw_prices_published":False,"signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
