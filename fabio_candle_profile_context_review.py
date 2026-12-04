"""Separate area-bound migration from POC and candle/delta; causal adjacent profiles."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
DATA=ROOT/"data/derived/fabio_orderflow"
OUT=ROOT/"reports/fabio_candle_profile_context_review_2026-12-03.json"


def review(frame,tf):
    if tf not in (1,5):raise ValueError("unsupported timeframe")
    x=frame.copy()
    for k in ("bucket","available_at"):
        if not isinstance(x[k].dtype,pd.DatetimeTZDtype):raise ValueError("aware timestamps required")
    if not x.bucket.is_monotonic_increasing or x.bucket.duplicated().any():raise ValueError("ordered unique candles required")
    if not pd.api.types.is_bool_dtype(x.complete_minute_coverage) or x.complete_minute_coverage.isna().any():raise ValueError("explicit coverage required")
    if not (x.available_at==x.bucket+pd.Timedelta(minutes=tf)).all():raise ValueError("invalid availability")
    cols=["open","high","low","close","poc","val","vah","delta"]
    if not np.isfinite(x[cols].to_numpy(dtype=float)).all():raise ValueError("finite data required")
    if not ((x.low<=x[["open","close","val"]].min(axis=1))&(x.high>=x[["open","close","vah"]].max(axis=1))&(x.val<=x.poc)&(x.poc<=x.vah)).all():raise ValueError("invalid candle or profile")
    rows=[]
    for i in range(1,len(x)):
        a,b=x.iloc[i-1],x.iloc[i]
        if not (a.complete_minute_coverage and b.complete_minute_coverage and a.available_at==b.bucket and a.date==b.date):continue
        lo,hi,p=(float(b[k]-a[k]) for k in ("val","vah","poc"))
        sign=lambda v:1 if v>0 else -1 if v<0 else 0
        area=sign(lo) if sign(lo)==sign(hi) else 0
        poc=sign(p);candle=sign(b.close-b.open);delta=sign(b.delta)
        rows.append(dict(available_et=b.available_at.isoformat(),val_shift=lo,vah_shift=hi,poc_shift=p,area_direction=area,poc_direction=poc,candle_direction=candle,delta_direction=delta,
            area_candle_delta_agree=bool(area and area==candle==delta),
            strict_all_agree=bool(area and area==poc==candle==delta),
            area_poc_opposite=bool(area*poc==-1),manual_model=None,eligible_for_trade_signal=False))
    return rows


def main():
    result=[]
    for tf in (1,5):
        x=pd.read_parquet(DATA/f"NQZ6_2026-11-09_{tf}m_cvd_vwap.parquet")
        r=review(x,tf)
        s=dict(tf=tf,comparable_pairs=len(r),area_candle_delta_agree=sum(a["area_candle_delta_agree"] for a in r),strict_all_agree=sum(a["strict_all_agree"] for a in r),area_poc_opposite=sum(a["area_poc_opposite"] for a in r))
        result.append(dict(summary=s,rows=r));print("Candle",s)
    OUT.write_text(json.dumps(result,indent=2)+chr(10),encoding="utf-8")
if __name__=="__main__":main()
