"""Compare causal FVG paths across timeframes at fixed decision timestamps.

The matrix is geometric evidence only. Mitigation is reported both at the last
completed path-timeframe bar and at the exact decision close using any 1m tail
bars that fall inside an unfinished higher-timeframe bucket.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

from fede_2026_ifvg import detect_fvgs, fvg_mitigation_status, fvgs_on_path
from fede_b2026_artifact_reconciliation import build_report
from fede_b2026_priority_chronology_audit import parse_ts
from fede_full_session_data import load_symbol, session_open_for

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
CHRONOLOGY = REPORTS / "fede_b2026_priority_chronology_audit_2026-11-30.csv"
OUTPUT = REPORTS / "fede_b2026_priority_path_timeframes_2026-12-03.csv"
TIMEFRAMES = (1, 2, 3, 5, 15)


def session_at_decision(minute: pd.DataFrame, trading_date: str, cutoff: pd.Timestamp):
    """Return complete 1m bars from CME session open through the decision close."""
    start = session_open_for(date.fromisoformat(trading_date))
    closed = minute.loc[(minute.index >= start) & (minute.index < cutoff)]
    expected = pd.date_range(start, cutoff, freq="min", inclusive="left")
    if closed.empty or cutoff != cutoff.floor("min") or not closed.index.equals(expected):
        raise ValueError(f"{trading_date}: incomplete one-minute history through {cutoff}")
    return closed


def _tail_mitigation_status(zone, minute_tail: pd.DataFrame) -> dict[str, bool]:
    """Check the 1m bars after the last complete HTF bar and through decision."""
    touched = False
    fully_filled = False
    for bar in minute_tail.itertuples():
        high = float(bar.high)
        low = float(bar.low)
        touched = touched or (high >= zone.lower and low <= zone.upper)
        if zone.direction > 0:
            fully_filled = fully_filled or low <= zone.lower
        else:
            fully_filled = fully_filled or high >= zone.upper
    return {"touched": touched, "fully_filled": fully_filled}


def count_path(closed: pd.DataFrame, minutes: int, target: float) -> dict:
    """Count geometric path FVGs with both HTF-close and exact-decision mitigation."""
    if isinstance(minutes, bool) or not isinstance(minutes, int) or minutes <= 0:
        raise ValueError("timeframe minutes must be a positive integer")
    if closed.empty or not isinstance(closed.index, pd.DatetimeIndex):
        raise ValueError("closed must contain one-minute bars on a DatetimeIndex")
    if closed.index.tz is None:
        raise ValueError("one-minute timestamps must be timezone-aware")
    if not closed.index.is_monotonic_increasing or closed.index.has_duplicates:
        raise ValueError("one-minute timestamps must be sorted and unique")
    expected = pd.date_range(closed.index[0], closed.index[-1], freq="min")
    if not closed.index.equals(expected):
        raise ValueError("one-minute input must be contiguous")

    # Discard the final partial path-timeframe bucket. The current 1m close is
    # still the decision price, but it must not be used to build an incomplete
    # higher-timeframe candle.
    whole_minutes = len(closed) // minutes * minutes
    if whole_minutes < 3 * minutes:
        raise ValueError("insufficient closed bars to evaluate a three-candle gap")
    candles = closed.iloc[:whole_minutes].resample(
        f"{minutes}min", origin=closed.index[0]
    ).agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    bars = candles.rename_axis("timestamp").reset_index().to_dict("records")
    as_of = len(bars) - 1
    decision_price = float(closed.close.iloc[-1])
    decision_available = closed.index[-1] + pd.Timedelta(minutes=1)
    interval = pd.Timedelta(minutes=minutes)
    last_complete_end = candles.index[-1] + interval
    tail = closed.loc[closed.index >= last_complete_end].copy()
    tail_minutes = int((decision_available - last_complete_end).total_seconds() // 60)
    if tail_minutes < 0 or tail_minutes != len(tail):
        raise ValueError("partial higher-timeframe tail does not reconcile to decision time")

    zones = fvgs_on_path(
        detect_fvgs(bars, timeframe_minutes=minutes),
        decision_price,
        target,
        as_of_index=as_of,
    )
    htf_states = [
        fvg_mitigation_status(zone, bars, as_of_index=as_of) for zone in zones
    ]
    tail_states = [_tail_mitigation_status(zone, tail) for zone in zones]
    untouched_at_decision = sum(
        not htf["touched"] and not tail_state["touched"]
        for htf, tail_state in zip(htf_states, tail_states, strict=True)
    )
    not_fully_filled_at_decision = sum(
        not htf["fully_filled"] and not tail_state["fully_filled"]
        for htf, tail_state in zip(htf_states, tail_states, strict=True)
    )
    single = zones[0] if len(zones) == 1 else None
    single_untouched = None
    single_not_fully_filled = None
    if single is not None:
        single_untouched = not htf_states[0]["touched"] and not tail_states[0]["touched"]
        single_not_fully_filled = (
            not htf_states[0]["fully_filled"] and not tail_states[0]["fully_filled"]
        )

    return {
        "path_timeframe_minutes": minutes,
        "last_complete_bar_end_et": last_complete_end.isoformat(),
        "decision_close_available_at_et": decision_available.isoformat(),
        "decision_tail_minutes": tail_minutes,
        "closed_bar_count": len(bars),
        "geometric": len(zones),
        "untouched_at_last_bar_close": sum(not state["touched"] for state in htf_states),
        "not_fully_filled_at_last_bar_close": sum(
            not state["fully_filled"] for state in htf_states
        ),
        "partial_tail_touched_zone_count": sum(state["touched"] for state in tail_states),
        "partial_tail_fully_filled_zone_count": sum(
            state["fully_filled"] for state in tail_states
        ),
        "untouched_at_decision": untouched_at_decision,
        "not_fully_filled_at_decision": not_fully_filled_at_decision,
        "single_zone_lower": single.lower if single else None,
        "single_zone_upper": single.upper if single else None,
        "single_zone_available_at_et": (
            (candles.index[single.created_index] + interval).isoformat() if single else None
        ),
        "single_zone_untouched_at_decision": single_untouched,
        "single_zone_not_fully_filled_at_decision": single_not_fully_filled,
        "manual_source_review_required": True,
        "visual_clarity_adjudicated": False,
        "eligible_for_trade_signal": False,
        "eligible_for_backtest": False,
    }


def build_matrix():
    reconciled, _ = build_report()
    primary_ids = set(reconciled.event_id)
    chronology = pd.read_csv(CHRONOLOGY)
    minute, _ = load_symbol("MNQ")
    minute = minute.set_index("timestamp_local")[["open", "high", "low", "close"]]
    rows = []
    for event in chronology.sort_values(["trading_date", "ifvg_available_at_et"]).itertuples():
        cutoff = parse_ts(event.ifvg_available_at_et)
        closed = session_at_decision(minute, event.trading_date, cutoff)
        for tf in TIMEFRAMES:
            counts = count_path(closed, tf, event.candidate_target_price_proxy)
            if tf == event.ifvg_timeframe_minutes:
                measured = (
                    counts["geometric"],
                    counts["untouched_at_last_bar_close"],
                    counts["not_fully_filled_at_last_bar_close"],
                )
                archived = (
                    event.fvg_path_count_geometric,
                    event.fvg_path_count_untouched_proxy,
                    event.fvg_path_count_not_fully_filled_proxy,
                )
                if counts["last_complete_bar_end_et"] != cutoff.isoformat() or measured != archived:
                    raise ValueError(f"{event.event_id}: original timeframe disagrees with chronology")
            rows.append({
                "event_id": event.event_id,
                "sweep_group_id": event.sweep_group_id,
                "primary_variant": event.event_id in primary_ids,
                "ifvg_timeframe_minutes": event.ifvg_timeframe_minutes,
                "decision_et": cutoff.isoformat(),
                "decision_close": closed.close.iloc[-1],
                "target_proxy": event.candidate_target_name_proxy,
                "target_price_proxy": event.candidate_target_price_proxy,
                **counts,
            })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    matrix = build_matrix()
    matrix.to_csv(OUTPUT, index=False)
    print(matrix.pivot(index="event_id", columns="path_timeframe_minutes", values="geometric"))
