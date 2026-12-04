"""Independent arithmetic replay of selected IFVG geometry, through decision only."""
from pathlib import Path
import json
import pandas as pd
from fede_full_session_data import load_symbol, session_open_for

ROOT=Path(__file__).resolve().parent
R=ROOT/"reports"
OUT=R/"fede_ifvg_geometry_verification_2026-12-03.json"


def verify(minute,event,chron):
    cut=pd.Timestamp(chron["ifvg_available_at_et"])
    start=session_open_for(pd.Timestamp(chron["trading_date"]).date())
    tf=int(event["candidate_timeframe_minutes"])
    if cut.tzinfo is None or tf not in (1,5,15) or cut!=pd.Timestamp(event["ifvg_available_at"]):
        raise ValueError("invalid decision identity")
    if event["event_id"]!=chron["event_id"] or tf!=int(chron["ifvg_timeframe_minutes"]):
        raise ValueError("event mismatch")
    cut=cut.tz_convert("America/New_York")
    x=minute.loc[(minute.index>=start)&(minute.index<cut),["open","high","low","close"]]
    if not x.index.equals(pd.date_range(start,cut,freq="min",inclusive="left")) or len(x)%tf:
        raise ValueError("missing or partial decision candles")
    bars=x.resample(f"{tf}min",origin=start).agg({"open":"first","high":"max","low":"min","close":"last"})
    c=int(event["ifvg_created_index"]);i=int(event["ifvg_inverted_index"])
    if not 2<=c<i==len(bars)-1:raise ValueError("candidate index mismatch")
    first,third=bars.iloc[c-2],bars.iloc[c]
    side=1 if chron["candidate_trade_direction"]=="long" else -1 if chron["candidate_trade_direction"]=="short" else 0
    if not side:raise ValueError("invalid side")
    lower,upper=(float(third.high),float(first.low)) if side==1 else (float(first.high),float(third.low))
    if not lower<upper or (lower,upper)!=(float(event["fvg_lower"]),float(event["fvg_upper"])):
        raise ValueError("FVG geometry mismatch")
    closes=bars.iloc[c+1:].close
    crossed=closes>upper if side==1 else closes<lower
    if not crossed.any() or crossed[crossed].index[0]!=bars.index[i]:
        raise ValueError("not first strict close")
    decision_close=float(bars.close.iloc[i])
    if decision_close!=float(event["inversion_close"]):raise ValueError("inversion close mismatch")
    formation=bars.index[c]+pd.Timedelta(minutes=tf)
    if formation!=pd.Timestamp(chron["fvg_created_available_at_et"]):raise ValueError("formation mismatch")
    return dict(event_id=event["event_id"],sweep_group_id=chron["sweep_group_id"],tf=tf,decision=cut.isoformat(),
        fvg_formation=formation.isoformat(),lower=lower,upper=upper,original_gap_direction=-side,
        inversion_direction=side,decision_close=decision_close,strict_beyond_ticks=int(round((decision_close-(upper if side==1 else lower))*side*4)),
        earlier_closes_checked=len(closes)-1,first_strict_close_verified=True,
        source_context_validated=False,eligible_for_backtest=False)


def main():
    raw,_=load_symbol("MNQ")
    minute=raw.set_index("timestamp_local").sort_index()
    e=pd.read_csv(R/"fede_b2026_event_review_candidates_132.csv").set_index("event_id",drop=False)
    ch=pd.read_csv(R/"fede_b2026_priority_chronology_audit_2026-11-30.csv")
    if not e.index.is_unique or ch.event_id.duplicated().any():raise ValueError("duplicate event")
    rows=[verify(minute,e.loc[a["event_id"]].to_dict(),a) for a in ch.to_dict("records")]
    OUT.write_text(json.dumps(rows,indent=2)+chr(10),encoding="utf-8")
    for a in rows:print(a["event_id"],a["lower"],a["upper"],a["decision_close"],"strict ticks",a["strict_beyond_ticks"],"earlier closes",a["earlier_closes_checked"])

if __name__=="__main__":main()
