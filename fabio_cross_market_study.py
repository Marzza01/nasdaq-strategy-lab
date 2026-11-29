"""One-day ES/NQ cross-market order-flow confluence study.

Descriptive research only: this does not generate entries, P&L, or a trading rule.
"""
from __future__ import annotations

from datetime import time
import json
from pathlib import Path

import pandas as pd

from fabio_orderflow_features import build_orderflow_candles, validate_ticks

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "data" / "sample" / "es-nq-tick-sample-2026-11-09"
DERIVED = ROOT / "data" / "derived" / "fabio_orderflow"
REPORTS = ROOT / "reports"
HORIZONS = (1, 3, 5, 10, 15)
TIMEFRAMES = (3, 5)
RTH_START = time(9, 30)
RTH_END = time(16, 0)
NY = "America/New_York"


def _direction(value: int) -> int:
    value = int(value)
    if value not in (-1, 0, 1):
        raise ValueError("direction must be -1, 0 or +1")
    return value


def cross_market_delta_group(nq_direction: int, es_direction: int) -> str:
    nq = _direction(nq_direction)
    es = _direction(es_direction)
    if nq == 0 or es == 0:
        return "neutral"
    return "same_direction" if nq == es else "opposed"


def cross_market_rejection_group(nq_rejected: bool, es_rejected: bool) -> str:
    if nq_rejected and es_rejected:
        return "both_rejected"
    if nq_rejected:
        return "nq_only_rejected"
    if es_rejected:
        return "es_only_rejected"
    return "neither_rejected"


def _prepare_candles(frame: pd.DataFrame, instrument: str) -> pd.DataFrame:
    required = {
        "bucket_end_et", "timeframe_minutes", "complete_minute_coverage", "close",
        "delta", "delta_direction", "price_direction", "aggression_progress_alignment",
        "aggression_rejected", "aggression_without_progress",
    }
    if not required.issubset(frame.columns):
        raise ValueError(f"{instrument} candles missing fields: {sorted(required - set(frame.columns))}")
    out = frame.copy()
    ends = pd.to_datetime(out["bucket_end_et"], errors="raise")
    if ends.isna().any() or any(ts.tzinfo is None for ts in ends):
        raise ValueError(f"{instrument} bucket_end_et must be timezone-aware")
    out["bucket_end_utc"] = ends.dt.tz_convert("UTC")
    if out["bucket_end_utc"].duplicated().any():
        raise ValueError(f"{instrument} duplicate bucket end")
    if not out["timeframe_minutes"].isin(TIMEFRAMES).all():
        raise ValueError(f"{instrument} unsupported timeframe")
    for field in ("delta_direction", "price_direction"):
        out[field] = out[field].map(_direction)
    out["instrument"] = instrument
    return out


def _minute_close_map(frame: pd.DataFrame, instrument: str) -> dict[pd.Timestamp, float]:
    required = {"ts", "close"}
    if not required.issubset(frame.columns):
        raise ValueError(f"{instrument} minute bars missing fields: {sorted(required - set(frame.columns))}")
    out = frame.copy()
    out["ts"] = pd.to_datetime(out["ts"], utc=True, errors="raise")
    if out["ts"].isna().any() or out["ts"].duplicated().any():
        raise ValueError(f"{instrument} minute bars have null or duplicate timestamps")
    out["close"] = pd.to_numeric(out["close"], errors="raise")
    if out["close"].isna().any():
        raise ValueError(f"{instrument} minute bars have invalid closes")
    return {ts: float(close) for ts, close in zip(out["ts"], out["close"], strict=True)}


