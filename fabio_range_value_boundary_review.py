"""Separate observed range extrema from volume-derived value boundaries.

One explicit exercise; no adjudicated balance, acceptance or failed auction.
"""
from pathlib import Path
import pandas as pd
from fabio_fixed_value_review import fixed_review
from fabio_executed_footprint import build, SAMPLE

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_range_value_boundary_review_2026-12-03.csv"
ZONES=("above_range","upper_range_outside_value","inside_value","lower_range_outside_value","below_range")


def review(raw,start,reference_end,cutoff,tf=5):
    base=fixed_review(raw,start,reference_end,cutoff,tf)
    start,ref,cut=map(pd.Timestamp,(start,reference_end,cutoff))
    ts=pd.to_datetime(raw.ts,utc=True)
    anchor=raw.loc[(ts>=start)&(ts<ref)]
    low=float(anchor.price.min()); high=float(anchor.price.max())
    val=float(base.reference_val.iloc[0]); vah=float(base.reference_vah.iloc[0])
    if not low<=val<=vah<=high:
        raise ValueError("invalid reference boundaries")
    fp,bars=build(raw.loc[(ts>=start)&(ts<cut)].copy(),tf)
    groups={t.isoformat():g for t,g in fp.groupby("available_at")}
    last=float(bars.loc[bars.bucket<ref].iloc[-1].close)
    def location(p):
        return ("above_range" if p>high else "below_range" if p<low else "inside_or_at_range")
    prior=location(last)
    rows=[]
    for b in base.itertuples():
        g=groups[b.decision_et]
        p=g.price
        masks=(p>high,(p>vah)&(p<=high),(p>=val)&(p<=vah),(p>=low)&(p<val),p<low)
        here=location(b.close)
        row=dict(symbol=b.symbol,reference_available_et=b.reference_available_et,
            decision_et=b.decision_et,range_low=low,range_high=high,val=val,vah=vah,
            poc=b.reference_poc,close=b.close,volume=b.volume,delta=b.delta,
            value_close_location=b.close_location,range_close_location=here,
            range_transition=prior+"_to_"+here if prior!=here else "unchanged",
            traded_above_range=bool(b.high>high),traded_below_range=bool(b.low<low),
            manual_balance="",manual_acceptance="",manual_failed_auction="",eligible_for_trade_signal=False)
        for name,mask in zip(ZONES,masks):
            row[name+"_volume"]=int(g.loc[mask,"volume"].sum())
            row[name+"_delta"]=int(g.loc[mask,"delta"].sum())
        for field in ("volume","delta"):
            if sum(row[k+"_"+field] for k in ZONES)!=row[field]:
                raise ValueError("range/value conservation mismatch")
            if row["above_range_"+field]+row["upper_range_outside_value_"+field]!=getattr(b,"above_"+field):
                raise ValueError("upper value mismatch")
            if row["below_range_"+field]+row["lower_range_outside_value_"+field]!=getattr(b,"below_"+field):
                raise ValueError("lower value mismatch")
            if row["inside_value_"+field]!=getattr(b,"inside_or_at_"+field):
                raise ValueError("inside value mismatch")
        rows.append(row)
        prior=here
    return pd.DataFrame(rows)


if __name__=="__main__":
    raw=pd.read_parquet(SAMPLE/"NQZ6_2026-11-09_ticks.parquet")
    r=review(raw,"2026-11-09T09:30:00-05:00","2026-11-09T10:00:00-05:00","2026-11-09T16:00:00-05:00")
    r.to_csv(OUT,index=False)
    print("boundaries",r.iloc[0][["range_low","val","vah","range_high"]].to_dict())
    print("value",r.value_close_location.value_counts().to_dict(),"range",r.range_close_location.value_counts().to_dict())
    print("range transitions",r.range_transition.value_counts().to_dict())
    print("volume by zone", {k:int(r[k+"_volume"].sum()) for k in ZONES})
    print("delta by zone", {k:int(r[k+"_delta"].sum()) for k in ZONES})
    print(r.iloc[:4][["decision_et","close","value_close_location","range_close_location","above_range_volume","upper_range_outside_value_volume","inside_value_volume"]].to_string(index=False))
    print(r.loc[r.range_transition!="unchanged",["decision_et","close","range_transition","traded_above_range"]].to_string(index=False))
