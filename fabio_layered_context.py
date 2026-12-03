"""Integrated observable context, not Fabio's complete strategy or signal.

The source describes direction, location, aggression in order. This module
exposes evidence for those layers at an explicit decision, leaving judgments null.
"""
from pathlib import Path
import json
import pandas as pd
from fabio_anchored_profiles import prepare, anchored_profile, tape_seconds
from fabio_executed_footprint import build, SAMPLE
from fabio_candle_profile_alignment import audit
from fabio_orderflow_features import NY

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "reports/fabio_layered_context_2026-12-03.json"


def context(raw, start, end, decision, tf=5):
    start,end,decision=map(pd.Timestamp,(start,end,decision))
    if any(t.tzinfo is None for t in (start,end,decision)):
        raise ValueError("aware times required")
    start,end,decision=(t.tz_convert(NY) for t in (start,end,decision))
    opening=decision.normalize()+pd.Timedelta(hours=9,minutes=30)
    closing=opening+pd.Timedelta(hours=6,minutes=30)
    if not opening<=start<end<=decision<=closing or decision.second or decision.microsecond or decision.nanosecond:
        raise ValueError("closed intraday interval required")
    if tf not in (1,5) or decision.minute % tf:
        raise ValueError("decision must be a complete candle boundary")
    # Validate only the observed prefix, never read future measurements.
    ts=pd.to_datetime(raw.ts,utc=True)
    observed=raw.loc[(ts>=opening)&(ts<decision)].copy()
    if observed.empty or observed.symbol.astype(str).nunique()!=1:
        raise ValueError("one observed dated contract required")
    symbol=str(observed.symbol.iloc[0])
    if not symbol.startswith("NQ"):
        raise ValueError("NQ only; ES is separate comparative context")
    x=prepare(observed)
    _, candles=build(observed,tf)
    expected=pd.date_range(opening,decision,freq=f"{tf}min",inclusive="left")
    if not pd.DatetimeIndex(candles.bucket).equals(expected) or not candles.complete_minute_coverage.all():
        raise ValueError("incomplete observed candle coverage")
    if len(candles)<2:
        raise ValueError("two completed candles required")
    aligned,_=audit(candles,tf)
    _,session=anchored_profile(x,opening,decision,decision)
    _,location=anchored_profile(x,start,end,decision)
    last=aligned.iloc[-1]
    tape=tape_seconds(x.loc[x.ts>=decision-pd.Timedelta(minutes=tf)])
    if int(tape.volume.sum())!=int(last.volume) or int(tape.delta.sum())!=int(last.delta):
        raise ValueError("tape/candle conservation failed")
    return {
      "symbol":symbol,"decision_et":decision.isoformat(),"timeframe_minutes":tf,
      "direction":{"developing_cash_profile":session,"daily_bias":None,"regime":None,
                   "ivb":None,"weekly_profile_context":None},
      "location":{"explicit_interval_profile":location,"anchor_status":"reviewer_not_adjudicated",
                  "relevant_poi":None},
      "aggression":{"last_closed_candle":{k:float(last[k]) for k in
          ("open","high","low","close","poc","val","vah","delta","cvd","vwap","volume",
           "poc_shift_ticks","val_shift_ticks","vah_shift_ticks")},
          "three_way_alignment_descriptor":bool(last.three_way_alignment),
          "active_tape_seconds":len(tape),"executed_volume":int(tape.volume.sum()),
          "executed_delta":int(tape.delta.sum()),"max_record_volume":int(tape.max_record_volume.max()),
          "big_trades":None,"nasdaq_effort":None,"passive_absorption":None},
      "model":None,"entry":None,"stop":None,"target":None,
      "eligible_for_pnl_backtest":False,"trade_signal_generated":False,"live_authorized":False,
      "limitations":["One-session data; observed-minute coverage is not feed completeness.",
                     "Explicit interval is a demonstration, not a source-validated A-B impulse.",
                     "Value-area expansion and strict alignment remain engineering conventions.",
                     "Max record size is not the proprietary Big Trades indicator."]}


def main():
    raw=pd.read_parquet(SAMPLE/"NQZ6_2026-11-09_ticks.parquet")
    result=context(raw,"2026-11-09T09:35:00-05:00","2026-11-09T09:45:00-05:00",
                   "2026-11-09T10:00:00-05:00")
    OUT.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
