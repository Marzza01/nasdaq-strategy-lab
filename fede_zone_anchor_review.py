"""Explicit opposite-candle/series geometry and lifecycle; not an OB/Breaker detector."""
from pathlib import Path
import json
import math
import pandas as pd
from fede_full_session_data import load_symbol
from fede_b2026_poi_evidence import select_history, completed_candles
from fede_b2026_priority_chronology_audit import parse_ts

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fede_zone_anchor_review_2026-12-03.json"


def review(bars,tf,side,freeze,decision):
    freeze,decision=map(pd.Timestamp,(freeze,decision))
    if tf not in (1,5) or side not in (-1,1) or any(t.tzinfo is None for t in (freeze,decision)) or freeze>decision:
        raise ValueError("invalid settings")
    if not isinstance(bars.index,pd.DatetimeIndex) or bars.index.tz is None or not bars.index.is_unique or not bars.index.is_monotonic_increasing:
        raise ValueError("ordered aware unique starts required")
    duration=pd.Timedelta(minutes=tf)
    past=bars.loc[bars.index+duration<=decision]
    v=past[["open","high","low","close"]]
    if not all(math.isfinite(float(x)) for x in v.to_numpy().ravel()) or not ((v.low<=v[["open","close"]].min(axis=1))&(v.high>=v[["open","close"]].max(axis=1))).all():
        raise ValueError("invalid OHLC")
    pre=past.loc[past.index+duration<=freeze]
    opposite=(pre.close-pre.open)*side<0
    if not opposite.any():
        return None
    j=int(opposite.to_numpy().nonzero()[0][-1])
    i=j
    while i>0 and bool(opposite.iloc[i-1]) and pre.index[i]-pre.index[i-1]==duration:
        i-=1
    series=pre.iloc[i:j+1]
    last=series.iloc[-1]
    available=series.index[-1]+duration
    after=past.loc[past.index>=available]
    post=after.loc[after.index>=freeze]
    next_open=None
    if available in past.index:
        next_open=float(past.loc[available,"open"])
    def first(x,mask):
        return (x.index[mask][0]+duration).isoformat() if mask.any() else None
    levels={"last_opposite_close":float(last.close),"first_opposite_open":float(series.open.iloc[0]),
            "last_opposite_open":float(last.open),"next_completed_candle_open":next_open}
    checks={}
    for name,level in levels.items():
        if level is None:
            checks[name]=None
        else:
            checks[name]=dict(level=level,
                 first_close_beyond_available=first(after,(after.close-level)*side>0),
                 first_postfreeze_close_beyond_available=first(post,(post.close-level)*side>0))
    zones={}
    for name,lower,upper in (
        ("last_full",float(last.low),float(last.high)),
        ("last_body",float(min(last.open,last.close)),float(max(last.open,last.close))),
        ("series_full",float(series.low.min()),float(series.high.max()))):
        touch=(after.high>=lower)&(after.low<=upper)
        invalid=after.close<lower if side==1 else after.close>upper
        invalid_at=first(after,invalid)
        subsequent=after.loc[after.index>=pd.Timestamp(invalid_at)] if invalid_at else after.iloc[:0]
        retest=(subsequent.high>=lower)&(subsequent.low<=upper)
        zones[name]=dict(lower=lower,upper=upper,first_touch_available=first(after,touch),
            first_strict_opposite_close_available=invalid_at,
            first_later_overlap_available=first(subsequent,retest),
            first_postfreeze_touch_available=first(post,(post.high>=lower)&(post.low<=upper)))
    return dict(tf=tf,side=side,freeze=freeze.isoformat(),decision=decision.isoformat(),
        candidate_series_start=series.index[0].isoformat(),candidate_available=available.isoformat(),
        series_candles=len(series),anchor_checks=checks,zones=zones,
        manual_ob=None,manual_breaker=None,manual_cisd=None,eligible_for_trade_signal=False)


def main():
    minute,_=load_symbol("MNQ")
    minute=minute.set_index("timestamp_local").sort_index()
    events=pd.read_csv(ROOT/"reports/fede_b2026_priority_chronology_audit_2026-11-30.csv")
    rows=[]
    for e in events.to_dict("records"):
        cut=parse_ts(e["ifvg_available_at_et"])
        freeze=parse_ts(e["penetration_available_at_et"])-pd.Timedelta(minutes=1)
        hist,_=select_history(minute,e["trading_date"],cut)
        for tf in (1,5):
            r=review(completed_candles(hist,tf),tf,1 if e["candidate_trade_direction"]=="long" else -1,freeze,cut)
            if r is not None:rows.append(dict(event_id=e["event_id"],**r))
    OUT.write_text(json.dumps(rows,indent=2)+chr(10),encoding="utf-8")
    print("rows",len(rows),"multiple distinct close times",sum(len({v["first_postfreeze_close_beyond_available"] for v in r["anchor_checks"].values() if v is not None})>1 for r in rows))
    print("zone variants",sum(len(r["zones"]) for r in rows),"opposite close and later overlap",sum(bool(v["first_later_overlap_available"]) for r in rows for v in r["zones"].values()))

if __name__=="__main__":main()
