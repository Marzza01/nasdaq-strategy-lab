"""Observed 40-tick span bars, not DeepCharts range bars or proprietary Effort."""
from pathlib import Path
import json
import pandas as pd
from fabio_anchored_profiles import prepare
from fabio_executed_footprint import SAMPLE
from fabio_orderflow_features import effort_result, NY

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_range40_effort_review_2026-12-03.json"


def build(raw,start,cutoff):
    start,cut=map(pd.Timestamp,(start,cutoff))
    if any(t.tzinfo is None for t in (start,cut)) or start>=cut:
        raise ValueError("aware nonempty interval required")
    if not isinstance(raw.ts.dtype,pd.DatetimeTZDtype):
        raise ValueError("aware source timestamps required")
    x=raw.loc[(raw.ts>=start)&(raw.ts<cut)].copy()
    if x.empty: raise ValueError("no prints")
    for c in ("volume","bid_sz","ask_sz","trade_count"):
        v=pd.to_numeric(x[c],errors="raise")
        if not (v>=0).all() or not v.eq(v.round()).all():
            raise ValueError("integer nonnegative sizes required")
    x=prepare(x)
    if not str(x.symbol.iloc[0]).startswith("NQ") or not x.ts.is_unique or not (x.volume>0).all() or not (x.trade_count>0).all() or not (x.price>0).all():
        raise ValueError("unique positive NQ executions required")
    # A print belongs to exactly one bar. No invented ticks or OHLC interpolation.
    px=(x.price.to_numpy()*4).round().astype("int64")
    bid=x.bid_sz.to_numpy();ask=x.ask_sz.to_numpy()
    counts=x.trade_count.to_numpy()
    rows=[];lo=hi=op=None;vbid=vask=trades=records=0;j=0
    def emit(k,complete):
        span=int(hi-lo);progress=int(px[k]-op)
        delta=int(vask-vbid)
        return dict(start_et=x.ts.iloc[j].tz_convert(NY).isoformat(),
            last_print_et=x.ts.iloc[k].tz_convert(NY).isoformat(),
            available_et=x.ts.iloc[k].tz_convert(NY).isoformat() if complete else None,
            complete=complete,open=float(op/4),high=float(hi/4),low=float(lo/4),close=float(px[k]/4),
            span_ticks=span,overshoot_ticks=max(0,span-40),records=records,trades=int(trades),
            volume=int(vbid+vask),bid=int(vbid),ask=int(vask),delta=delta,
            **effort_result(delta,progress),nasdaq_effort=None,passive_absorption=None,
            exhaustion_manual=None,eligible_for_trade_signal=False)
    for k,p in enumerate(px):
        if op is None:
            j=k;lo=hi=op=p;vbid=vask=trades=records=0
        lo=min(lo,p);hi=max(hi,p)
        vbid+=bid[k];vask+=ask[k];trades+=counts[k];records+=1
        if hi-lo>=40:
            rows.append(emit(k,True));op=None
    if op is not None:rows.append(emit(len(px)-1,False))
    for k,expected in (("volume",int(x.volume.sum())),("bid",int(x.bid_sz.sum())),("ask",int(x.ask_sz.sum())),("trades",int(x.trade_count.sum())),("records",len(x))):
        if sum(r[k] for r in rows)!=expected:raise ValueError("conservation failure "+k)
    return rows


def main():
    raw=pd.read_parquet(SAMPLE/"NQZ6_2026-11-09_ticks.parquet")
    r=build(raw,"2026-11-09T09:30:00-05:00","2026-11-09T16:00:00-05:00")
    c=[x for x in r if x["complete"]]
    s=dict(bars=len(r),completed=len(c),tail=len(r)-len(c),
        completed_volume=sum(x["volume"] for x in c),tail_volume=sum(x["volume"] for x in r if not x["complete"]),
        aligned=sum(x["aggression_progress_alignment"]==1 for x in c),
        opposed=sum(x["aggression_progress_alignment"]==-1 for x in c),
        zero_alignment=sum(x["aggression_progress_alignment"]==0 for x in c),
        overshoot_bars=sum(x["overshoot_ticks"]>0 for x in c),max_span=max(x["span_ticks"] for x in c))
    OUT.write_text(json.dumps(dict(convention="40 tick high-low span; closing execution included; next starts on next print; no synthetic price path",summary=s,rows=r),indent=2)+chr(10),encoding="utf-8")
    print("Range",s)
if __name__=="__main__":main()
