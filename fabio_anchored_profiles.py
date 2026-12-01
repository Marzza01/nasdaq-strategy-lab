"""Price-level profiles and tape metrics; explicit causal anchors, no signals."""
from pathlib import Path
import json
import pandas as pd
from fabio_orderflow_features import validate_ticks, value_area, NY
from fabio_executed_footprint import SAMPLE, OUT

ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"reports/fabio_anchored_profiles_2026-11-30.json"

def prepare(raw):
    validate_ticks(raw)
    x=raw.copy()
    x["ts"]=pd.to_datetime(x.ts,utc=True)
    for c in ("volume","bid_sz","ask_sz","trade_count"):
        x[c]=x[c].astype("int64")
    return x

def anchored_profile(x,start,end,as_of):
    start,end,as_of=map(pd.Timestamp,(start,end,as_of))
    if any(t.tzinfo is None for t in (start,end,as_of)) or not start<end<=as_of:
        raise ValueError("anchor must be timezone-aware, closed and known at decision time")
    p=x[(x.ts>=start)&(x.ts<end)]
    if p.empty: raise ValueError("no executed trades in interval")
    hist=p.groupby("price",sort=True).agg(volume=("volume","sum"),bid=("bid_sz","sum"),ask=("ask_sz","sum"))
    hist["delta"]=hist.ask-hist.bid
    poc,val,vah=value_area(hist.volume.to_dict())
    # Local minima only, not a rule for selecting significant LVNs.
    grid=hist.reindex(pd.Index([i/4 for i in range(round(hist.index.min()*4),round(hist.index.max()*4)+1)],name="price"),fill_value=0)
    v=grid.volume
    grid["local_volume_minimum"]=(v<v.shift(1))&(v<v.shift(-1))
    buy_peak_price=hist.delta.idxmax()
    sell_peak_price=hist.delta.idxmin()
    buy_peak=int(hist.delta.max())
    sell_peak=int(hist.delta.min())
    stats=dict(start=start.isoformat(),end=end.isoformat(),as_of=as_of.isoformat(),
               volume=int(hist.volume.sum()),delta=int(hist.delta.sum()),poc=poc,val=val,vah=vah,
               vwap=float((p.price*p.volume).sum()/p.volume.sum()),
               buy_delta_peak_price=float(buy_peak_price) if buy_peak>0 else None,
               buy_delta_peak=buy_peak if buy_peak>0 else None,
               sell_delta_peak_price=float(sell_peak_price) if sell_peak<0 else None,
               sell_delta_peak=sell_peak if sell_peak<0 else None,
               local_minima=int(grid.local_volume_minimum.sum()))
    return grid.reset_index(),stats

def tape_seconds(x):
    q=x.copy()
    q["second"]=q.ts.dt.floor("s")
    g=q.groupby("second",sort=True).agg(records=("price","size"),trades=("trade_count","sum"),
        volume=("volume","sum"),bid=("bid_sz","sum"),ask=("ask_sz","sum"),
        max_record_volume=("volume","max"))
    g["delta"]=g.ask-g.bid
    g["available_at"]=g.index+pd.Timedelta(seconds=1)
    return g.reset_index()

def main():
    result=[]
    for symbol in ("NQZ6","ESZ6"):
        x=prepare(pd.read_parquet(SAMPLE/f"{symbol}_2026-11-09_ticks.parquet"))
        start=pd.Timestamp("2026-11-09 09:30",tz=NY)
        end=pd.Timestamp("2026-11-09 16:00",tz=NY)
        p=x[(x.ts>=start)&(x.ts<end)]
        tape=tape_seconds(p)
        tape.to_parquet(OUT/f"{symbol}_2026-11-09_tape_seconds.parquet",index=False)
        if int(tape.delta.sum())!=int(p.ask_sz.sum()-p.bid_sz.sum()): raise ValueError("tape conservation")
        for hours in (10,11,12,13,14,15,16):
            cutoff=pd.Timestamp(f"2026-11-09 {hours:02}:00",tz=NY)
            prof,s=anchored_profile(x,start,cutoff,cutoff)
            prof.to_parquet(OUT/f"{symbol}_2026-11-09_profile_to_{hours:02}.parquet",index=False)
            result.append(dict(symbol=symbol,**s,tape_active_seconds=int(len(tape))))
    REPORT.write_text(json.dumps(dict(status="causal_tool_validation_only",profiles=result,
        limitations=["RTH developing profiles; anchor selection by strategy not verified",
                     "Local minima are descriptors, not validated LVNs",
                     "No resting orders, individual participant identity or Nasdaq Effort",
                     "One date only"],live_authorized=False),indent=2),encoding="utf-8")
    print(json.dumps({"profiles":len(result),"full_session":[r for r in result if "T16:00" in r["end"]]},indent=2))
if __name__=="__main__": main()

