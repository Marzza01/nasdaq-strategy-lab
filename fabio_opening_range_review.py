"""Observable opening range and traded-volume profile, not proprietary IVB."""
from pathlib import Path
import json
import pandas as pd
from fabio_anchored_profiles import prepare, anchored_profile
from fabio_executed_footprint import SAMPLE
from fabio_orderflow_features import NY

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_opening_range_review_2026-12-03.json"
DURATIONS=(15,30,60)


def opening_review(raw,session_date,minutes,as_of):
    if minutes not in DURATIONS:
        raise ValueError("unsupported opening interval")
    cut=pd.Timestamp(as_of)
    if cut.tzinfo is None:
        raise ValueError("timezone-aware cutoff required")
    cut=cut.tz_convert(NY)
    date=pd.Timestamp(session_date).date()
    start=pd.Timestamp(f"{date} 09:30",tz=NY)
    end=start+pd.Timedelta(minutes=minutes)
    close=pd.Timestamp(f"{date} 16:00",tz=NY)
    if not end<=cut<=close or cut!=cut.floor("min"):
        raise ValueError("closed opening range and whole-minute cutoff required")
    if not isinstance(raw.ts.dtype,pd.DatetimeTZDtype):
        raise ValueError("timezone-aware source timestamps required")
    ts=pd.to_datetime(raw.ts,utc=True)
    # Only records known before the cutoff are passed to calculation.
    selected=raw.loc[(ts>=start)&(ts<cut)].copy()
    if selected.empty:
        raise ValueError("no observed trades before cutoff")
    x=prepare(selected)
    if not str(x.symbol.iloc[0]).startswith("NQ"):
        raise ValueError("NQ dated-contract input required")
    if not x.ts.is_unique or not (x.volume>0).all() or not (x.trade_count>0).all():
        raise ValueError("unique positive trade records required")
    observed=pd.DatetimeIndex(x.ts.dt.floor("min").unique()).sort_values()
    expected=pd.date_range(start,cut,freq="min",inclusive="left").tz_convert("UTC")
    if not observed.equals(expected):
        raise ValueError("missing observed print minutes; review coverage")
    a=x.loc[x.ts<end]
    high=float(a.price.max());low=float(a.price.min())
    _,profile=anchored_profile(x,start,end,end)
    post=x.loc[x.ts>=end]
    bars=post.groupby(post.ts.dt.floor("min"),sort=True).agg(close=("price","last"))
    def first(mask,frame,field):
        if not mask.any():return None
        return pd.Timestamp(frame.loc[mask,field].iloc[0]).tz_convert(NY).isoformat()
    def first_close(mask):
        if not mask.any():return None
        return (pd.Timestamp(bars.index[mask][0])+pd.Timedelta(minutes=1)).tz_convert(NY).isoformat()
    return dict(symbol=str(x.symbol.iloc[0]),session_date=str(date),minutes=minutes,
        start_et=start.isoformat(),available_et=end.isoformat(),as_of_et=cut.isoformat(),
        high=high,low=low,mid=(high+low)/2,range_points=high-low,
        volume=profile["volume"],delta=profile["delta"],poc=profile["poc"],
        val=profile["val"],vah=profile["vah"],vwap=profile["vwap"],
        first_print_above_et=first(post.price>high,post,"ts"),
        first_print_below_et=first(post.price<low,post,"ts"),
        first_minute_close_above_et=first_close(bars.close>high),
        first_minute_close_below_et=first_close(bars.close<low),
        observed_minutes=len(observed),post_volume=int(post.volume.sum()),
        post_delta=int(post.ask_sz.sum()-post.bid_sz.sum()),
        ivb_bias=None,protection=None,projection=None,reaction_zones=None,
        acceptance_manual=None,eligible_for_trade_signal=False)


def main():
    raw=pd.read_parquet(SAMPLE/"NQZ6_2026-11-09_ticks.parquet")
    result=[opening_review(raw,"2026-11-09",m,"2026-11-09T16:00:00-05:00") for m in DURATIONS]
    for r in result:
        print({k:r[k] for k in ("minutes","high","low","mid","volume","delta","poc","val","vah","first_minute_close_above_et","first_minute_close_below_et")})
    OUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":main()
