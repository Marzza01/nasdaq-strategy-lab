"""Private exploratory trade-like record intake, not a certified aggressor feed."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_syncster_sample_audit_2026-12-03.json"
FILES=("NQ_tick_20250919_20250926.parquet","NQ_tick_20250928_20251007.parquet","ES_tick_20250922_20250923.parquet","ES_tick_20250929_20251001.parquet")

def inspect(x):
    if x.empty or set(x.columns)!={"ts","symbol","price","volume","ask"}:raise ValueError("unsupported sample schema")
    if x.isna().any().any() or not isinstance(x.ts.dtype,pd.DatetimeTZDtype) or not x.ts.is_monotonic_increasing or x.symbol.nunique()!=1:raise ValueError("invalid source")
    if not np.isfinite(x[["price","volume","ask"]].to_numpy()).all() or not (x[["price","volume","ask"]]>0).all().all() or not x.volume.eq(x.volume.round()).all():raise ValueError("invalid values")
    local=x.ts.dt.tz_convert("America/New_York")
    rows=[]
    for date,g in x.assign(local=local).groupby(local.dt.date):
        a=pd.Timestamp(str(date)+" 09:30",tz="America/New_York");b=a+pd.Timedelta(minutes=390)
        y=g.loc[(g.local>=a)&(g.local<b)]
        if y.empty:continue
        mins=pd.DatetimeIndex(y.local.dt.floor("min").unique()).sort_values()
        complete=mins.equals(pd.date_range(a,b,freq="min",inclusive="left"))
        rows.append(dict(date=str(date),records=len(y),reported_volume=int(y.volume.sum()),observed_minutes=len(mins),complete_observed_minutes=complete))
    return dict(symbol=str(x.symbol.iloc[0]),records=len(x),repeated_timestamp_rows=int(x.ts.duplicated().sum()),identical_extra_rows=int(x.duplicated().sum()),
        price_less_than_ask=int((x.price<x.ask).sum()),price_equal_ask=int((x.price==x.ask).sum()),price_greater_than_ask=int((x.price>x.ask).sum()),sessions=rows,
        aggressor_side_verified=False,dated_contract_verified=False,sequence_verified=False)

def audit(root):
    files=[]
    for name in FILES:
        p=Path(root)/name
        r=inspect(pd.read_parquet(p));r.update(file=name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest());files.append(r)
    sets={s:{r["date"] for f in files if f["symbol"]==s for r in f["sessions"] if r["complete_observed_minutes"]} for s in ("NQ","ES")}
    paired=sorted(sets["NQ"]&sets["ES"])
    weeks=sorted({str(pd.Timestamp(d).isocalendar().year)+"-W"+str(pd.Timestamp(d).isocalendar().week) for d in paired})
    return dict(source="https://huggingface.co/datasets/syncster-data/historical-market-data",files=files,
        paired_observed_dates=paired,paired_weeks=weeks,raw_records=sum(f["records"] for f in files),
        approved_for_strategy=False,approved_for_delta=False,approved_for_dated_contract_intake=False,quarantined=True,
        note="Root symbols; ask is price-like and strictly above reported price in all four files. No aggressor or event sequence assumed. Repeated timestamps and identical rows preserved; no provenance or exchange completeness certified.")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root");a=p.parse_args()
    r=audit(a.root);OUT.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(r["raw_records"],r["paired_observed_dates"],r["paired_weeks"])
