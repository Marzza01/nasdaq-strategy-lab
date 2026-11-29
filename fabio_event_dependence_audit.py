"""Robust dependence and impulse audit for the one-day Fabio studies.

Descriptive only: no strategy rules, signals, fills, P&L or performance claims.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from statistics import mean, median
import pandas as pd

ROOT=Path(__file__).resolve().parent
REPORTS=ROOT/"reports"
SAMPLE=ROOT/"data"/"sample"/"es-nq-tick-sample-2026-11-09"
EFFORT=REPORTS/"fabio_effort_forward_events_2026-11-09.csv"
CROSS=REPORTS/"fabio_cross_market_events_2026-11-09.csv"
OUT_JSON=REPORTS/"fabio_event_dependence_audit_2026-11-09.json"
OUT_CSV=REPORTS/"fabio_event_dependence_audit_2026-11-09.csv"
OUT_MD=ROOT/"FABIO_EVENT_DEPENDENCE_AUDIT_2026-11-29.md"
NY="America/New_York"
RTH_START_MIN=9*60+30
BLOCK_MINUTES=30


def _aware_times(series: pd.Series, field: str) -> pd.Series:
    values=pd.to_datetime(series,errors="raise")
    if values.isna().any() or any(x.tzinfo is None for x in values):
        raise ValueError(f"{field} must contain non-null timezone-aware timestamps")
    return values


def select_non_overlapping_events(frame: pd.DataFrame, horizon_minutes: int) -> pd.DataFrame:
    """Greedy chronological subset with non-overlapping [event, event+horizon) windows."""
    if isinstance(horizon_minutes,bool) or not isinstance(horizon_minutes,int) or horizon_minutes<=0:
        raise ValueError("horizon_minutes must be a positive integer")
    if frame.empty:
        return frame.copy()
    ordered=frame.sort_values("event_time",kind="stable")
    chosen=[]
    next_available=None
    for idx,row in ordered.iterrows():
        event_time=row["event_time"]
        if next_available is None or event_time>=next_available:
            chosen.append(idx)
            next_available=event_time+pd.Timedelta(minutes=horizon_minutes)
    return ordered.loc[chosen].reset_index(drop=True)


def _series_stats(values: pd.Series) -> dict:
    clean=pd.to_numeric(values,errors="coerce").dropna().astype(float)
    if clean.empty:
        return {"n":0,"mean":None,"median":None,"trimmed_mean_10pct":None,
                "q10":None,"q90":None,"positive_fraction":None}
    q10=float(clean.quantile(.10)); q90=float(clean.quantile(.90))
    trimmed=clean[(clean>=q10)&(clean<=q90)]
    return {
        "n":int(len(clean)),
        "mean":round(float(clean.mean()),4),
        "median":round(float(clean.median()),4),
        "trimmed_mean_10pct":round(float(trimmed.mean()),4) if len(trimmed) else None,
        "q10":round(q10,4),"q90":round(q90,4),
        "positive_fraction":round(float((clean>0).mean()),4),
    }


def _block_label(timestamp: pd.Timestamp) -> str:
    local=timestamp.tz_convert(NY)
    minute=local.hour*60+local.minute
    block=(minute-RTH_START_MIN)//BLOCK_MINUTES
    start=RTH_START_MIN+block*BLOCK_MINUTES
    hour,mins=divmod(start,60)
    return f"{hour:02d}:{mins:02d}"


def _group_summary(frame: pd.DataFrame, family: str, group_field: str,
                   return_field: str, aligned_field: str, available_field: str,
                   shock_times: tuple[pd.Timestamp, ...] = ()) -> list[dict]:
    required={"timeframe_minutes","bucket_end_et","future_bar_start_et",group_field,
              return_field,aligned_field,available_field}
    if not required.issubset(frame.columns):
        raise ValueError(f"{family} input missing fields: {sorted(required-set(frame.columns))}")
    data=frame.copy()
    data["event_time"]=_aware_times(data["bucket_end_et"],"bucket_end_et")
    data["event_id"]=data.get("event_id",data["bucket_end_et"].astype(str)+"|"+data["timeframe_minutes"].astype(str))
    data["future_time"]=_aware_times(data["future_bar_start_et"],"future_bar_start_et")
    data["outcome_available"]=data[available_field].astype(bool)&pd.to_numeric(data[return_field],errors="coerce").notna()
    data["block_30m"]=data["event_time"].map(_block_label)
    def overlaps_shock(row):
        return any(row["event_time"] < shock <= row["future_time"] for shock in shock_times)
    data["shock_overlap"]=data.apply(overlaps_shock,axis=1) if shock_times else False
    rows=[]
    for (tf,horizon,group),subset in data.groupby(["timeframe_minutes","horizon_minutes",group_field],dropna=False,sort=True):
        valid=subset.loc[subset["outcome_available"]].drop_duplicates("event_id").copy()
        independent=select_non_overlapping_events(valid,int(horizon))
        block_counts=valid["block_30m"].value_counts()
        lobo_means=[]
        for block in block_counts.index:
            remaining=valid.loc[valid["block_30m"]!=block,return_field]
            remaining=pd.to_numeric(remaining,errors="coerce").dropna()
            if len(remaining): lobo_means.append(float(remaining.mean()))
        raw_return=_series_stats(valid[return_field])
        nonoverlap_return=_series_stats(independent[return_field])
        raw_aligned=_series_stats(valid[aligned_field])
        nonoverlap_aligned=_series_stats(independent[aligned_field])
        shock_clean=valid.loc[~valid["shock_overlap"]]
        shock_clean_stats=_series_stats(shock_clean[return_field])
        rows.append({
            "family":family,"timeframe_minutes":int(tf),"horizon_minutes":int(horizon),
            "group_field":group_field,"group":str(group),
            "primary_return_field":return_field,"secondary_return_field":aligned_field,
            "events_overlapping_extreme_minute":int(valid["shock_overlap"].sum()),
            "events_after_extreme_window_exclusion":len(shock_clean),
            "primary_mean_excluding_extreme_window":shock_clean_stats["mean"],
            "primary_median_excluding_extreme_window":shock_clean_stats["median"],
            "events_in_source":int(subset["event_id"].nunique()),
            "events_with_outcome":len(valid),
            "independent_nonoverlap_events":len(independent),
            "overlap_reduction_pct":round(100*(1-len(independent)/len(valid)),2) if len(valid) else None,
            "active_30m_blocks":int(len(block_counts)),
            "largest_30m_block_share":round(float(block_counts.max()/len(valid)),4) if len(valid) else None,
            "leave_one_block_out_mean_min":round(min(lobo_means),4) if lobo_means else None,
            "leave_one_block_out_mean_max":round(max(lobo_means),4) if lobo_means else None,
            **{f"primary_{k}":v for k,v in raw_return.items()},
            **{f"nonoverlap_primary_{k}":v for k,v in nonoverlap_return.items()},
            **{f"secondary_{k}":v for k,v in raw_aligned.items()},
            **{f"nonoverlap_secondary_{k}":v for k,v in nonoverlap_aligned.items()},
        })
    return rows


def _impulse_audit(instrument: str) -> dict:
    minute_path=SAMPLE/f"{instrument}_2026-11-09_1m.parquet"
    tick_path=SAMPLE/f"{instrument}Z6_2026-11-09_ticks.parquet"
    bars=pd.read_parquet(minute_path)
    ticks=pd.read_parquet(tick_path)
    bars=bars.copy()
    bars["ts"]=pd.to_datetime(bars["ts"],utc=True,errors="raise")
    bars=bars.sort_values("ts").reset_index(drop=True)
    bars["close_return_points"]=pd.to_numeric(bars["close"],errors="raise").diff()
    median_return=float(bars["close_return_points"].dropna().median())
    mad=float((bars["close_return_points"].dropna()-median_return).abs().median())
    scale=1.4826*mad
    if scale<=0: raise ValueError(f"{instrument} robust return scale is zero")
    bars["robust_z"]=(bars["close_return_points"]-median_return).abs()/scale
    extreme=bars.loc[bars["robust_z"]>=8].copy()

    ticks=ticks.copy()
    ticks["ts"]=pd.to_datetime(ticks["ts"],utc=True,errors="raise")
    ticks=ticks.sort_values("ts")
    ticks["minute_ts"]=ticks["ts"].dt.floor("min")
    grouped=ticks.groupby("minute_ts",sort=True).agg(
        tick_open=("price","first"),tick_high=("price","max"),tick_low=("price","min"),
        tick_close=("price","last"),tick_volume=("volume","sum"),tick_records=("price","size")
    ).reset_index()
    check=extreme.merge(grouped,left_on="ts",right_on="minute_ts",how="left",validate="one_to_one")
    checks=[]
    for row in check.itertuples(index=False):
        matched=all(pd.notna(getattr(row,k)) for k in ("tick_open","tick_high","tick_low","tick_close","tick_volume"))
        reconciled=bool(matched and
            abs(float(row.open)-float(row.tick_open))<1e-9 and
            abs(float(row.high)-float(row.tick_high))<1e-9 and
            abs(float(row.low)-float(row.tick_low))<1e-9 and
            abs(float(row.close)-float(row.tick_close))<1e-9 and
            int(row.volume)==int(row.tick_volume))
        checks.append({
            "timestamp_et":row.ts.tz_convert(NY).isoformat(),
            "close_return_points":round(float(row.close_return_points),4),
            "robust_z":round(float(row.robust_z),2),
            "bar_range_points":round(float(row.high-row.low),4),
            "minute_volume":int(row.volume),
            "median_minute_volume":round(float(bars.volume.median()),2),
            "volume_multiple_vs_day_median":round(float(row.volume/bars.volume.median()),2) if bars.volume.median() else None,
            "tick_records":int(row.tick_records) if pd.notna(row.tick_records) else 0,
            "tick_ohlcv_reconciled":reconciled,
            "timestamp_utc":row.ts.isoformat(),
        })
    return {
        "instrument":instrument,"minute_bars":len(bars),"tick_records":len(ticks),
        "median_close_return_points":round(median_return,4),
        "mad_close_return_points":round(mad,4),
        "robust_scale_points":round(scale,4),
        "robust_outlier_threshold_z":8,
        "extreme_minute_bars":checks,
        "all_extreme_bars_reconciled_to_ticks":all(x["tick_ohlcv_reconciled"] for x in checks),
    }


def run_audit() -> dict:
    for path in (EFFORT,CROSS):
        if not path.is_file(): raise FileNotFoundError(path)
    effort=pd.read_csv(EFFORT)
    cross=pd.read_csv(CROSS)
    impulse={sym:_impulse_audit(sym) for sym in ("NQ","ES")}
    shock_times=tuple(sorted({pd.Timestamp(x["timestamp_utc"])
        for detail in impulse.values() for x in detail["extreme_minute_bars"]}))
    rows=[]
    rows.extend(_group_summary(effort,"NQ_executed_orderflow","outcome_group",
        "return_in_delta_direction_points","return_in_price_direction_points","future_bar_available",shock_times))
    rows.extend(_group_summary(cross,"ES_NQ_confluence","delta_alignment",
        "nq_forward_points","nq_return_in_delta_direction_points","future_bars_available",shock_times))
    rows.extend(_group_summary(cross,"ES_NQ_confluence","rejection_confluence",
        "nq_forward_points","nq_return_in_delta_direction_points","future_bars_available",shock_times))
    source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (EFFORT,CROSS)}
    return {
        "status":"one_day_dependence_and_data_impulse_audit_descriptive_only",
        "date":"2026-11-09","timezone":NY,
        "source_sha256":source_hashes,
        "dependence_method":"Within each timeframe, outcome horizon and event category, select chronologically the first available event and then the next event whose event timestamp is at least one full outcome horizon after the prior selected event. This reduces overlapping forward windows; it does not make the remaining events statistically independent.",
        "cluster_method":"Descriptive 30-minute blocks anchored at 09:30 ET; leave-one-block-out sensitivity is reported for primary-return means. No p-values or confidence claims are calculated from this single session.",
        "primary_outcome_definitions":{
            "NQ_executed_orderflow":"NQ forward return expressed in the direction of the event candle's executed delta.",
            "ES_NQ_confluence":"Raw NQ forward close-to-close return in points.",
            "secondary_outcome":"NQ return expressed in the direction of the event candle's price movement (NQ-only) or NQ delta (cross-market)."
        },
        "extreme_minute_timestamps_utc":list(x.isoformat() for x in shock_times),
        "shock_sensitivity":"For each event, flag whether a robust extreme minute occurs after the event timestamp and at/before the future minute bar timestamp. Report primary outcome metrics with those affected windows excluded; this is a sensitivity check, not a claim that the market move is erroneous.",
        "rows":rows,"impulse_audit":impulse,
        "limitations":["one trading day and one dated contract per instrument",
            "event groups and 3m/5m observations can overlap across categories and timeframes",
            "non-overlap thinning is a dependence diagnostic, not a holdout or independent sample",
            "30-minute block sensitivity is descriptive; a single session cannot support reliable cluster inference",
            "forward closes are not executable fills and exclude spread, latency, queue, fees and slippage",
            "executed bid/ask volume is not resting depth or proof of passive absorption",
            "no strategy rule, signal, entry, exit or P&L is generated"],
    }


def write_outputs(report: dict) -> None:
    OUT_JSON.write_text(json.dumps(report,indent=2),encoding="utf-8")
    pd.DataFrame(report["rows"]).to_csv(OUT_CSV,index=False)
    lines=["# Fabio one-day event dependence and impulse audit","",
        "Date: 2026-11-29 | Sample date: 2026-11-09 | Timezone: America/New_York","",
        "Descriptive methodology audit only. No strategy rule, signal, entry, exit, P&L or profitability claim.","",
        "## Dependence-aware event summaries","",
        "Raw outcomes are compared with a greedy chronological subset whose forward windows do not overlap within each timeframe/horizon/category. This reduces repeated counting but does not create a statistically independent sample.","",
        "| Family | TF | Horizon | Group | Raw n | Non-overlap n | Reduction | Shock-overlap n | n without shock | Median primary | Non-overlap median | Mean primary | Trimmed mean | Mean without shock | LOBO mean range |",
        "|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for x in report["rows"]:
        lobo=(f"{x['leave_one_block_out_mean_min']} to {x['leave_one_block_out_mean_max']}"
              if x["leave_one_block_out_mean_min"] is not None else "n/a")
        lines.append(f"| {x['family']} | {x['timeframe_minutes']}m | {x['horizon_minutes']}m | {x['group']} | {x['events_with_outcome']} | {x['independent_nonoverlap_events']} | {x['overlap_reduction_pct']}% | {x['events_overlapping_extreme_minute']} | {x['events_after_extreme_window_exclusion']} | {x['primary_median']} | {x['nonoverlap_primary_median']} | {x['primary_mean']} | {x['primary_trimmed_mean_10pct']} | {x['primary_mean_excluding_extreme_window']} | {lobo} |")
    lines.extend(["","## High-volatility minute audit","",
        "Extreme minute bars are identified with a robust z-score of at least 8, using the session's median close-to-close return and median absolute deviation. Every flagged minute is compared against the original tick prints for exact OHLCV reconciliation.","",
        "| Instrument | Timestamp ET | Close return (pts) | Robust z | Range (pts) | Volume / day median | Tick records | Tick OHLCV match |",
        "|---|---|---:|---:|---:|---:|---:|---|"])
    for sym,detail in report["impulse_audit"].items():
        for x in detail["extreme_minute_bars"]:
            lines.append(f"| {sym} | {x['timestamp_et']} | {x['close_return_points']} | {x['robust_z']} | {x['bar_range_points']} | {x['volume_multiple_vs_day_median']}x | {x['tick_records']} | {x['tick_ohlcv_reconciled']} |")
    lines.extend(["","## Interpretation","",
        "- NQ executed-orderflow primary returns are delta-direction aligned; ES/NQ confluence primary returns are raw NQ points. Do not compare these columns as if they were the same unit/sign convention.",
        "- Event windows that contain a robust extreme minute are separately excluded as a sensitivity check. The 14:38 ET NQ/ES impulse reconciles exactly to tick-level OHLCV; it is not deleted from the original sample.",
        "- The event study's means can be dominated by a small number of high-volatility intervals; inspect medians, trimmed means, shock-excluded means and leave-one-block-out ranges alongside means.",
        "- A reduced non-overlap subset is a sensitivity check only. The original 3m and 5m bars still describe the same underlying session and are not independent replications.",
        "- Tick-level OHLCV reconciliation supports that flagged minute bars faithfully aggregate the supplied tick file; it does not authenticate the vendor feed or prove exchange-time ordering.",
        "- One session cannot establish that order-flow features predict price or that the effect generalizes to other days/regimes.",
        "- No filter is promoted. No strategy parameters or frozen ledgers are changed.","",
        "## Next gate","",
        "Repeat the identical frozen methodology on several independent weeks of dated NQ/ES trade prints, and collect BBO/MBP if quote response is to be evaluated. Do not pool continuous ratio-adjusted OHLCV as if it were executed order flow. No data purchase or subscription is authorized by this code."])
    OUT_MD.write_text("\n".join(lines)+"\n",encoding="utf-8")


def main():
    report=run_audit();write_outputs(report)
    print(json.dumps({"status":report["status"],"dependence_rows":len(report["rows"]),
        "impulse_audit":report["impulse_audit"],
        "outputs":[str(p.relative_to(ROOT)) for p in (OUT_JSON,OUT_CSV,OUT_MD)]},indent=2))


if __name__=="__main__":main()