def build_cross_market_study(
    nq_candles: pd.DataFrame,
    es_candles: pd.DataFrame,
    nq_minutes: pd.DataFrame,
    es_minutes: pd.DataFrame,
    horizons: tuple[int, ...] = HORIZONS,
) -> pd.DataFrame:
    if not horizons or any(isinstance(h, bool) or not isinstance(h, int) or h <= 0 for h in horizons):
        raise ValueError("horizons must be positive integer minutes")
    nq = _prepare_candles(nq_candles, "NQ")
    es = _prepare_candles(es_candles, "ES")
    nq = nq.loc[nq["complete_minute_coverage"].astype(bool)].copy()
    es = es.loc[es["complete_minute_coverage"].astype(bool)].copy()
    nq_map = _minute_close_map(nq_minutes, "NQ")
    es_map = _minute_close_map(es_minutes, "ES")
    joined = nq.merge(
        es,
        on=["bucket_end_utc", "timeframe_minutes"],
        how="inner",
        suffixes=("_nq", "_es"),
        validate="one_to_one",
    )
    rows = []
    for event_number, candle in enumerate(joined.itertuples(index=False), start=1):
        available = candle.bucket_end_utc
        local_available = available.tz_convert(NY)
        if not (RTH_START <= local_available.time().replace(tzinfo=None) <= RTH_END):
            continue
        delta_group = cross_market_delta_group(candle.delta_direction_nq, candle.delta_direction_es)
        rejection_group = cross_market_rejection_group(
            bool(candle.aggression_rejected_nq), bool(candle.aggression_rejected_es)
        )
        nq_price_dir = int(candle.price_direction_nq)
        es_price_dir = int(candle.price_direction_es)
        price_group = cross_market_delta_group(nq_price_dir, es_price_dir)
        for horizon in horizons:
            future_start = available + pd.Timedelta(minutes=horizon - 1)
            future_local = future_start.tz_convert(NY)
            missing_reason = None
            nq_close = None
            es_close = None
            if not (RTH_START <= future_local.time().replace(tzinfo=None) < RTH_END):
                missing_reason = "outside_rth"
            else:
                nq_close = nq_map.get(future_start)
                es_close = es_map.get(future_start)
                if nq_close is None or es_close is None:
                    missing_reason = "missing_future_minute"
                    nq_close = None
                    es_close = None
            nq_forward = nq_close - float(candle.close_nq) if nq_close is not None else None
            es_forward = es_close - float(candle.close_es) if es_close is not None else None
            nq_delta_aligned = (
                int(candle.delta_direction_nq) * nq_forward
                if nq_forward is not None and int(candle.delta_direction_nq) != 0 else None
            )
            es_delta_aligned = (
                int(candle.delta_direction_es) * es_forward
                if es_forward is not None and int(candle.delta_direction_es) != 0 else None
            )
            rows.append({
                "event_id": f"{local_available.date()}|{candle.timeframe_minutes}m|{event_number}",
                "date": str(local_available.date()),
                "instrument": "NQZ6+ESZ6",
                "timeframe_minutes": int(candle.timeframe_minutes),
                "bucket_end_et": local_available.isoformat(),
                "future_bar_start_et": future_local.isoformat(),
                "horizon_minutes": horizon,
                "delta_alignment": delta_group,
                "price_direction_alignment": price_group,
                "rejection_confluence": rejection_group,
                "nq_delta": int(candle.delta_nq),
                "es_delta": int(candle.delta_es),
                "nq_delta_direction": int(candle.delta_direction_nq),
                "es_delta_direction": int(candle.delta_direction_es),
                "nq_price_direction": nq_price_dir,
                "es_price_direction": es_price_dir,
                "nq_aggression_rejected": bool(candle.aggression_rejected_nq),
                "es_aggression_rejected": bool(candle.aggression_rejected_es),
                "nq_close_at_event": float(candle.close_nq),
                "es_close_at_event": float(candle.close_es),
                "nq_future_close": nq_close,
                "es_future_close": es_close,
                "nq_forward_points": nq_forward,
                "es_forward_points": es_forward,
                "nq_return_in_delta_direction_points": nq_delta_aligned,
                "es_return_in_delta_direction_points": es_delta_aligned,
                "future_bars_available": missing_reason is None,
                "missing_reason": missing_reason,
            })
    return pd.DataFrame(rows)


