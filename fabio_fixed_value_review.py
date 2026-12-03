"""Explicit fixed-reference auction exercise; not a Fabio regime classifier."""
from pathlib import Path
import pandas as pd
from fabio_anchored_profiles import prepare, anchored_profile
from fabio_executed_footprint import build, SAMPLE
from fabio_orderflow_features import NY

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_fixed_value_review_2026-12-03.csv"


def fixed_review(raw, start, reference_end, cutoff, tf=5):
    start,ref,cut=map(pd.Timestamp,(start,reference_end,cutoff))
    if any(t.tzinfo is None for t in (start,ref,cut)) or not start<ref<cut:
        raise ValueError("closed reference before decision required")
    start,ref,cut=(t.tz_convert(NY) for t in (start,ref,cut))
    opening=pd.Timestamp(f"{cut.date()} 09:30",tz=NY)
    closing=pd.Timestamp(f"{cut.date()} 16:00",tz=NY)
    interval=pd.Timedelta(minutes=tf)
    if tf not in (1,5) or not opening<=start<ref<cut<=closing or any((t-opening)%interval for t in (start,ref,cut)):
        raise ValueError("complete cash candle boundaries required")
    ts=pd.to_datetime(raw.ts,utc=True)
    observed=raw.loc[(ts>=start)&(ts<cut)].copy()
    if observed.empty or observed.symbol.nunique()!=1 or not str(observed.symbol.iloc[0]).startswith("NQ"):
        raise ValueError("single NQ contract required")
    x=prepare(observed)
    _,anchor=anchored_profile(x,start,ref,ref)
    fp,bars=build(observed,tf)
    if not pd.DatetimeIndex(bars.bucket).equals(pd.date_range(start,cut,freq=interval,inclusive="left")) or not bars.complete_minute_coverage.all():
        raise ValueError("incomplete observed candle coverage")
    groups={t:g for t,g in fp.groupby("bucket")}
    rows=[]
    last_reference_close=float(bars.loc[bars.bucket<ref].iloc[-1].close)
    prior=("above" if last_reference_close>anchor["vah"] else
           "below" if last_reference_close<anchor["val"] else "inside_or_at")
    for b in bars.loc[bars.bucket>=ref].itertuples():
        g=groups[b.bucket]
        above=g.price>anchor["vah"]
        below=g.price<anchor["val"]
        side="above" if b.close>anchor["vah"] else "below" if b.close<anchor["val"] else "inside_or_at"
        row=dict(symbol=observed.symbol.iloc[0],reference_start=start.isoformat(),reference_available_et=ref.isoformat(),
                 reference_val=anchor["val"],reference_poc=anchor["poc"],reference_vah=anchor["vah"],
                 decision_et=b.available_at.isoformat(),close=b.close,high=b.high,low=b.low,
                 volume=int(b.volume),delta=int(b.delta),close_location=side,
                 transition=prior+"_to_"+side if side!=prior else "unchanged",
                 range_exceeds_upper=bool(b.high>anchor["vah"]),range_exceeds_lower=bool(b.low<anchor["val"]),
                 manual_balance="",manual_acceptance="",manual_failed_auction="",eligible_for_trade_signal=False)
        for name,mask in (("above",above),("below",below),("inside_or_at",~(above|below))):
            row[name+"_volume"]=int(g.loc[mask,"volume"].sum())
            row[name+"_delta"]=int(g.loc[mask,"delta"].sum())
        for field in ("volume","delta"):
            if sum(row[k+"_"+field] for k in ("above","below","inside_or_at"))!=row[field]:
                raise ValueError("conservation mismatch")
        rows.append(row)
        prior=side
    return pd.DataFrame(rows)


if __name__=="__main__":
    raw=pd.read_parquet(SAMPLE/"NQZ6_2026-11-09_ticks.parquet")
    r=fixed_review(raw,"2026-11-09T09:30:00-05:00","2026-11-09T10:00:00-05:00","2026-11-09T16:00:00-05:00")
    r.to_csv(OUT,index=False)
    print("rows",len(r),"reference",r.iloc[0][["reference_val","reference_poc","reference_vah"]].to_dict())
    print(r.close_location.value_counts().to_dict(),r.transition.value_counts().to_dict())
    print("volume",r.volume.sum(),"delta",r.delta.sum())
    print(r.loc[r.transition!="unchanged",["decision_et","transition","close","above_volume","inside_or_at_volume","below_volume"]].to_string(index=False))
