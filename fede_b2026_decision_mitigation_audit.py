"""Diagnostic only: compare mitigation at last full TF bar and IFVG decision."""
from pathlib import Path

import pandas as pd

from fede_2026_ifvg import detect_fvgs, fvg_mitigation_status, fvgs_on_path
from fede_b2026_priority_chronology_audit import parse_ts
from fede_full_session_data import load_symbol, session_open_for

ROOT = Path(__file__).resolve().parent
TIMEFRAMES = (1, 2, 3, 5, 15)


def mitigation_through_decision(zone, bars, tail):
    """Tail contains only observed one-minute bars after last complete TF bar."""
    state = fvg_mitigation_status(zone, bars, as_of_index=len(bars) - 1)
    touched = state["touched"]
    filled = state["fully_filled"]
    for bar in tail:
        touched |= bar["high"] >= zone.lower and bar["low"] <= zone.upper
        filled |= (bar["low"] <= zone.lower if zone.direction > 0
                   else bar["high"] >= zone.upper)
    return bool(touched), bool(filled)


def compare_path(closed, tf, target):
    """Create gaps from closed TF bars only, update mitigation with observed tail."""
    if closed.empty or tf not in TIMEFRAMES:
        raise ValueError("invalid history or timeframe")
    expected = pd.date_range(closed.index[0], periods=len(closed), freq="min")
    if not closed.index.equals(expected):
        raise ValueError("incomplete one-minute history")
    whole = len(closed) // tf * tf
    if whole < 3 * tf:
        raise ValueError("insufficient complete candles")
    candles = closed.iloc[:whole].resample(f"{tf}min", origin=closed.index[0]).agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"})
    bars = candles.rename_axis("timestamp").reset_index().to_dict("records")
    tail = closed.iloc[whole:].to_dict("records")
    as_of = len(bars) - 1
    zones = fvgs_on_path(detect_fvgs(bars, timeframe_minutes=tf),
                         closed.close.iloc[-1], target, as_of_index=as_of)
    before = [fvg_mitigation_status(z, bars, as_of_index=as_of) for z in zones]
    after = [mitigation_through_decision(z, bars, tail) for z in zones]
    return (len(zones), len(tail), sum(not s["touched"] for s in before),
            sum(not s[0] for s in after), sum(not s["fully_filled"] for s in before),
            sum(not s[1] for s in after))


def build_audit():
    chronology = pd.read_csv(ROOT / "reports/fede_b2026_priority_chronology_audit_2026-11-30.csv")
    minute, _ = load_symbol("MNQ")
    minute = minute.set_index("timestamp_local")[["open", "high", "low", "close"]]
    rows = []
    for event in chronology.itertuples():
        cutoff = parse_ts(event.ifvg_available_at_et)
        start = session_open_for(pd.Timestamp(event.trading_date).date())
        closed = minute.loc[(minute.index >= start) & (minute.index < cutoff)]
        if not closed.index.equals(pd.date_range(start, cutoff, freq="min", inclusive="left")):
            raise ValueError(f"{event.event_id}: incomplete causal history")
        for tf in TIMEFRAMES:
            rows.append((event.event_id, event.sweep_group_id, tf,
                         *compare_path(closed, tf, event.candidate_target_price_proxy)))
    return pd.DataFrame(rows, columns=["event_id", "sweep_group_id", "path_tf",
        "geometric", "tail_minutes", "untouched_before", "untouched_at_decision",
        "unfilled_before", "unfilled_at_decision"])


if __name__ == "__main__":
    matrix = build_audit()
    changed = matrix[(matrix.untouched_before != matrix.untouched_at_decision) |
                     (matrix.unfilled_before != matrix.unfilled_at_decision)]
    print(f"rows={len(matrix)} variants={matrix.event_id.nunique()} sweeps={matrix.sweep_group_id.nunique()}")
    print(f"partial={sum(matrix.tail_minutes > 0)} changed={len(changed)}")
    print(changed.drop(columns="sweep_group_id").to_string(index=False))