def summarize_cross_market(study: pd.DataFrame, group_field: str) -> pd.DataFrame:
    if group_field not in {"delta_alignment", "price_direction_alignment", "rejection_confluence"}:
        raise ValueError("unsupported summary group")
    required = {"timeframe_minutes", "horizon_minutes", "event_id", group_field,
                "future_bars_available", "nq_forward_points", "nq_return_in_delta_direction_points"}
    if not required.issubset(study.columns):
        raise ValueError(f"study missing fields: {sorted(required - set(study.columns))}")
    rows = []
    for (tf, horizon, group), subset in study.groupby(
        ["timeframe_minutes", "horizon_minutes", group_field], dropna=False, sort=True
    ):
        available = subset.loc[subset["future_bars_available"].astype(bool)]
        nq_returns = available["nq_forward_points"].dropna()
        aligned = available["nq_return_in_delta_direction_points"].dropna()
        rows.append({
            "timeframe_minutes": int(tf),
            "horizon_minutes": int(horizon),
            "group": str(group),
            "events": int(subset["event_id"].nunique()),
            "available_outcomes": int(len(available)),
            "mean_nq_forward_points": round(float(nq_returns.mean()), 4) if len(nq_returns) else None,
            "median_nq_forward_points": round(float(nq_returns.median()), 4) if len(nq_returns) else None,
            "mean_nq_return_in_delta_direction_points": round(float(aligned.mean()), 4) if len(aligned) else None,
            "positive_nq_delta_aligned_fraction": round(float((aligned > 0).mean()), 4) if len(aligned) else None,
        })
    return pd.DataFrame(rows)


