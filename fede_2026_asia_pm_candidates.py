"""Isolated Asia PM geometry inventory. Detailed prices remain local."""
from collections import Counter
from datetime import datetime, timedelta, time, timezone
from hashlib import sha256
from pathlib import Path
import csv
import json
from math import isfinite
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_ifvg_events

ROOT=Path(__file__).resolve().parent
DATA=ROOT/"data/multialphas_sample/MNQ_1m_sample.csv"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_candidate_inventory.json"
PUBLIC=ROOT/"reports/fede_2026_asia_pm_candidate_summary_2026-12-08.json"
MIN=timedelta(minutes=1)
OPEN=120
END=210
TFS=(1,5,15)

def load(path=DATA):
    rows={}
    with path.open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            t=datetime.fromisoformat(r["timestamp"])
            if t.utcoffset() is None or t.second or t.microsecond:
                raise ValueError("Invalid timestamp")
            t=t.astimezone(timezone.utc)
            if t in rows:
                raise ValueError("Duplicate minute")
            o,h,l,c=(float(r[k]) for k in ("open","high","low","close"))
            if not all(isfinite(x) and x>0 for x in (o,h,l,c)) or not l<=min(o,c)<=max(o,c)<=h:
                raise ValueError("Invalid OHLC")
            rows[t]={"timestamp":t,"open":o,"high":h,"low":l,"close":c}
    return rows

def contiguous(rows,start,n):
    start=start.astimezone(timezone.utc)
    values=[rows.get(start+i*MIN) for i in range(n)]
    return values if all(v is not None for v in values) else None

def aggregate(bars,tf):
    if tf<=0 or len(bars)%tf:
        raise ValueError("Complete buckets required")
    if any(b["timestamp"]!=bars[0]["timestamp"]+i*MIN for i,b in enumerate(bars)):
        raise ValueError("Noncontiguous input")
    return [{"timestamp":g[0]["timestamp"],"open":g[0]["open"],
             "high":max(x["high"] for x in g),"low":min(x["low"] for x in g),
             "close":g[-1]["close"]}
            for i in range(0,len(bars),tf) for g in [bars[i:i+tf]]]

def first_reclaim(bars,price,side,available_index):
    """First intersection/penetration, then first strict close back inside.
    Only post-availability bars. A prior completed reclaim consumes this proxy.
    """
    penetration=None
    prior=None
    outside=False
    for i in range(available_index,len(bars)):
        b=bars[i]
        o,h,l,c=(b[k] for k in ("open","high","low","close"))
        # Do not assume a gap-open outside crossed the reference intrabar.
        if penetration is None and l<=price<=h and (
            (side==1 and h>price and (o<=price or prior is not None and prior<=price)) or
            (side==-1 and l<price and (o>=price or prior is not None and prior>=price))):
            penetration=i
        if penetration is not None:
            outside=outside or side*(c-price)>0
            if side*(c-price)<0:
                return {"penetration":penetration,"reclaim":i,"outside_close_before_reclaim":outside,
                        "same_bar":penetration==i}
        prior=c
    return {"penetration":penetration,"reclaim":None,"outside_close_before_reclaim":outside,"same_bar":False}

