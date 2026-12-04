"""Manual raw-print threshold study; never proprietary Big Trades or passive absorption."""
from pathlib import Path
import json
import pandas as pd
from fabio_anchored_profiles import prepare
from fabio_executed_footprint import SAMPLE
from fabio_orderflow_features import NY

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_large_execution_review_2026-12-03.json"


def review(raw,start,end,threshold):
    start,end=map(pd.Timestamp,(start,end))
    if any(t.tzinfo is None for t in (start,end)) or start>=end or type(threshold) is not int or threshold<=0:
        raise ValueError("valid aware interval and positive integer threshold required")
    if not isinstance(raw.ts.dtype,pd.DatetimeTZDtype):
        raise ValueError("aware source timestamps required")
    x=raw.loc[(raw.ts>=start)&(raw.ts<end)].copy()
    if x.empty:raise ValueError("no observed executions")
    for field in ("volume","bid_sz","ask_sz","trade_count"):
        v=pd.to_numeric(x[field],errors="raise")
        if not (v>=0).all() or not (v==v.round()).all():
            raise ValueError("integer nonnegative execution sizes required")
    if not (x.price>0).all():
        raise ValueError("positive trade prices required")
    x=prepare(x)
    if not str(x.symbol.iloc[0]).startswith("NQ") or not x.ts.is_unique or not (x.trade_count==1).all() or not (x.volume>0).all() or not ((x.bid_sz==0)|(x.ask_sz==0)).all():
        raise ValueError("single dated NQ, unique one-trade one-side positive records required")
    large=x.loc[x.volume>=threshold]
    def counts(y):
        return dict(records=len(y),volume=int(y.volume.sum()),bid=int(y.bid_sz.sum()),ask=int(y.ask_sz.sum()),delta=int(y.ask_sz.sum()-y.bid_sz.sum()))
    total=counts(x);selected=counts(large)
    small=counts(x.loc[x.volume<threshold])
    if any(total[k]!=selected[k]+small[k] for k in total):
        raise ValueError("partition failure")
    return dict(symbol=str(x.symbol.iloc[0]),start=start.isoformat(),end=end.isoformat(),threshold=threshold,
        total=total,selected=selected,remaining=small,max_record_volume=int(x.volume.max()),
        fraction_volume=selected["volume"]/total["volume"],
        first_selected_et=large.ts.iloc[0].tz_convert(NY).isoformat() if len(large) else None,
        proprietary_big_trades=None,passive_absorption=None,eligible_for_trade_signal=False)


def main():
    raw=pd.read_parquet(SAMPLE/"NQZ6_2026-11-09_ticks.parquet")
    a="2026-11-09T09:30:00-05:00";b="2026-11-09T16:00:00-05:00"
    rows=[review(raw,a,b,t) for t in (20,30)]
    OUT.write_text(json.dumps(rows,indent=2)+chr(10),encoding="utf-8")
    for r in rows:print(r["threshold"],r["selected"],"max",r["max_record_volume"],"fraction",r["fraction_volume"])

if __name__=="__main__":main()