def main() -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    DERIVED.mkdir(parents=True, exist_ok=True)
    source_validation = {}
    candles = {}
    minute_bars = {}
    for instrument in ("NQ", "ES"):
        tick_path = SAMPLE / f"{instrument}Z6_2026-11-09_ticks.parquet"
        minute_path = SAMPLE / f"{instrument}_2026-11-09_1m.parquet"
        ticks = pd.read_parquet(tick_path)
        source_validation[instrument] = validate_ticks(ticks)
        minute_bars[instrument] = pd.read_parquet(minute_path)
        for timeframe in TIMEFRAMES:
            result = build_orderflow_candles(ticks, timeframe)
            candles[(instrument, timeframe)] = result
            result.to_parquet(
                DERIVED / f"{instrument}Z6_2026-11-09_{timeframe}m_orderflow.parquet",
                index=False,
            )
    event_frames = []
    for timeframe in TIMEFRAMES:
        event_frames.append(build_cross_market_study(
            candles[("NQ", timeframe)], candles[("ES", timeframe)],
            minute_bars["NQ"], minute_bars["ES"],
        ))
    events = pd.concat(event_frames, ignore_index=True)
    outputs = {}
    summaries = {}
    for group in ("delta_alignment", "price_direction_alignment", "rejection_confluence"):
        summary = summarize_cross_market(events, group)
        summaries[group] = summary
        path = REPORTS / f"fabio_cross_market_{group}_summary_2026-11-09.csv"
        summary.to_csv(path, index=False)
        outputs[group] = path.name
    events_path = REPORTS / "fabio_cross_market_events_2026-11-09.csv"
    events.to_csv(events_path, index=False)
    counts = {}
    for tf in TIMEFRAMES:
        subset = events.loc[(events.timeframe_minutes == tf) & (events.horizon_minutes == HORIZONS[0])]
        counts[str(tf)] = {
            "common_complete_events": int(subset.event_id.nunique()),
            "delta_alignment": {str(k): int(v) for k, v in subset.delta_alignment.value_counts().items()},
            "rejection_confluence": {str(k): int(v) for k, v in subset.rejection_confluence.value_counts().items()},
        }
    report = {
        "status": "one_day_descriptive_cross_market_study_not_backtest",
        "date": "2026-11-09",
        "contracts": ["NQZ6", "ESZ6"],
        "source_validation": source_validation,
        "complete_common_event_counts": counts,
        "horizons_minutes": list(HORIZONS),
        "outputs": {"events": events_path.name, "summaries": outputs},
        "limitations": [
            "Only one trading day and one dated contract per market; no statistical or profitability conclusion.",
            "Events and forward horizons overlap and are not independent.",
            "Future minute closes are not executable fills; no spread, latency, queue, commissions or slippage simulation.",
            "Executed bid/ask volume is not resting depth or proof of passive absorption.",
            "The study tests descriptive ES/NQ confluence, not Fabio's proprietary NASDAQ Effort indicator.",
        ],
    }
    (REPORTS / "fabio_cross_market_study_2026-11-09.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    lines = [
        "# Fabio ES/NQ cross-market effort study - 2026-11-09", "",
        "Descriptive one-day research only. No entries, P&L, or strategy selection.", "",
        "| TF | Common events | Same delta | Opposed delta | Neutral | Both rejected | NQ-only rejected | ES-only rejected | Neither rejected |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for tf in TIMEFRAMES:
        item = counts[str(tf)]
        d = item["delta_alignment"]
        r = item["rejection_confluence"]
        lines.append(
            f"| {tf}m | {item['common_complete_events']} | {d.get('same_direction',0)} | "
            f"{d.get('opposed',0)} | {d.get('neutral',0)} | {r.get('both_rejected',0)} | "
            f"{r.get('nq_only_rejected',0)} | {r.get('es_only_rejected',0)} | {r.get('neither_rejected',0)} |"
        )
    lines += [
        "", "## NQ forward return in NQ delta direction", "",
        "Points are close-to-close diagnostics, not executable fills. Outcomes are not independent.", "",
        "| TF | Horizon | Delta relation | Events | Mean aligned points | Positive fraction |",
        "|---:|---:|---|---:|---:|---:|",
    ]
    delta_summary = summaries["delta_alignment"]
    for tf in TIMEFRAMES:
        for horizon in (1, 5, 15):
            for relation in ("same_direction", "opposed"):
                match = delta_summary.loc[
                    (delta_summary.timeframe_minutes == tf) &
                    (delta_summary.horizon_minutes == horizon) &
                    (delta_summary.group == relation)
                ]
                if not match.empty:
                    row = match.iloc[0]
                    lines.append(
                        f"| {tf}m | {horizon}m | {relation} | {int(row.events)} | "
                        f"{row.mean_nq_return_in_delta_direction_points} | {row.positive_nq_delta_aligned_fraction} |"
                    )
    lines += ["", "## Both markets reject aggression", "",
              "Small event counts; included to show the sample size rather than promote a filter.", "",
              "| TF | Horizon | Events | Mean NQ aligned points | Positive fraction |",
              "|---:|---:|---:|---:|---:|"]
    rejection_summary = summaries["rejection_confluence"]
    for tf in TIMEFRAMES:
        for horizon in (1, 5, 15):
            match = rejection_summary.loc[
                (rejection_summary.timeframe_minutes == tf) &
                (rejection_summary.horizon_minutes == horizon) &
                (rejection_summary.group == "both_rejected")
            ]
            if not match.empty:
                row = match.iloc[0]
                lines.append(
                    f"| {tf}m | {horizon}m | {int(row.events)} | "
                    f"{row.mean_nq_return_in_delta_direction_points} | {row.positive_nq_delta_aligned_fraction} |"
                )
    lines += ["", "## Interpretation limits", ""]
    lines.extend(f"- {item}" for item in report["limitations"])
    lines += ["", "The next valid step is to obtain more multi-day dated-contract trade data and quote data before assessing whether cross-market agreement adds predictive information.", ""]
    (ROOT / "FABIO_CROSS_MARKET_STUDY_2026-11-29.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print("EVENT_ROWS", len(events))


if __name__ == "__main__":
    main()
