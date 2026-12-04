"""Audit a private downloaded OHLCV sample; no trading rules or raw-data redistribution."""
from pathlib import Path
import argparse, hashlib, io, json, zipfile
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fede_external_sample_audit_2026-12-03.json"
COLS=["open","high","low","close","volume"]
SYMS=("ES","MNQ","NQ")
TF={1:"futures_1min",5:"futures_5min",30:"futures_30min",60:"futures_1hour"}


def reconcile(minute,published,tf):
    x=minute.set_index("timestamp").resample(f"{tf}min").agg(dict(open="first",high="max",low="min",close="last",volume="sum")).dropna()
    y=published.set_index("timestamp")[COLS]
    if not x.index.equals(y.index):raise ValueError("timestamp mismatch")
    d=(x-y).abs()
    bad=d.gt(1e-8).any(axis=1)
    return dict(bars=len(x),mismatched_bars=int(bad.sum()),
        max_abs_difference={k:float(d[k].max()) for k in COLS},
        mismatched_fields={k:int(d[k].gt(1e-8).sum()) for k in COLS},
        volume_mismatch_bars=int(d.volume.gt(1e-8).sum()),
        mismatched_timestamps=[t.isoformat() for t in d.index[bad]] if tf==5 else None)


def audit(path):
    b=Path(path).read_bytes()
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        data={}
        for tf,key in TF.items():
            pieces=[]
            for name in z.namelist():
                if name.startswith("by_date/"+key+"/") and name.endswith(".parquet"):
                    frame=pd.read_parquet(io.BytesIO(z.read(name)))
                    pieces.append(frame.loc[frame.symbol.isin(SYMS)])
            data[tf]=pd.concat(pieces).sort_values(["symbol","timestamp"])
    sessions={};rows=[]
    for sym in SYMS:
        x=data[1].loc[data[1].symbol.eq(sym)].copy()
        if x.timestamp.duplicated().any() or not np.isfinite(x[COLS].to_numpy()).all():raise ValueError("invalid minute rows")
        if not ((x.low<=x[["open","close"]].min(axis=1))&(x.high>=x[["open","close"]].max(axis=1))&(x.volume>=0)).all():raise ValueError("invalid OHLCV")
        stamps=x.timestamp.dt.tz_localize("America/New_York")
        dates=(x.timestamp+pd.to_timedelta((x.timestamp.dt.hour>=18).astype(int),unit="D")).dt.date
        counts={}
        for date,g in x.assign(local=stamps,date=dates).groupby("date"):
            start=pd.Timestamp(date,tz="America/New_York")-pd.Timedelta(hours=6)
            end=pd.Timestamp(date,tz="America/New_York")+pd.Timedelta(hours=17)
            complete=pd.DatetimeIndex(g.local).equals(pd.date_range(start,end,freq="min",inclusive="left"))
            counts[str(date)]=dict(minutes=len(g),complete=complete)
        sessions[sym]=dict(rows=len(x),sessions=counts,off_tick_grid_fields=int((abs(x[COLS[:4]]*4-(x[COLS[:4]]*4).round())>1e-6).sum().sum()))
        for tf in (5,30,60):
            rows.append(dict(symbol=sym,tf=tf,**reconcile(x,data[tf].loc[data[tf].symbol.eq(sym)],tf)))
    return dict(source="https://marketparquet.com/api/data/sample/futures_intraday_sample.zip",sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),
        price_basis="continuous ratio-adjusted",timestamp_basis="NY local bar open per README",sessions=sessions,reconciliation=rows,
        raw_ticks=False,approved_for_strategy=False,approved_for_backtest=False,quarantined=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("sample");a=p.parse_args()
    result=audit(a.sample)
    OUT.write_text(json.dumps(result,indent=2)+chr(10),encoding="utf-8")
    print("rows",sum(x["rows"] for x in result["sessions"].values()),"5m mismatches",sum(x["mismatched_bars"] for x in result["reconciliation"] if x["tf"]==5))
