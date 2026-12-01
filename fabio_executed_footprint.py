"""Executed-volume footprint, session CVD and VWAP from dated NQ/ES prints.
Research tools only; no inference of resting liquidity or proprietary Effort.
"""
from pathlib import Path
import json
import pandas as pd
from fabio_orderflow_features import validate_ticks, value_area, NY, RTH_START, RTH_END
ROOT=Path(__file__).resolve().parent
SAMPLE=ROOT/"data/sample/es-nq-tick-sample-2026-11-09"
OUT=ROOT/"data/derived/fabio_orderflow"
REPORT=ROOT/"reports/fabio_executed_footprint_2026-11-30.json"

def build(frame, tf):
    if tf not in (1,3,5): raise ValueError("unsupported timeframe")
    validate_ticks(frame)
    x=frame.copy()
    for col in ("bid_sz","ask_sz","volume","trade_count"):
        x[col]=x[col].astype("int64")
    x["local"]=pd.to_datetime(x.ts,utc=True).dt.tz_convert(NY)
    x=x[(x.local.dt.time>=RTH_START)&(x.local.dt.time<RTH_END)].copy()
    if x.empty: raise ValueError("no RTH prints")
    x["date"]=x.local.dt.date.astype(str)
    x["bucket"]=x.local.dt.floor(f"{tf}min")
    x["notional"]=x.price*x.volume
    fp=x.groupby(["date","bucket","price"],sort=True,as_index=False).agg(
        bid=("bid_sz","sum"),ask=("ask_sz","sum"),volume=("volume","sum"),records=("price","size"))
    fp["delta"]=fp.ask-fp.bid
    fp["available_at"]=fp.bucket+pd.Timedelta(minutes=tf)
    bars=x.groupby(["date","bucket"],sort=True,as_index=False).agg(
        open=("price","first"),high=("price","max"),low=("price","min"),close=("price","last"),
        bid=("bid_sz","sum"),ask=("ask_sz","sum"),volume=("volume","sum"),
        notional=("notional","sum"),minutes=("local",lambda s:s.dt.floor("min").nunique()))
    bars["delta"]=bars.ask-bars.bid
    bars["cvd"]=bars.groupby("date").delta.cumsum()
    bars["cum_volume"]=bars.groupby("date").volume.cumsum()
    bars["vwap"]=bars.groupby("date").notional.cumsum()/bars.cum_volume
    bars["available_at"]=bars.bucket+pd.Timedelta(minutes=tf)
    bars["complete_minute_coverage"]=bars.minutes.eq(tf)
    profiles=[]
    for (date,bucket), g in fp.groupby(["date","bucket"],sort=True):
        poc,val,vah=value_area(dict(zip(g.price,g.volume)))
        buy_peak_idx=g.delta.idxmax()
        sell_peak_idx=g.delta.idxmin()
        buy_peak=int(g.delta.max())
        sell_peak=int(g.delta.min())
        profiles.append(dict(date=date,bucket=bucket,poc=poc,val=val,vah=vah,
            buy_delta_peak_price=float(g.loc[buy_peak_idx,"price"]) if buy_peak>0 else None,
            buy_delta_peak=buy_peak if buy_peak>0 else None,
            sell_delta_peak_price=float(g.loc[sell_peak_idx,"price"]) if sell_peak<0 else None,
            sell_delta_peak=sell_peak if sell_peak<0 else None))
    bars=bars.merge(pd.DataFrame(profiles),on=["date","bucket"],validate="one_to_one")
    for col in ("buy_delta_peak","sell_delta_peak"):
        bars[col]=bars[col].astype("Int64")
    reconciled=fp.groupby(["date","bucket"])[["bid","ask","volume","delta"]].sum()
    compare=bars.set_index(["date","bucket"])[["bid","ask","volume","delta"]]
    pd.testing.assert_frame_equal(reconciled,compare,check_dtype=False,check_exact=True)
    if int(bars.volume.sum())!=int(x.volume.sum()): raise ValueError("volume mismatch")
    return fp,bars

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    summary={"status":"executed_orderflow_tools_only_not_strategy","live_authorized":False,"results":[]}
    for symbol in ("NQZ6","ESZ6"):
        raw=pd.read_parquet(SAMPLE/f"{symbol}_2026-11-09_ticks.parquet")
        for tf in (1,3,5):
            fp,bars=build(raw,tf)
            stem=f"{symbol}_2026-11-09_{tf}m"
            fp.to_parquet(OUT/f"{stem}_footprint.parquet",index=False)
            bars.to_parquet(OUT/f"{stem}_cvd_vwap.parquet",index=False)
            summary["results"].append(dict(symbol=symbol,tf=tf,footprint_levels=len(fp),bars=len(bars),
                complete_bars=int(bars.complete_minute_coverage.sum()),volume=int(bars.volume.sum()),
                final_cvd=int(bars.cvd.iloc[-1]),final_vwap=round(float(bars.vwap.iloc[-1]),4)))
    summary["limitations"]=["One RTH session only","No BBO/MBO, no proprietary Effort, no strategy decisions or P&L","68 percent value-area target is source-described; exact expansion and tie-break algorithm remain engineering conventions"]
    REPORT.write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))
if __name__=="__main__": main()



