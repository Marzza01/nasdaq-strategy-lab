"""Additional Fede execution/context timeframes built from actual minute bars.
No signal labels or source-fidelity claims. Missing minutes are not interpolated.
"""
from pathlib import Path
import json
import pandas as pd
from fede_full_session_data import load_symbol
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"data/derived/fede_full_session"
REPORT=ROOT/"reports/fede_additional_timeframes_2026-11-30.json"

def aggregate(frame,tf):
    if tf not in (2,3,30): raise ValueError("invalid timeframe")
    x=frame.copy()
    x["timestamp_utc"]=pd.to_datetime(x.timestamp_utc,utc=True)
    if x.timestamp_utc.duplicated().any(): raise ValueError("duplicate source minutes")
    if not x.timestamp_utc.eq(x.timestamp_utc.dt.floor("min")).all(): raise ValueError("off-minute timestamps")
    x=x.sort_values("timestamp_utc")
    x["bucket"]=x.timestamp_utc.dt.floor(f"{tf}min")
    g=x.groupby(["trading_date","bucket"],sort=True,as_index=False).agg(
        open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),
        volume=("volume","sum"),bar_count=("timestamp_utc","size"),
        actual_first_timestamp=("timestamp_utc","min"),actual_last_timestamp=("timestamp_utc","max"))
    g["timestamp"]=g.bucket
    g["bucket_end"]=g.bucket+pd.Timedelta(minutes=tf)
    g["timeframe_minutes"]=tf
    g["expected_bar_count"]=tf
    g["complete"]=(g.bar_count==tf)&g.actual_first_timestamp.eq(g.bucket)&g.actual_last_timestamp.eq(g.bucket_end-pd.Timedelta(minutes=1))
    if int(g.volume.sum())!=int(x.volume.sum()): raise ValueError("volume mismatch")
    return g.drop(columns="bucket")

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    rows=[]
    for symbol in ("MNQ","NQ","ES"):
        frame,_=load_symbol(symbol)
        for tf in (2,3,30):
            g=aggregate(frame,tf)
            g.to_parquet(OUT/f"{symbol}_{tf}m.parquet",index=False)
            rows.append(dict(symbol=symbol,timeframe=tf,dates=int(g.trading_date.nunique()),
                             bars=len(g),complete=int(g.complete.sum()),incomplete=int((~g.complete).sum()),
                             volume=int(g.volume.sum())))
    REPORT.write_text(json.dumps(dict(status="historical_timeframe_tools_only",results=rows,
        limitations=["Only complete bars available after bucket end; incomplete bars are flagged",
                     "No Daily Bias, POI, trade labels or P&L"],live_authorized=False),indent=2),encoding="utf-8")
    print(json.dumps(rows,indent=2))
if __name__=="__main__": main()

