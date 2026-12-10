"""Coverage-only readiness inventory; previously exposed data never an untouched holdout."""
from pathlib import Path
from hashlib import sha256
from datetime import date,datetime,timedelta
from collections import Counter
import json
import pandas as pd
from fede_2026_asia_pm_candidates import ROOT,DATA
from fede_2026_source_schedule import NY,SOURCE_WINDOWS
from fede_2026_subminute_coverage import aggregate_complete,reconcile
from fede_b2026_ten_second_provenance_reconciliation import SWITCH
PUBLIC=ROOT/"reports/fede_validation_coverage_section212_2026-12-10.json"
PRIOR=ROOT/"reports/fede_2026_subminute_coverage_2026-12-08.json"
PREFIX_MINUTES=120
WINDOW_MINUTES=90

def utc_window(day,window):
    start,end=SOURCE_WINDOWS[window]
    s=pd.Timestamp(datetime.combine(day,start,NY)).tz_convert("UTC")
    e=pd.Timestamp(datetime.combine(day,end,NY)).tz_convert("UTC")
    if e-s!=pd.Timedelta(minutes=WINDOW_MINUTES):raise ValueError("Unexpected window length")
    return s-pd.Timedelta(minutes=PREFIX_MINUTES),s,e

def count(index,start,end,seconds):
    expected=pd.date_range(start,end,freq=f"{seconds}s",inclusive="left")
    return int(expected.isin(index[index.searchsorted(start):index.searchsorted(end)]).sum())

def session_row(day,window,half,minute,exact,mapped):
    p,s,e=utc_window(day,window)
    row={"ny_date":day.isoformat(),"window":window,"prefix_start_utc":p.isoformat(),
      "start_utc":s.isoformat(),"end_utc_exclusive":e.isoformat()}
    for name,a,b in (("prefix",p,s),("operating",s,e)):
        for kind,index,sec in (("30s",half,30),("60s",minute,60),("exact_ohlcv",exact,60),("mapped_ohlcv",mapped,60)):
            row[name+"_"+kind]=count(index,a,b,sec)
    row["complete_operating_30s"]=row["operating_30s"]==180
    row["complete_context_and_operating_30s"]=row["complete_operating_30s"] and row["prefix_30s"]==240
    row["complete_context_and_operating_exact_ohlcv"]=row["operating_exact_ohlcv"]==90 and row["prefix_exact_ohlcv"]==120
    row["complete_context_and_operating_mapped_ohlcv"]=row["operating_mapped_ohlcv"]==90 and row["prefix_mapped_ohlcv"]==120
    row["post_declared_roll"]=p>=pd.Timestamp(SWITCH)
    row["untouched_holdout_eligible"]=False
    return row

def build():
    prior=json.loads(PRIOR.read_text(encoding="utf-8-sig"))
    files=sorted((ROOT/"data/mnq").glob("cme.mnq.bars.10s.*.parquet"))
    hashes=[{"file":p.name,"sha256":sha256(p.read_bytes()).hexdigest()} for p in files]
    if hashes!=prior["sources"]:raise ValueError("Previously reviewed source identity changed")
    raw=pd.concat([pd.read_parquet(p) for p in files],ignore_index=True)
    half,partial=aggregate_complete(raw,30)
    minute,partial_min=aggregate_complete(raw,60)
    basehash=sha256(DATA.read_bytes()).hexdigest()
    if basehash!=prior["minute_baseline_sha256"]:raise ValueError("Baseline identity changed")
    one=pd.read_csv(DATA);one["ts"]=pd.to_datetime(one.timestamp,utc=True,errors="raise")
    one=one.set_index("ts")[["open","high","low","close","volume"]]
    if one.index.duplicated().any():raise ValueError("Duplicate baseline")
    matches=reconcile(minute,one)
    # On the post-roll segment the declared mapping is zero. Else raw exact OHLCV
    # requires raw exact OHLC AND matching volume, independently of the mapping.
    volume=minute[["volume"]].merge(one[["volume"]],left_index=True,right_index=True,how="inner",suffixes=("","_base"),validate="one_to_one")
    equalvol=volume.index[volume.volume==volume.volume_base]
    exact=matches.index[matches.exact].intersection(equalvol).sort_values()
    mapped=matches.index[matches.mapped_ohlcv].sort_values()
    first=raw.ts.iloc[0].tz_convert(NY).date();last=raw.ts.iloc[-1].tz_convert(NY).date()
    rows=[]
    for i in range((last-first).days+1):
        day=first+timedelta(days=i)
        for w in SOURCE_WINDOWS:
            row=session_row(day,w,half.index,minute.index,exact,mapped)
            if row["prefix_30s"] or row["operating_30s"]:rows.append(row)
    totals={}
    for w in SOURCE_WINDOWS:
        rs=[r for r in rows if r["window"]==w];c=Counter()
        for r in rs:
            c["windows_with_any_observed_30s"]+=1
            for k in ("complete_operating_30s","complete_context_and_operating_30s",
                       "complete_context_and_operating_exact_ohlcv","complete_context_and_operating_mapped_ohlcv"):
                c[k]+=r[k]
            c["post_roll_complete_context_exact_ohlcv"]+=r["post_declared_roll"] and r["complete_context_and_operating_30s"] and r["complete_context_and_operating_exact_ohlcv"]
        totals[w]=dict(c)
    both={}
    for r in rows:
        if r["post_declared_roll"] and r["complete_context_and_operating_30s"] and r["complete_context_and_operating_exact_ohlcv"]:
            both.setdefault(r["ny_date"],set()).add(r["window"])
    return {"sources":hashes,"baseline_sha256":basehash,"prior_review_sha256":sha256(PRIOR.read_bytes()).hexdigest(),
      "10s_rows":len(raw),"30s_complete":len(half),"30s_partial_discarded":partial,"60s_partial_discarded":partial_min,
      "prefix_minutes_engineering":PREFIX_MINUTES,"operating_minutes":WINDOW_MINUTES,
      "coverage_by_window":totals,"civil_dates_both_post_roll_windows_complete_exact_ohlcv":sum(len(v)==2 for v in both.values()),
      "rows":rows,"previously_exposed_source_files":len(files),"untouched_holdout_windows":0,
      "source_dated_contract_authenticated":False,"vendor_binary_authenticated":False,"source_trigger_adjudicated":False,
      "original_august_m3_data_acquired":False,"higher_timeframe_context_certified":False,
      "source_assertions_added":0,"execution_authorized":False,"historical_performance_validated":False,"backtest_trades":0}
if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
