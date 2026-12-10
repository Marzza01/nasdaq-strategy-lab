"""Observed historical tape preparation only, never a synthetic replay or execution."""
from dataclasses import dataclass
from datetime import date,timedelta
from hashlib import sha256
from pathlib import Path
import json
import pandas as pd
from fede_validation_coverage import PUBLIC as COVERAGE,utc_window
from fede_2026_asia_pm_candidates import ROOT,DATA
from fede_2026_subminute_coverage import aggregate_complete
from fede_2026_frozen_synthetic_cohort import validate_tape,minute_bars
from fede_2026_synthetic_pipeline import path_digest
from fede_2026_bound_context_review import digest
from fede_2026_opportunity_ledger_review import bounds,clock
from fede_b2026_bracket_replay import Bar,ticks

PUBLIC=ROOT/"reports/fede_historical_tapes_section213_2026-12-10.json"
PRIVATE=ROOT/"data/derived/fede_full_session/historical_tapes_213.json"
SESSIONS={"ny_am_0930_1100":"NY_AM","asia_pm_2000_2130":"ASIA_PM"}
KIND="observed_previously_exposed_research"
PRICES=("open","high","low","close")

def hashfile(p):return sha256(p.read_bytes()).hexdigest()

def whole_volume(x):
    if isinstance(x,bool) or not pd.notna(x) or x<0 or int(x)!=x:raise ValueError("Invalid volume")
    return int(x)

@dataclass(frozen=True)
class Tape:
    day:date
    session:str
    prefix_start:object
    start:object
    end:object
    half:tuple
    minute:tuple
    volume_half:tuple
    volume_minute:tuple

def prepare(day,window,half,minute,baseline):
    p,s,e=utc_window(day,window);session=SESSIONS[window]
    if (s.to_pydatetime(),e.to_pydatetime())!=bounds(day,session):raise ValueError("Clock mismatch")
    p,s,e=(v.to_pydatetime() for v in (p,s,e))
    def rows(frame,sec):
        want=pd.date_range(p,e,freq=f"{sec}s",inclusive="left")
        if len(frame.index)!=len(want) or not (frame.index==want).all():raise ValueError("Incomplete or unordered observed tape")
        bars=tuple(Bar(t.to_pydatetime(),*(ticks(float(x[k]))/4 for k in PRICES)) for t,x in frame.iterrows())
        validate_tape(bars,p,e,sec)
        return bars,tuple(whole_volume(x) for x in frame.volume)
    h,hv=rows(half,30);m,mv=rows(minute,60);b,bv=rows(baseline,60)
    if tuple(minute_bars(h))!=m or m!=b or tuple(a+b for a,b in zip(hv[::2],hv[1::2]))!=mv or mv!=bv:
        raise ValueError("Observed cross-cadence OHLCV mismatch")
    return Tape(day,session,p,s,e,h,m,hv,mv)

def prefix(tape,cut,seconds):
    cut=clock(cut)
    if type(seconds) is not int or seconds not in (30,60) or not tape.start<=cut<=tape.end:
        raise ValueError("Explicit in-window cutoff and cadence required")
    step=timedelta(seconds=seconds)
    if (cut-tape.start)%step:raise ValueError("Off-grid cutoff")
    n=(cut-tape.prefix_start)//step
    bars,vol=(tape.half,tape.volume_half) if seconds==30 else (tape.minute,tape.volume_minute)
    visible=bars[:n];v=vol[:n];validate_tape(visible,tape.prefix_start,cut,seconds)
    h=digest({"kind":KIND,"day":tape.day.isoformat(),"session":tape.session,"cut":cut.isoformat(),
      "seconds":seconds,"ohlc_sha256":path_digest(visible),"volume":v})
    return {"bars":visible,"volume":v,"prefix_sha256":h,"cut":cut.isoformat(),"seconds":seconds,
        "kind":KIND,"source_fidelity_certified":False,"execution_authorized":False}

def build():
    r=json.loads(COVERAGE.read_text(encoding="utf-8"))
    files=[ROOT/"data/mnq"/x["file"] for x in r["sources"]]
    if any(hashfile(p)!=x["sha256"] for p,x in zip(files,r["sources"])) or hashfile(DATA)!=r["baseline_sha256"]:
        raise ValueError("Coverage source identity changed")
    raw=pd.concat([pd.read_parquet(p) for p in files],ignore_index=True)
    half,_=aggregate_complete(raw,30);minute,_=aggregate_complete(raw,60)
    base=pd.read_csv(DATA);base["ts"]=pd.to_datetime(base.timestamp,utc=True,errors="raise")
    base=base.set_index("ts").sort_index()
    if base.index.duplicated().any():raise ValueError("Duplicate baseline")
    rows=[];private=[];seen=set()
    for item in r["rows"]:
        if not all(item[k] for k in ("post_declared_roll","complete_context_and_operating_30s","complete_context_and_operating_exact_ohlcv")):continue
        day=date.fromisoformat(item["ny_date"]);w=item["window"];p,s,e=utc_window(day,w)
        if (day,w) in seen:raise ValueError("Duplicate coverage row")
        seen.add((day,w))
        if [p.isoformat(),s.isoformat(),e.isoformat()]!=[item[k] for k in ("prefix_start_utc","start_utc","end_utc_exclusive")]:
            raise ValueError("Coverage clock changed")
        def clip(frame):return frame.loc[(frame.index>=p)&(frame.index<e)]
        t=prepare(day,w,clip(half),clip(minute),clip(base))
        snapshots={}
        for sec in (30,60):
            for name,cut in (("open",t.start),("mid",t.start+timedelta(minutes=45)),("last",t.end-timedelta(seconds=sec)),("end",t.end)):
                x=prefix(t,cut,sec);snapshots[f"{sec}_{name}"]={"prefix_sha256":x["prefix_sha256"],"bars":len(x["bars"]),"cut":x["cut"]}
        row={"day":day.isoformat(),"session":t.session,"kind":KIND,"prefix_start":t.prefix_start.isoformat(),
            "start":t.start.isoformat(),"end":t.end.isoformat(),"30s_bars":len(t.half),"60s_bars":len(t.minute),
            "30s_ohlc_sha256":path_digest(t.half),"60s_ohlc_sha256":path_digest(t.minute),
            "volume_sha256":digest([t.volume_half,t.volume_minute]),"snapshots":snapshots}
        rows.append(row)
        private.append({"manifest":row,"30s":[[b.start.isoformat(),*[ticks(getattr(b,k)) for k in PRICES],v] for b,v in zip(t.half,t.volume_half)]})
    if len(rows)!=86:raise ValueError("Expected section 212 cohort")
    if any(hashfile(p)!=x["sha256"] for p,x in zip(files,r["sources"])) or hashfile(DATA)!=r["baseline_sha256"]:
        raise ValueError("Inputs changed during build")
    out={"coverage_sha256":hashfile(COVERAGE),"kind":KIND,"windows":len(rows),"30s_bars":sum(x["30s_bars"] for x in rows),
      "60s_bars":sum(x["60s_bars"] for x in rows),"prefix_snapshots_checked":sum(len(x["snapshots"]) for x in rows),
      "rows":rows,"manifest_sha256":digest(rows),"historical_execution_route_enabled":False,
      "untouched_holdout":False,"source_dated_contract_authenticated":False,"source_fidelity_certified":False,
      "source_assertions_added":0,"execution_authorized":False,"backtest_trades":0}
    return out,private

if __name__=="__main__":
    r,p=build()
    PRIVATE.write_text(json.dumps(p,separators=(",",":"))+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
