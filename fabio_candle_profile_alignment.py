"""Descriptive audit of Fabio's source-described candle-profile alignment.
Counts value-area migration + candle direction + executed delta agreement.
No signals, entries, exits, P&L or expectancy are produced.
"""
from pathlib import Path
import json
import pandas as pd
ROOT=Path(__file__).resolve().parent
DATA=ROOT/"data/derived/fabio_orderflow"
REPORT=ROOT/"reports/fabio_candle_profile_alignment_2026-12-01.json"
TICK=0.25

def direction(value):
    return 1 if value>0 else (-1 if value<0 else 0)

def audit(candles:pd.DataFrame,timeframe:int)->tuple[pd.DataFrame,dict]:
    required={"bucket","open","close","delta","poc","val","vah","complete_minute_coverage"}
    missing=required-set(candles.columns)
    if missing: raise ValueError(f"missing columns: {sorted(missing)}")
    x=candles.copy().sort_values("bucket").reset_index(drop=True)
    if x.bucket.duplicated().any(): raise ValueError("duplicate candle bucket")
    for c in ("open","close","delta","poc","val","vah"):
        x[c]=pd.to_numeric(x[c],errors="raise")
        if x[c].isna().any(): raise ValueError(f"null values in {c}")
    x["poc_shift_ticks"]=x.poc.diff()/TICK
    x["val_shift_ticks"]=x.val.diff()/TICK
    x["vah_shift_ticks"]=x.vah.diff()/TICK
    def value_direction(row):
        shifts=[row.poc_shift_ticks,row.val_shift_ticks,row.vah_shift_ticks]
        if all(v>0 for v in shifts): return 1
        if all(v<0 for v in shifts): return -1
        return 0
    x["value_area_direction"]=[value_direction(r) for r in x.itertuples(index=False)]
    x["candle_direction"]=[direction(v) for v in (x.close-x.open)]
    x["delta_direction"]=[direction(v) for v in x.delta]
    x["value_delta_aligned"]=(x.value_area_direction!=0)&(x.value_area_direction==x.delta_direction)
    x["value_candle_aligned"]=(x.value_area_direction!=0)&(x.value_area_direction==x.candle_direction)
    x["three_way_alignment"]=(x.value_area_direction!=0)&(x.value_area_direction==x.candle_direction)&(x.value_area_direction==x.delta_direction)
    x["source_example_conflict"]=(x.value_area_direction!=0)&(x.candle_direction!=0)&(x.value_area_direction!=x.candle_direction)
    complete=x[x.complete_minute_coverage.astype(bool)]
    summary={"timeframe_minutes":timeframe,"bars":len(x),"complete_bars":len(complete),
        "value_area_up":int((complete.value_area_direction==1).sum()),
        "value_area_down":int((complete.value_area_direction==-1).sum()),
        "value_area_unchanged_or_mixed":int((complete.value_area_direction==0).sum()),
        "value_delta_aligned":int(complete.value_delta_aligned.sum()),
        "value_candle_aligned":int(complete.value_candle_aligned.sum()),
        "three_way_alignment":int(complete.three_way_alignment.sum()),
        "value_candle_conflicts":int(complete.source_example_conflict.sum()),
        "bars_with_nonzero_value_area_direction":int((complete.value_area_direction!=0).sum())}
    return x,summary

def main():
    summaries=[]
    for tf in (1,5):
        path=DATA/f"NQZ6_2026-11-09_{tf}m_footprint.parquet"
        # The footprint parquet is per price. The corresponding CVD/VWAP parquet is per candle.
        bars=DATA/f"NQZ6_2026-11-09_{tf}m_cvd_vwap.parquet"
        if not bars.is_file():
            # Existing legacy feature build contains 3m/5m candles, but this audit
            # deliberately consumes only the new executed-tick candle aggregates.
            raise FileNotFoundError(bars)
        candles=pd.read_parquet(bars)
        out,summary=audit(candles,tf)
        out.to_parquet(DATA/f"NQZ6_2026-11-09_{tf}m_alignment_audit.parquet",index=False)
        summaries.append(summary)
    report={"status":"one_day_descriptive_alignment_audit_not_backtest","instrument":"NQZ6",
        "date":"2026-11-09","timeframes_minutes":[1,5],"summaries":summaries,
        "method":"A bar is three-way aligned only when POC, VAL and VAH all migrate in one direction and that direction matches both candle close-open direction and executed ask-minus-bid delta.",
        "limitations":["One NQ session only","68 percent value-area target is stated by Fabio; exact expansion and tie-break algorithm remain unverified",
          "Strict three-way alignment is a research descriptor, not a published numeric Fabio threshold",
          "No entries, stops, targets, costs, fills, P&L or expectancy","Not NASDAQ Effort and not evidence of passive absorption"],
        "live_authorized":False}
    REPORT.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()

