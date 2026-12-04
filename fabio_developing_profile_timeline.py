"""Causal cash-session profile evolution from actual executed prints.

Distinguish developing session value from individual candle value. No bias,
regime, IVB, entry or P&L is inferred.
"""
from collections import Counter
from pathlib import Path
import pandas as pd

from fabio_executed_footprint import build, SAMPLE
from fabio_orderflow_features import NY, value_area
from fabio_candle_profile_alignment import audit

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "reports/fabio_developing_profile_timeline_2026-12-03.csv"


def timeline(raw, cutoff, tf=5):
    cutoff = pd.Timestamp(cutoff)
    if cutoff.tzinfo is None or tf not in (1,5):
        raise ValueError("aware cutoff and 1m/5m timeframe required")
    cutoff = cutoff.tz_convert(NY)
    start = pd.Timestamp(f"{cutoff.date()} 09:30",tz=NY)
    end = pd.Timestamp(f"{cutoff.date()} 16:00",tz=NY)
    if not start < cutoff <= end or (cutoff-start) % pd.Timedelta(minutes=tf):
        raise ValueError("cutoff must be a completed cash candle boundary")
    ts = pd.to_datetime(raw.ts,utc=True)
    observed = raw.loc[(ts>=start)&(ts<cutoff)].copy()
    if observed.empty or observed.symbol.astype(str).nunique()!=1 or not str(observed.symbol.iloc[0]).startswith(("NQ","ES")):
        raise ValueError("single NQ or ES index contract required")
    fp,bars = build(observed,tf)
    expected = pd.date_range(start,cutoff,freq=f"{tf}min",inclusive="left")
    if not pd.DatetimeIndex(bars.bucket).equals(expected) or not bars.complete_minute_coverage.all():
        raise ValueError("incomplete observed candle coverage")
    aligned,_ = audit(bars,tf)
    by_bucket = {t:g for t,g in fp.groupby("bucket",sort=True)}
    cumulative = Counter()
    previous = None
    rows = []
    for bar in aligned.itertuples():
        g = by_bucket[bar.bucket]
        cumulative.update(dict(zip(g.price,g.volume)))
        poc,val,vah = value_area(cumulative)
        if sum(cumulative.values()) != bar.cum_volume:
            raise ValueError("cumulative volume mismatch")
        if previous is None:
            migration = "initial"
        else:
            shifts = [v-p for v,p in zip((poc,val,vah),previous)]
            migration = "up" if all(v>0 for v in shifts) else "down" if all(v<0 for v in shifts) else "mixed_or_flat"
        previous = (poc,val,vah)
        rows.append(dict(symbol=observed.symbol.iloc[0],decision_et=bar.available_at.isoformat(),
            candle_close=bar.close,candle_delta=bar.delta,candle_volume=bar.volume,
            candle_poc=bar.poc,candle_val=bar.val,candle_vah=bar.vah,
            candle_value_direction=bar.value_area_direction,
            candle_three_way_alignment=bool(bar.three_way_alignment),
            session_poc=poc,session_val=val,session_vah=vah,
            session_volume=bar.cum_volume,session_delta=bar.cvd,session_vwap=bar.vwap,
            session_value_migration_descriptor=migration,
            close_location="above" if bar.close>vah else "below" if bar.close<val else "inside_or_at",
            manual_bias="",manual_regime="",eligible_for_trade_signal=False))
    return pd.DataFrame(rows)


def main():
    raw = pd.read_parquet(SAMPLE/"NQZ6_2026-11-09_ticks.parquet")
    rows = timeline(raw,"2026-11-09T16:00:00-05:00")
    rows.to_csv(OUTPUT,index=False)
    print("Rows",len(rows))
    print(rows.session_value_migration_descriptor.value_counts().to_dict())
    print(rows.close_location.value_counts().to_dict())
    print("Aligned candles",int(rows.candle_three_way_alignment.sum()))
    print("Aligned candle, session direction not matching",int((rows.candle_three_way_alignment & (((rows.candle_value_direction==1)&(rows.session_value_migration_descriptor!="up"))|((rows.candle_value_direction==-1)&(rows.session_value_migration_descriptor!="down")))).sum()))
    print(rows.loc[rows.decision_et.str.contains("T10:00:00"),["session_volume","session_delta","session_poc","session_val","session_vah"]].to_string(index=False))


if __name__=="__main__":
    main()
