"""Strict 10s -> 30s coverage, not a source trigger or market-data certification."""
from collections import Counter
from datetime import date
from hashlib import sha256
import json
import numpy as np
import pandas as pd
from fede_2026_asia_pm_candidates import ROOT,DATA
from fede_2026_asia_pm_adjudication import PRIVATE as PACKETS
from fede_2026_asia_pm_prior_htf import start_for
from fede_b2026_ten_second_provenance_reconciliation import SWITCH

PUBLIC=ROOT/"reports/fede_2026_subminute_coverage_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/MNQ_observed_30s.parquet"
COLS=["open","high","low","close","volume","trade_count"]

def aggregate_complete(frame,seconds):
    if seconds not in (30,60): raise ValueError("Unsupported bucket")
    ts=frame.ts
    if str(ts.dtype)!="datetime64[ns, UTC]" or ts.isna().any() or not ts.is_monotonic_increasing or ts.duplicated().any():
        raise ValueError("Invalid timestamps")
    if (ts.astype("int64")%10_000_000_000!=0).any(): raise ValueError("Off-grid timestamp")
    a=frame[COLS].to_numpy(dtype=float)
    if not np.isfinite(a).all() or (a[:,:4]<=0).any() or (a[:,4:]<0).any():
        raise ValueError("Invalid numeric fields")
    if ((frame.high<frame[["open","low","close"]].max(axis=1)) | (frame.low>frame[["open","high","close"]].min(axis=1))).any():
        raise ValueError("Invalid OHLC")
    g=frame.assign(bucket=ts.dt.floor(f"{seconds}s")).groupby("bucket",sort=True).agg(
        n=("ts","size"),open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),
        volume=("volume","sum"),trade_count=("trade_count","sum"))
    result=g[g.n==seconds//10].drop(columns="n").copy()
    result["available_at"]=result.index+pd.Timedelta(seconds=seconds)
    return result, int((g.n!=seconds//10).sum())

def reconcile(minutes,one):
    j=minutes.merge(one,how="inner",left_index=True,right_index=True,suffixes=("_10s","_1m"),validate="one_to_one")
    delta=np.where(j.index<pd.Timestamp(SWITCH),289.5,0.0)
    fields=("open","high","low","close")
    exact=np.logical_and.reduce([np.isclose(j[f+"_10s"],j[f+"_1m"],atol=1e-9,rtol=0) for f in fields])
    mapped=np.logical_and.reduce([np.isclose(j[f+"_10s"]-delta,j[f+"_1m"],atol=1e-9,rtol=0) for f in fields])
    vol=j.volume_10s==j.volume_1m
    return pd.DataFrame({"exact":exact,"mapped":mapped,"mapped_ohlcv":mapped&vol},index=j.index)

def prefix_count(index,origin,n,seconds):
    expected=pd.date_range(origin,periods=n,freq=f"{seconds}s")
    return int(expected.isin(index).sum())

def build():
    # Only the on-disk coverage audit needs the Parquet reader.
    import pyarrow.parquet as pq
    import pyarrow.compute as pc

    sources=sorted((ROOT/"data/mnq").glob("cme.mnq.bars.10s.*.parquet"))
    if len(sources)!=3: raise ValueError("Unexpected source inventory")
    raw=pd.concat([pd.read_parquet(p) for p in sources],ignore_index=True)
    half,partial=aggregate_complete(raw,30)
    minutes,partial_min=aggregate_complete(raw,60)
    one=pd.read_csv(DATA)
    one["ts"]=pd.to_datetime(one.timestamp,utc=True,errors="raise")
    one=one.set_index("ts")[["open","high","low","close","volume"]]
    if one.index.duplicated().any(): raise ValueError("Duplicate baseline minute")
    matched=reconcile(minutes,one)
    verified=matched.index[matched.mapped_ohlcv]
    packets=json.loads(PACKETS.read_text(encoding="utf-8"))
    totals=Counter(); date_rows=[]
    for day in packets:
        origin=pd.Timestamp(start_for(date.fromisoformat(day["research_date"]))).tz_convert("UTC")
        half_present=pd.date_range(origin,periods=420,freq="30s").isin(half.index)
        minute_present=pd.date_range(origin,periods=210,freq="60s").isin(verified)
        n=int(half_present.sum()); m=int(minute_present.sum())
        op=int(half_present[240:].sum()); opv=int(minute_present[120:].sum())
        row={"research_date":day["research_date"],"prefix_30s":n,"prefix_mapped_ohlcv_minutes":m,
             "operating_30s":op,"operating_mapped_ohlcv_minutes":opv,
             "inversions":len(day["records"]),"inversions_with_complete_prefix_30s":0,
             "inversions_with_mapped_ohlcv_prefix":0}
        for r in day["records"]:
            cut=r["decision"]
            row["inversions_with_complete_prefix_30s"]+=bool(half_present[:cut*2].all())
            row["inversions_with_mapped_ohlcv_prefix"]+=bool(minute_present[:cut].all())
        totals["dates"]+=1
        totals["inversions"]+=row["inversions"]
        totals["dates_any_30s_prefix"]+=n>0
        totals["dates_complete_30s_prefix"]+=n==420
        totals["dates_complete_30s_operating_window"]+=op==180
        totals["dates_mapped_ohlcv_prefix"]+=m==210
        totals["dates_mapped_ohlcv_operating_window"]+=opv==90
        for k in ("inversions_with_complete_prefix_30s","inversions_with_mapped_ohlcv_prefix"): totals[k]+=row[k]
        date_rows.append(row)
    ticks=[]
    for p in sorted((ROOT/"data/sample").rglob("*tick*.parquet")):
        f=pq.ParquetFile(p)
        ts=pq.read_table(p,columns=["ts"]).column("ts")
        mm=pc.min_max(ts).as_py()
        ticks.append({"file":str(p.relative_to(ROOT)).replace(chr(92),"/"),"rows":f.metadata.num_rows,
                     "first_utc":mm["min"].isoformat(),"last_utc":mm["max"].isoformat(),
                     "sha256":sha256(p.read_bytes()).hexdigest()})
    examples={}
    for d in ("2026-08-17","2026-08-19","2026-08-20"):
        t=pd.Timestamp(d+" 09:15",tz="America/New_York").tz_convert("UTC")
        examples[d]={"30s_bars_0915_1100":prefix_count(half.index,t,210,30),
                     "tick_file_range_overlaps_window":any(pd.Timestamp(x["first_utc"])<t+pd.Timedelta(minutes=105) and pd.Timestamp(x["last_utc"])>=t for x in ticks)}
    return {"sources":[{"file":p.name,"sha256":sha256(p.read_bytes()).hexdigest()} for p in sources],
      "minute_baseline_sha256":sha256(DATA.read_bytes()).hexdigest(),"packets_sha256":sha256(PACKETS.read_bytes()).hexdigest(),
      "10s_rows":len(raw),"30s_complete":len(half),"30s_partial_discarded":partial,"60s_partial_discarded":partial_min,
      "first_30s_utc":half.index.min().isoformat(),"last_30s_utc":half.index.max().isoformat(),
      "matched_complete_minutes":len(matched),"exact_ohlc_minutes":int(matched.exact.sum()),
      "mapped_ohlc_minutes":int(matched.mapped.sum()),"mapped_ohlcv_minutes":int(matched.mapped_ohlcv.sum()),
      "asia_counts":dict(totals),"asia_by_date":date_rows,"source_examples":examples,"tick_file_ranges":ticks,
      "price_basis":"existing roll-ledger proxy: subtract 289.5 before 2026-09-15T22:00Z, otherwise zero; compare each observed minute, not a blanket equivalence",
      "30s_output_native_vendor_basis":True,"vendor_binary_authenticated":False,"tick_completeness_certified":False,
      "source_trigger_adjudicated":False,"raw_prices_published":False,"signals":0,"backtest_trades":0},half

if __name__=="__main__":
    r,h=build()
    h.to_parquet(PRIVATE)
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:v for k,v in r.items() if k!="asia_by_date"},indent=2))
