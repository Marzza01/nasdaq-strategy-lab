"""Confirmed swing candidates for manual structure review; never Daily Bias."""
from pathlib import Path
import json
import pandas as pd
from fede_b2026_poi_evidence import select_history, completed_candles
from fede_smt_pivot_audit import _confirmed_pivots
from fede_b2026_priority_chronology_audit import parse_ts
from fede_full_session_data import load_symbol

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fede_htf_swing_review_2026-12-03.json"


def swings(candles,tf,width,as_of):
    cutoff=pd.Timestamp(as_of)
    if cutoff.tzinfo is None or tf not in (15,60,240) or width not in (1,2):
        raise ValueError("invalid swing review settings")
    past=candles.loc[candles.index+pd.Timedelta(minutes=tf)<=cutoff].copy()
    if not past.index.is_monotonic_increasing or past.index.has_duplicates:
        raise ValueError("invalid candle chronology")
    groups=past.index.to_series().diff().ne(pd.Timedelta(minutes=tf)).cumsum()
    sides={"low":[],"high":[]}
    for _,segment in past.groupby(groups):
        bars=[dict(t=t.to_pydatetime(),l=r.low,h=r.high) for t,r in segment.iterrows()]
        lows,highs=_confirmed_pivots(bars,tf,width,width)
        for side,items in (("low",lows),("high",highs)):
            sides[side].extend(dict(price=p.price,pivot_et=pd.Timestamp(p.timestamp).tz_convert("America/New_York").isoformat(),
                 available_et=pd.Timestamp(p.available_at).tz_convert("America/New_York").isoformat()) for p in items)
    return {side:items[-2:] for side,items in sides.items()}


def main():
    minute,_=load_symbol("MNQ")
    minute=minute.set_index("timestamp_local")
    events=pd.read_csv(ROOT/"reports/fede_b2026_priority_chronology_audit_2026-11-30.csv")
    rows=[]
    for event in events.to_dict("records"):
        cutoff=parse_ts(event["ifvg_available_at_et"])
        pre=parse_ts(event["penetration_available_at_et"])-pd.Timedelta(minutes=1)
        history,dates=select_history(minute,event["trading_date"],cutoff)
        for tf in (15,60,240):
            bars=completed_candles(history,tf)
            for width in (1,2):
                rows.append(dict(event_id=event["event_id"],sweep_group_id=event["sweep_group_id"],timeframe_minutes=tf,pivot_width=width,
                    history_first_session=dates[0],pre_penetration_cutoff=pre.isoformat(),decision_cutoff=cutoff.isoformat(),
                    pre_penetration=swings(bars,tf,width,pre),at_decision=swings(bars,tf,width,cutoff),
                    external_swing=None,protected_swing=None,structure=None,daily_bias=None,eligible_for_trade_signal=False))
    if len(rows)!=42:
        raise ValueError("unexpected cohort")
    OUT.write_text(json.dumps(rows,indent=2)+"\n",encoding="utf-8")
    print("Rows",len(rows))
    for row in rows:
        if row["event_id"].startswith("2026-10-07"):
            print(row["timeframe_minutes"],row["pivot_width"],{k:[p["price"] for p in v] for k,v in row["at_decision"].items()})
if __name__=="__main__":
    main()
