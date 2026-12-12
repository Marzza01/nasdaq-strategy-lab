"""Audit available subminute data; rebuild 15s from actual trade rows, not 10s OHLC."""
from pathlib import Path
from zoneinfo import ZoneInfo
from hashlib import sha256
import json
import pandas as pd
from hfd_mnq_tick_intake import validate_frame,validate_file,TICK_COLUMNS
from fede_2026_subminute_coverage import aggregate_complete
from fede_2026_asia_pm_candidates import ROOT,DATA
from fede_local_journal_backup import write_new

PUBLIC=ROOT/"reports/fede_october_native_data_section414_2026-12-12.json"
TICKS=ROOT/"data/sample/hfd/cme.mnq.tick.MNQZ6.2026-11-09.parquet"
MONTHS=ROOT/"data/mnq"
SAMPLE_SHA="0d2c7066dcd0b174b1ca93f866e820c1ea8df6b9b3f37f399e0f5b58197986c9"
FIELDS=["open","high","low","close","volume","trade_count"]

def utc(s):
    t=pd.Timestamp(s)
    if t.tzinfo is None:raise ValueError("Aware timestamp required")
    return t.tz_convert("UTC")

def file_hash(p):
    h=sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

def buckets(frame,seconds,start,end):
    if type(seconds) is not int or seconds not in (10,15,30,60):raise ValueError("Unsupported cadence")
    a,b=utc(start),utc(end)
    if a>=b or a.value%(seconds*10**9) or b.value%(seconds*10**9):raise ValueError("Aligned interval required")
    if not frame.ts.is_monotonic_increasing or str(frame.ts.dtype)!="datetime64[ns, UTC]":raise ValueError("Ordered UTC trades required")
    x=frame[(frame.ts>=a)&(frame.ts<b)]
    if x.empty:return pd.DataFrame(columns=FIELDS,index=pd.DatetimeIndex([],tz="UTC",name="ts"))
    validate_frame(x,expected_symbol="MNQZ6")
    # Groupby preserves source order inside each bucket, including equal timestamps.
    return x.assign(bucket=x.ts.dt.floor(f"{seconds}s")).groupby("bucket",sort=True).agg(
        open=("price","first"),high=("price","max"),low=("price","min"),close=("price","last"),
        volume=("volume","sum"),trade_count=("trade_count","sum")).rename_axis("ts")

def regroup15(frame,seconds):
    if seconds not in (30,60):raise ValueError("Only integer multiple of 15")
    if not frame.index.is_unique or not frame.index.is_monotonic_increasing or (frame.index.asi8%(15*10**9)).any():raise ValueError("Invalid 15s grid")
    g=frame.assign(bucket=frame.index.floor(f"{seconds}s")).groupby("bucket").agg(
        n=("open","size"),open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),
        volume=("volume","sum"),trade_count=("trade_count","sum"))
    return g[g.n==seconds//15].drop(columns="n").rename_axis("ts")

def compare(a,b):
    j=a.merge(b,how="inner",left_index=True,right_index=True,suffixes=("_a","_b"),validate="one_to_one")
    counts={f:int((j[f+"_a"]!=j[f+"_b"]).sum()) for f in FIELDS if f+"_a" in j and f+"_b" in j}
    return dict(left=len(a),right=len(b),matched=len(j),left_only=len(a)-len(j),right_only=len(b)-len(j),mismatches=counts)

def window(date):
    start=pd.Timestamp(date+" 09:15:00",tz=ZoneInfo("America/New_York")).tz_convert("UTC")
    return start,start+pd.Timedelta(minutes=75)

def coverage(frame,start,end,seconds):
    expected=pd.date_range(start,end,freq=f"{seconds}s",inclusive="left")
    present=expected.isin(frame.index)
    return dict(expected=len(expected),present=int(present.sum()),missing=int((~present).sum()),complete=bool(present.all()))

def build():
    a,b=window("2026-10-09");c,d=window("2026-11-09")
    octpath=MONTHS/"cme.mnq.bars.10s.2026-10.parquet";novpath=MONTHS/"cme.mnq.bars.10s.2026-11.parquet"
    oct10=pd.read_parquet(octpath);oct10=oct10[(oct10.ts>=a)&(oct10.ts<b)].copy()
    oct30,_=aggregate_complete(oct10,30);oct60,_=aggregate_complete(oct10,60)
    minute=pd.read_csv(DATA);minute["ts"]=pd.to_datetime(minute.timestamp,utc=True)
    minute=minute[(minute.ts>=a)&(minute.ts<b)].set_index("ts")
    stats=validate_file(TICKS,expected_symbol="MNQZ6")
    if stats["sha256"]!=SAMPLE_SHA:raise ValueError("Sample identity mismatch")
    tick=pd.read_parquet(TICKS,columns=list(TICK_COLUMNS),filters=[("ts",">=",c),("ts","<",d)])
    bar15=buckets(tick,15,c,d);direct30=buckets(tick,30,c,d);direct60=buckets(tick,60,c,d)
    published=pd.read_parquet(novpath);published=published[(published.ts>=c)&(published.ts<d)].set_index("ts")
    pub30,_=aggregate_complete(published.reset_index(),30);pub60,_=aggregate_complete(published.reset_index(),60)
    rebuild10=buckets(tick,10,c,d)
    r=dict(section=414,source_files={p.name:file_hash(p) for p in (octpath,novpath,DATA,TICKS)},
        october_example=dict(date="2026-10-09",ny_window="09:15-10:30",research_window_not_source_execution=True,
            coverage_10s=coverage(oct10.set_index("ts"),a,b,10),coverage_30s=coverage(oct30,a,b,30),
            minute_reconciliation=compare(oct60,minute),native_15s_available=False,derive_15s_from_10s_permitted=False),
        november_sample=dict(date="2026-11-09",ny_window="09:15-10:30",not_source_example=True,
            observed_trade_rows=len(tick),coverage_15s=coverage(bar15,c,d,15),
            ticks_10s_vs_published=compare(rebuild10,published),
            derived_30s_vs_direct_ticks=compare(regroup15(bar15,30),direct30),
            derived_60s_vs_direct_ticks=compare(regroup15(bar15,60),direct60),
            derived_30s_vs_published=compare(regroup15(bar15,30),pub30),
            derived_60s_vs_published=compare(regroup15(bar15,60),pub60)),
        timestamp_basis="vendor UTC feed receive time; no trade-free intervals invented",
        raw_prices_published=False,provider_authenticated=False,exchange_completeness_certified=False,
        source_example_adjudicated=False,execution_authorized=False,official_results_changed=False)
    return r

if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    print(json.dumps(r,indent=2))
