"""Evaluate explicit, confirmed swing-pair bounds; never choose external structure."""
from pathlib import Path
import json
import math
import pandas as pd
from fede_full_session_data import load_symbol

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/"reports/fede_htf_swing_review_2026-12-03.json"
OUT=ROOT/"reports/fede_structure_range_review_2026-12-03.json"


def range_review(bars,low,high,freeze,decision):
    freeze,decision=map(pd.Timestamp,(freeze,decision))
    la,ha=map(pd.Timestamp,(low["available_et"],high["available_et"]))
    lp,hp=map(pd.Timestamp,(low["pivot_et"],high["pivot_et"]))
    if any(t.tzinfo is None for t in (freeze,decision,la,ha,lp,hp)):
        raise ValueError("aware timestamps required")
    if not lp<la<=freeze or not hp<ha<=freeze or freeze>decision:
        raise ValueError("anchor not confirmed before freeze")
    lo,hi=float(low["price"]),float(high["price"])
    if not math.isfinite(lo) or not math.isfinite(hi) or not 0<lo<hi:
        raise ValueError("invalid bounds")
    if not isinstance(bars.index,pd.DatetimeIndex) or bars.index.tz is None or not bars.index.is_unique or not bars.index.is_monotonic_increasing:
        raise ValueError("ordered unique aware bar starts required")
    anchor=max(la,ha)
    past=bars.loc[(bars.index>=anchor)&(bars.index+pd.Timedelta(minutes=1)<=decision)]
    if not past.empty:
        v=past[["high","low","close"]]
        if not all(math.isfinite(float(x)) for x in v.to_numpy().ravel()) or not ((v.low<=v.close)&(v.close<=v.high)).all():
            raise ValueError("invalid OHLC")
    pre=past.loc[past.index+pd.Timedelta(minutes=1)<=freeze]
    post=past.loc[past.index>=freeze]
    def side(p):
        return "above" if p>hi else "below" if p<lo else "inside_or_at"
    def summary(x):
        def first(mask):
            return (x.index[mask][0]+pd.Timedelta(minutes=1)).isoformat() if mask.any() else None
        return dict(observed_minutes=len(x),first_high_excursion_available=first(x.high>hi),
            first_low_excursion_available=first(x.low<lo),first_close_above_available=first(x.close>hi),
            first_close_below_available=first(x.close<lo),
            last_close=float(x.close.iloc[-1]) if len(x) else None,
            last_close_location=side(x.close.iloc[-1]) if len(x) else None)
    return dict(low=low,high=high,anchor_available_et=anchor.isoformat(),freeze_et=freeze.isoformat(),
        decision_et=decision.isoformat(),pre=summary(pre),post=summary(post),
        external_range=None,protected_swing=None,structure_label=None,eligible_for_trade_signal=False)


def main():
    minute,_=load_symbol("MNQ")
    minute=minute.set_index("timestamp_local").sort_index()
    events=json.loads(SOURCE.read_text(encoding="utf-8"))
    result=[]
    excluded=0
    for event in events:
        for low in event["pre_penetration"]["low"]:
            for high in event["pre_penetration"]["high"]:
                if low["price"]>=high["price"]:
                    excluded+=1
                    continue
                r=range_review(minute,low,high,event["pre_penetration_cutoff"],event["decision_cutoff"])
                result.append(dict(event_id=event["event_id"],timeframe_minutes=event["timeframe_minutes"],
                                   pivot_width=event["pivot_width"],**r))
    OUT.write_text(json.dumps(dict(source_rows=len(events),invalid_bounds_excluded=excluded,
        note="all available candidate pairs, no selection; gaps preserved; excursions known only at minute close",
        rows=result),indent=2)+"\n",encoding="utf-8")
    print("candidate pairs",len(result),"invalid bounds",excluded,
          "pre close beyond",sum(bool(r["pre"]["first_close_above_available"] or r["pre"]["first_close_below_available"]) for r in result),
          "post close beyond",sum(bool(r["post"]["first_close_above_available"] or r["post"]["first_close_below_available"]) for r in result))

if __name__=="__main__":main()