def inspect_day(bars,prior):
    if len(bars)!=END:
        raise ValueError("Expected complete opening prefix")
    aggregate(bars,1)
    levels=[("opening_18_20_high",max(b["high"] for b in bars[:OPEN]),1,OPEN),
            ("opening_18_20_low",min(b["low"] for b in bars[:OPEN]),-1,OPEN)]
    if prior is not None:
        if len(prior)!=1380:
            raise ValueError("Incomplete prior full session")
        aggregate(prior,1)
        if prior[-1]["timestamp"]+MIN>bars[0]["timestamp"]:
            raise ValueError("Future prior session")
        levels.extend([("previous_full_observed_high",max(b["high"] for b in prior),1,0),
                       ("previous_full_observed_low",min(b["low"] for b in prior),-1,0)])
    all_inversions={}
    for tf in TFS:
        agg=aggregate(bars,tf)
        events=detect_ifvg_events(agg,timeframe_minutes=tf)
        all_inversions[tf]=[(e, (e.inverted_index+1)*tf,(e.created_index+1)*tf) for e in events]
    results=[]
    for name,price,side,available in levels:
        event=first_reclaim(bars,price,side,available)
        reclaim=event["reclaim"]
        # Availability of the final closing bar is 21:30, outside half-open window.
        in_window=reclaim is not None and OPEN<=reclaim+1<END
        pairs=[]
        if in_window:
            for tf,events in all_inversions.items():
                for e,end,created in events:
                    if e.signal_direction!=-side or not reclaim+1<=end<END:
                        continue
                    pairs.append({"tf":tf,"created_available_minute":created,
                                  "inverted_available_minute":end,
                                  "same_availability_as_reclaim":end==reclaim+1,
                                  "fvg_lower":e.lower,"fvg_upper":e.upper})
        results.append({"level":name,"price":price,"side":side,"available_minute":available,
                        **event,"reclaim_in_source_window":in_window,"pairs":pairs,
                        "source_confirmed":False})
    return results

def build():
    rows=load()
    dates=sorted({t.astimezone(NY).date()+timedelta(days=int(t.astimezone(NY).hour>=18))
                  for t in rows if t.astimezone(NY).hour!=17})
    count=Counter()
    tfcounts=Counter()
    detail=[]
    for i,day in enumerate(dates):
        start=datetime.combine(day-timedelta(days=1),time(18),NY)
        bars=contiguous(rows,start,END)
        prior=contiguous(rows,datetime.combine(dates[i-1]-timedelta(days=1),time(18),NY),1380) if i else None
        if bars is None:
            count["incomplete_prefix_dates"]+=1
            continue
        count["complete_prefix_dates"]+=1
        count["prior_full_session_available_dates"]+=prior is not None
        levels=inspect_day(bars,prior)
        count["level_references"]+=len(levels)
        count["reclaim_dates"]+=any(l["reclaim_in_source_window"] for l in levels)
        count["paired_dates"]+=any(l["pairs"] for l in levels)
        for l in levels:
            count["window_reclaims"]+=l["reclaim_in_source_window"]
            count["prewindow_reclaims"]+=l["reclaim"] is not None and l["reclaim"]+1<OPEN
            count["window_reclaims_with_strict_prior_penetration"]+=l["reclaim_in_source_window"] and l["penetration"]<OPEN
            count["reclaims_with_pairs"]+=bool(l["pairs"])
            count["pairs"]+=len(l["pairs"])
            count["same_availability_pairs"]+=sum(x["same_availability_as_reclaim"] for x in l["pairs"])
            for x in l["pairs"]:
                tfcounts[str(x["tf"])]+=1
        unique_sweeps={(l["side"],l["penetration"],l["reclaim"]) for l in levels if l["reclaim_in_source_window"]}
        unique_inversions={(x["tf"],x["created_available_minute"],x["inverted_available_minute"],-l["side"]) for l in levels for x in l["pairs"]}
        count["distinct_directional_penetration_reclaim_clocks"]+=len(unique_sweeps)
        count["distinct_paired_inversions"]+=len(unique_inversions)
        detail.append({"research_date":day.isoformat(),"session_open_et":start.isoformat(),
                       "levels":levels,"execution_authorized":False})
    report={"input_sha256":sha256(DATA.read_bytes()).hexdigest(),"observed_dates":len(dates),
            "counts":dict(count),"pairs_by_timeframe":dict(tfcounts),
            "scope":"MNQ only; 18:00-21:30 prefix; prior observed full 1380-minute session and 18:00-20:00 range; first reclaim per named level",
            "body_close_historical_proxy":True,"same_availability_not_ordering_proof":True,
            "raw_prices_published":False,"source_rules_adjudicated":False,"smt_evaluated":False,
            "signals":0,"backtest_trades":0}
    return report,detail

if __name__=="__main__":
    report,detail=build()
    PRIVATE.parent.mkdir(parents=True,exist_ok=True)
    PRIVATE.write_text(json.dumps(detail,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(report,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(report,indent=2))
