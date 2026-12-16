"""Exploratory, causal NQ/ES swing-break SMT audit; no directional rule or P&L.

The source confirms SMT is fractal and that NQ is the traded index with ES as
confirmation, but does not mechanically define pivot strength or the exact
bullish/bearish mapping. This script therefore records neutral one-sided swing
breaks at several predeclared pivot widths and never turns them into trades.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
import json
from pathlib import Path
from math import isfinite
from zoneinfo import ZoneInfo

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "derived" / "fede_full_session"
OUT = ROOT / "reports" / "fede_smt_pivot_audit_132.json"
NY = ZoneInfo("America/New_York")
TIMEFRAMES = (1, 5, 15)
PIVOT_WIDTHS = (2, 3, 5)
WINDOWS = {
    "asia_0800_0930": (8 * 60, 9 * 60 + 30),
    "ny_am_0930_1100": (9 * 60 + 30, 11 * 60),
}


@dataclass(frozen=True)
class Pivot:
    index: int
    timestamp: datetime
    available_at: datetime
    price: float


def _aware_utc(value: datetime, label: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None:
        raise ValueError(f"{label} must be timezone-aware")
    return value.astimezone(ZoneInfo("UTC"))


def strategy_window(available_at: datetime) -> str | None:
    local = _aware_utc(available_at, "available_at").astimezone(NY)
    minute = local.hour * 60 + local.minute
    for name, (start, end) in WINDOWS.items():
        if start <= minute < end:
            return name
    return None


def _validate_aligned_segment(
    nq_bars: list[dict], es_bars: list[dict], interval_minutes: int
) -> None:
    if interval_minutes <= 0:
        raise ValueError("interval_minutes must be positive")
    if len(nq_bars) != len(es_bars):
        raise ValueError("unaligned markets: different bar counts")
    interval = timedelta(minutes=interval_minutes)
    previous = None
    for index, (nq, es) in enumerate(zip(nq_bars, es_bars)):
        nt = _aware_utc(nq["t"], f"NQ bar {index} timestamp")
        et = _aware_utc(es["t"], f"ES bar {index} timestamp")
        if nt != et:
            raise ValueError(f"unaligned markets at bar {index}")
        if previous is not None and nt - previous != interval:
            raise ValueError(f"non-contiguous segment at bar {index}; split gaps before scanning")
        for symbol, bar in (("NQ", nq), ("ES", es)):
            if not all(isfinite(float(bar[k])) for k in ("o", "h", "l", "c")):
                raise ValueError(f"{symbol} non-finite OHLC at bar {index}")
            if not (float(bar["l"]) <= float(bar["o"]) <= float(bar["h"])):
                raise ValueError(f"{symbol} invalid OHLC at bar {index}")
            if not (float(bar["l"]) <= float(bar["c"]) <= float(bar["h"])):
                raise ValueError(f"{symbol} invalid close at bar {index}")
        previous = nt


def _confirmed_pivots(
    bars: list[dict], interval_minutes: int, left: int, right: int
) -> tuple[list[Pivot], list[Pivot]]:
    """Strict unique pivots. A pivot is released only after the right bars close."""
    if left < 1 or right < 1:
        raise ValueError("left and right pivot widths must be >= 1")
    interval = timedelta(minutes=interval_minutes)
    lows: list[Pivot] = []
    highs: list[Pivot] = []
    for index in range(left, len(bars) - right):
        previous = bars[index - left:index]
        following = bars[index + 1:index + right + 1]
        low = float(bars[index]["l"])
        high = float(bars[index]["h"])
        if all(low < float(bar["l"]) for bar in previous + following):
            confirm_bar = bars[index + right]
            lows.append(Pivot(
                index=index,
                timestamp=_aware_utc(bars[index]["t"], "pivot timestamp"),
                available_at=_aware_utc(confirm_bar["t"], "confirmation timestamp") + interval,
                price=low,
            ))
        if all(high > float(bar["h"]) for bar in previous + following):
            confirm_bar = bars[index + right]
            highs.append(Pivot(
                index=index,
                timestamp=_aware_utc(bars[index]["t"], "pivot timestamp"),
                available_at=_aware_utc(confirm_bar["t"], "confirmation timestamp") + interval,
                price=high,
            ))
    return lows, highs


def scan_aligned_segment(
    nq_bars: list[dict],
    es_bars: list[dict],
    interval_minutes: int,
    left: int,
    right: int,
    trading_date: str,
) -> dict:
    """Find one-sided breaks of each market's last confirmed swing.

    No long/short mapping is applied. Current-bar wick breaches are recorded;
    bar-close availability is used because OHLC does not reveal intrabar order.
    """
    _validate_aligned_segment(nq_bars, es_bars, interval_minutes)
    nq_lows, nq_highs = _confirmed_pivots(nq_bars, interval_minutes, left, right)
    es_lows, es_highs = _confirmed_pivots(es_bars, interval_minutes, left, right)

    pivot_sets = {
        ("low", "nq"): nq_lows, ("high", "nq"): nq_highs,
        ("low", "es"): es_lows, ("high", "es"): es_highs,
    }
    pointers = {key: 0 for key in pivot_sets}
    latest: dict[tuple[str, str], Pivot | None] = {key: None for key in pivot_sets}
    emitted: set[tuple] = set()
    events: list[dict] = []
    counts = Counter()
    interval = timedelta(minutes=interval_minutes)

    for index, (nq, es) in enumerate(zip(nq_bars, es_bars)):
        current_start = _aware_utc(nq["t"], "bar timestamp")
        current_end = current_start + interval

        # A pivot confirmed at the previous bar's close is available now.
        for key, pivots in pivot_sets.items():
            pointer = pointers[key]
            while pointer < len(pivots) and pivots[pointer].available_at <= current_start:
                latest[key] = pivots[pointer]
                pointer += 1
            pointers[key] = pointer

        nq_low_ref, es_low_ref = latest[("low", "nq")], latest[("low", "es")]
        nq_high_ref, es_high_ref = latest[("high", "nq")], latest[("high", "es")]

        # Compare a side only when both markets have a confirmed reference
        # pivot for that side. The opposite side need not be available.
        low_comparable = nq_low_ref is not None and es_low_ref is not None
        high_comparable = nq_high_ref is not None and es_high_ref is not None
        nq_low = low_comparable and float(nq["l"]) < nq_low_ref.price
        es_low = low_comparable and float(es["l"]) < es_low_ref.price
        nq_high = high_comparable and float(nq["h"]) > nq_high_ref.price
        es_high = high_comparable and float(es["h"]) > es_high_ref.price

        # OHLC cannot resolve a two-sided or cross-side sweep's intrabar sequence.
        if (nq_low and nq_high) or (es_low and es_high):
            counts["ambiguous_two_sided_bars"] += 1
            continue
        if (nq_low or es_low) and (nq_high or es_high):
            counts["ambiguous_cross_side_bars"] += 1
            continue

        if nq_low and es_low:
            counts["synchronous_low_breaks"] += 1
            continue
        if nq_high and es_high:
            counts["synchronous_high_breaks"] += 1
            continue

        if nq_low != es_low:
            side = "low"
            swept_market = "NQ" if nq_low else "ES"
            nq_ref, es_ref = nq_low_ref, es_low_ref
            nq_extreme, es_extreme = float(nq["l"]), float(es["l"])
            nq_close_beyond = float(nq["c"]) < nq_ref.price
            es_close_beyond = float(es["c"]) < es_ref.price
        elif nq_high != es_high:
            side = "high"
            swept_market = "NQ" if nq_high else "ES"
            nq_ref, es_ref = nq_high_ref, es_high_ref
            nq_extreme, es_extreme = float(nq["h"]), float(es["h"])
            nq_close_beyond = float(nq["c"]) > nq_ref.price
            es_close_beyond = float(es["c"]) > es_ref.price
        else:
            continue

        key = (side, swept_market, nq_ref.index, es_ref.index)
        if key in emitted:
            continue
        emitted.add(key)
        age_nq = (current_start - nq_ref.timestamp).total_seconds() / 60
        age_es = (current_start - es_ref.timestamp).total_seconds() / 60
        pivot_gap = abs((nq_ref.timestamp - es_ref.timestamp).total_seconds()) / 60
        events.append({
            "trading_date": trading_date,
            "timeframe_minutes": interval_minutes,
            "pivot_left_bars": left,
            "pivot_right_bars": right,
            "bar_start_utc": current_start.isoformat(),
            "available_at_utc": current_end.isoformat(),
            "window": strategy_window(current_end),
            "pattern": f"{swept_market}_only_{side}_swing_break",
            "swept_market": swept_market,
            "pivot_side": side,
            "directional_mapping": "unresolved_not_assigned",
            "nq_reference_pivot_utc": nq_ref.timestamp.isoformat(),
            "es_reference_pivot_utc": es_ref.timestamp.isoformat(),
            "nq_reference_price": nq_ref.price,
            "es_reference_price": es_ref.price,
            "nq_reference_age_minutes": age_nq,
            "es_reference_age_minutes": age_es,
            "reference_pivot_time_gap_minutes": pivot_gap,
            "nq_current_extreme": nq_extreme,
            "es_current_extreme": es_extreme,
            "nq_close_beyond_reference": bool(nq_close_beyond),
            "es_close_beyond_reference": bool(es_close_beyond),
            "bar_close_required_for_availability": True,
            "objective_expiry": "not_evaluated_no_manual_target_label",
        })

    return {
        "events": events,
        "counts": dict(counts),
        "confirmed_pivots": {
            "nq_lows": len(nq_lows), "nq_highs": len(nq_highs),
            "es_lows": len(es_lows), "es_highs": len(es_highs),
        },
    }


def _split_contiguous(frame: pd.DataFrame, interval_minutes: int) -> list[pd.DataFrame]:
    segments = []
    delta = pd.Timedelta(minutes=interval_minutes)
    for _, group in frame.groupby("trading_date", sort=True):
        group = group.sort_values("timestamp_utc").reset_index(drop=True)
        if group.empty:
            continue
        starts = [0]
        for index in range(1, len(group)):
            if group.loc[index, "timestamp_utc"] - group.loc[index - 1, "timestamp_utc"] != delta:
                starts.append(index)
        starts.append(len(group))
        for start, end in zip(starts, starts[1:]):
            segment = group.iloc[start:end].reset_index(drop=True)
            if len(segment):
                segments.append(segment)
    return segments


def load_aligned_timeframe(timeframe: int) -> tuple[pd.DataFrame, dict]:
    if timeframe not in TIMEFRAMES:
        raise ValueError(f"unsupported timeframe: {timeframe}")
    if timeframe == 1:
        path = DATA / "NQ_ES_1m_common.parquet"
        frame = pd.read_parquet(path)
        frame["timestamp_utc"] = pd.to_datetime(frame["timestamp_utc"], utc=True)
        frame = frame.sort_values(["trading_date", "timestamp_utc"]).reset_index(drop=True)
        audit = {
            "source": str(path.relative_to(ROOT)),
            "rows": len(frame),
            "common_timestamp_join_prebuilt": True,
            "incomplete_rows_excluded": 0,
        }
        return frame, audit

    nq_path = DATA / f"NQ_{timeframe}m.parquet"
    es_path = DATA / f"ES_{timeframe}m.parquet"
    nq = pd.read_parquet(nq_path)
    es = pd.read_parquet(es_path)
    nq_total, es_total = len(nq), len(es)
    nq_incomplete = int((~nq["complete"].astype(bool)).sum())
    es_incomplete = int((~es["complete"].astype(bool)).sum())
    nq = nq.loc[nq["complete"].astype(bool)].copy()
    es = es.loc[es["complete"].astype(bool)].copy()
    nq["timestamp_utc"] = pd.to_datetime(nq["timestamp"], utc=True)
    es["timestamp_utc"] = pd.to_datetime(es["timestamp"], utc=True)
    n = nq[["timestamp_utc", "trading_date", "open", "high", "low", "close"]].rename(
        columns={c: f"nq_{c}" for c in ("open", "high", "low", "close")}
    )
    e = es[["timestamp_utc", "trading_date", "open", "high", "low", "close"]].rename(
        columns={c: f"es_{c}" for c in ("open", "high", "low", "close")}
    )
    frame = n.merge(e, on=["timestamp_utc", "trading_date"], how="inner", validate="one_to_one")
    frame = frame.sort_values(["trading_date", "timestamp_utc"]).reset_index(drop=True)
    audit = {
        "nq_source": str(nq_path.relative_to(ROOT)),
        "es_source": str(es_path.relative_to(ROOT)),
        "nq_rows_total": nq_total,
        "es_rows_total": es_total,
        "nq_incomplete_rows_excluded": nq_incomplete,
        "es_incomplete_rows_excluded": es_incomplete,
        "nq_complete_rows": len(nq),
        "es_complete_rows": len(es),
        "common_complete_rows": len(frame),
        "complete_timestamp_mismatches_dropped": min(len(nq), len(es)) - len(frame),
        "common_timestamp_join_prebuilt": False,
    }
    return frame, audit


def _bars_for_segment(segment: pd.DataFrame, timeframe: int, symbol: str) -> list[dict]:
    result = []
    for row in segment.itertuples(index=False):
        result.append({
            "t": row.timestamp_utc.to_pydatetime(),
            "o": float(getattr(row, f"{symbol}_open")),
            "h": float(getattr(row, f"{symbol}_high")),
            "l": float(getattr(row, f"{symbol}_low")),
            "c": float(getattr(row, f"{symbol}_close")),
        })
    return result


def _gap_bucket(minutes: float) -> str:
    if minutes <= 5:
        return "0_5m"
    if minutes <= 15:
        return "5_15m"
    if minutes <= 60:
        return "15_60m"
    return "over_60m"


def run_audit() -> dict:
    report = {
        "status": "exploratory_neutral_swing_break_audit_no_trades_no_pnl",
        "source": "Local ES/NQ 1m/5m/15m full-session derived dataset",
        "date_range": ["2026-05-26", "2026-11-25"],
        "sessions": 132,
        "instruments": {"traded_reference": "NQ", "confirmation_reference": "ES"},
        "windows_et": WINDOWS,
        "pivot_widths_left_right_bars": list(PIVOT_WIDTHS),
        "timeframes_minutes": list(TIMEFRAMES),
        "data_audit": {},
        "results": {},
        "methodology": [
            "NQ and ES are joined only on identical timestamps; no forward-fill or interpolation.",
            "Only complete 5m/15m bars are used. Incomplete bars are excluded and gaps split the pivot sequence.",
            "Each trading date and each contiguous timestamp segment is scanned independently.",
            "A pivot is a strict unique local extreme against the declared left/right bars; ties are ignored.",
            "A pivot is unavailable until the rightmost confirmation bar closes. A sweep bar can use only pivots confirmed before that bar starts.",
            "A one-sided break is recorded only when exactly one index breaches its own latest confirmed pivot on the same side.",
            "Wick breaches are recorded as raw structure events; body-close status is reported separately.",
            "Events are deduplicated per swept market, side and pair of reference pivots.",
            "The event is timestamped at the end of the sweep bar; no intrabar sequence is inferred.",
            "No bullish/bearish mapping, Daily Bias, target selection, target expiry, entry, stop, execution or P&L is inferred.",
            "Pivot widths 2/3/5 are sensitivity probes, not rules attributed to Fede and not candidates selected by profitability.",
        ],
        "open_source_questions": [
            "Which index's one-sided swing sweep maps to bullish versus bearish SMT in the official examples?",
            "What swing timeframe and pivot-strength definition does Fede use for a protected high/low?",
            "Which swings count as external/relevant rather than internal noise?",
            "What manually selected liquidity objective ends the SMT's validity?",
            "How should overlapping or asynchronous NQ/ES pivot references be treated?",
        ],
        "events_in_strategy_windows_only": {},
    }

    for timeframe in TIMEFRAMES:
        frame, data_audit = load_aligned_timeframe(timeframe)
        segments = _split_contiguous(frame, timeframe)
        data_audit.update({
            "trading_dates": int(frame["trading_date"].nunique()),
            "contiguous_segments": len(segments),
            "gap_splits": max(0, len(segments) - int(frame["trading_date"].nunique())),
            "first_timestamp_utc": frame["timestamp_utc"].min().isoformat(),
            "last_timestamp_utc": frame["timestamp_utc"].max().isoformat(),
        })
        report["data_audit"][str(timeframe)] = data_audit

        for width in PIVOT_WIDTHS:
            key = f"{timeframe}m_L{width}_R{width}"
            aggregate = Counter()
            events = []
            per_window = Counter()
            per_pattern = Counter()
            gap_buckets = Counter()
            per_date = Counter()
            total_confirmed = Counter()
            scanned_segments = 0
            too_short_segments = 0

            for segment in segments:
                if len(segment) < (2 * width + 1):
                    too_short_segments += 1
                    continue
                scanned_segments += 1
                day = str(segment.iloc[0]["trading_date"])
                nq_bars = _bars_for_segment(segment, timeframe, "nq")
                es_bars = _bars_for_segment(segment, timeframe, "es")
                result = scan_aligned_segment(
                    nq_bars, es_bars, timeframe, width, width, day
                )
                aggregate.update(result["counts"])
                total_confirmed.update(result["confirmed_pivots"])
                for event in result["events"]:
                    if event["window"] is None:
                        continue
                    events.append(event)
                    per_window[event["window"]] += 1
                    per_pattern[event["pattern"]] += 1
                    gap_buckets[_gap_bucket(event["reference_pivot_time_gap_minutes"])] += 1
                    per_date[day] += 1

            report["results"][key] = {
                "pivot_definition": "strict unique high/low vs left/right bars",
                "left_bars": width,
                "right_bars": width,
                "segments_scanned": scanned_segments,
                "segments_too_short": too_short_segments,
                "confirmed_pivots": dict(total_confirmed),
                "raw_count_scope": "all_session_bar_observations_not_unique_events",
                "raw_ambiguous_or_synchronous_counts": dict(aggregate),
                "one_sided_events_in_windows": len(events),
                "events_by_window": dict(per_window),
                "events_by_pattern": dict(per_pattern),
                "reference_pivot_time_gap_buckets": dict(gap_buckets),
                "sessions_with_events": len(per_date),
                "mean_events_per_all_132_sessions": round(len(events) / 132, 3),
                "events": events,
            }

    return report


def main() -> None:
    report = run_audit()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    compact = {
        "status": report["status"],
        "data_audit": report["data_audit"],
        "results": {
            key: {k: v for k, v in value.items() if k != "events"}
            for key, value in report["results"].items()
        },
        "output": str(OUT),
    }
    print(json.dumps(compact, indent=2))


if __name__ == "__main__":
    main()
