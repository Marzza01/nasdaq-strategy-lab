"""Executed volume relative to the previous developing value area; not a regime classifier."""
from pathlib import Path
import pandas as pd
from fabio_developing_profile_timeline import timeline
from fabio_executed_footprint import build, SAMPLE
from fabio_orderflow_features import NY

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_auction_acceptance_review_2026-12-03.csv"


def review(raw, cutoff, tf=5):
    cut=pd.Timestamp(cutoff)
    t=timeline(raw,cut,tf)
    start=pd.Timestamp(f"{cut.tz_convert(NY).date()} 09:30",tz=NY)
    ts=pd.to_datetime(raw.ts,utc=True)
    fp,_=build(raw.loc[(ts>=start)&(ts<cut)].copy(),tf)
    groups={str(k.isoformat()):g for k,g in fp.groupby("available_at")}
    rows=[]
    for i in range(1,len(t)):
        before,now=t.iloc[i-1],t.iloc[i]
        g=groups[now.decision_et]
        above=g.price>before.session_vah
        below=g.price<before.session_val
        inside=~(above|below)
        record={"symbol":now.symbol,"decision_et":now.decision_et,
                "reference_available_et":before.decision_et,
                "reference_val":before.session_val,"reference_vah":before.session_vah,
                "close":now.candle_close,"volume":int(now.candle_volume),"delta":int(now.candle_delta)}
        for label,mask in (("above",above),("inside_or_at",inside),("below",below)):
            v=int(g.loc[mask,"volume"].sum())
            record[label+"_volume"]=v
            record[label+"_delta"]=int(g.loc[mask,"delta"].sum())
            record[label+"_fraction"]=v/record["volume"]
        if sum(record[k+"_volume"] for k in ("above","inside_or_at","below"))!=record["volume"]:
            raise ValueError("volume mismatch")
        if sum(record[k+"_delta"] for k in ("above","inside_or_at","below"))!=record["delta"]:
            raise ValueError("delta mismatch")
        record["close_location"]="above" if now.candle_close>before.session_vah else "below" if now.candle_close<before.session_val else "inside_or_at"
        record["acceptance_manual"]=""
        record["regime_manual"]=""
        record["eligible_for_trade_signal"]=False
        rows.append(record)
    return pd.DataFrame(rows)


if __name__=="__main__":
    raw=pd.read_parquet(SAMPLE/"NQZ6_2026-11-09_ticks.parquet")
    result=review(raw,"2026-11-09T16:00:00-05:00")
    result.to_csv(OUT,index=False)
    print("rows",len(result),"volume",int(result.volume.sum()))
    print("close location",result.close_location.value_counts().to_dict())
    for side in ("above","below","inside_or_at"):
        print(side,int(result[side+"_volume"].sum()),int(result[side+"_delta"].sum()))
    print("outside close / majority volume inside",int(((result.close_location!="inside_or_at")&(result.inside_or_at_fraction>0.5)).sum()))
