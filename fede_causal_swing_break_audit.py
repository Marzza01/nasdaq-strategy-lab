"""Causal wick-vs-close observations for manually unselected Fede swing candidates."""
from __future__ import annotations

from pathlib import Path
import json
import math
import pandas as pd

from fede_b2026_poi_evidence import select_history, completed_candles
from fede_b2026_priority_chronology_audit import parse_ts
from fede_full_session_data import load_symbol
from fede_htf_swing_review import swings

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "reports" / "fede_causal_swing_break_audit_2026-12-04.json"
TIMEFRAMES = (15, 60, 240)
WIDTHS = (1, 2)


def audit_swing_break(bars: pd.DataFrame, swing: dict, side: str,
                      timeframe_minutes: int, as_of: str) -> dict:
    """Report strict wick excursion and candle-close beyond a supplied swing.

    The function does not select the swing, assign internal/external scope, or
    label BOS/CHoCH/MSS. It reports both wick and close observations because
    definitive-2026 break qualification remains unresolved.
    """
    if side not in ("high", "low"):
        raise ValueError("side must be high or low")
    if timeframe_minutes not in TIMEFRAMES:
        raise ValueError("unsupported timeframe")
    cutoff = pd.Timestamp(as_of)
    if cutoff.tzinfo is None or cutoff.utcoffset() is None:
        raise ValueError("as_of must be timezone-aware")
    cutoff = cutoff.tz_convert("America/New_York")

    if not isinstance(bars.index, pd.DatetimeIndex) or bars.index.tz is None:
        raise ValueError("bars require timezone-aware DatetimeIndex")
    if not bars.index.is_monotonic_increasing or bars.index.has_duplicates:
        raise ValueError("bars must be ordered with unique starts")
    if (bars.index[1:] - bars.index[:-1] < pd.Timedelta(minutes=timeframe_minutes)).any():
        raise ValueError("bars must not overlap for declared timeframe")
    required = {"open", "high", "low", "close"}
    if not required.issubset(bars.columns):
        raise ValueError("OHLC columns required")

    pivot = pd.Timestamp(swing.get("pivot_et"))
    available = pd.Timestamp(swing.get("available_et"))
    if pivot.tzinfo is None or available.tzinfo is None:
        raise ValueError("swing timestamps must be timezone-aware")
    pivot, available = pivot.tz_convert("America/New_York"), available.tz_convert("America/New_York")
    if not pivot < available <= cutoff:
        raise ValueError("swing must be confirmed and available by as_of")
    try:
        level = float(swing["price"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("swing price must be finite and positive") from exc
    if not math.isfinite(level) or level <= 0:
        raise ValueError("swing price must be finite and positive")

    frame = bars.copy()
    frame.index = frame.index.tz_convert("America/New_York")
    values = frame.loc[:, ["open", "high", "low", "close"]].to_numpy(dtype=float)
    if not all(math.isfinite(float(v)) for v in values.ravel()):
        raise ValueError("OHLC values must be finite")
    if not ((frame.low <= frame.open) & (frame.low <= frame.close)
            & (frame.high >= frame.open) & (frame.high >= frame.close)
            & (frame.low <= frame.high)).all():
        raise ValueError("invalid OHLC geometry")

    ends = frame.index + pd.Timedelta(minutes=timeframe_minutes)
    observed = frame.loc[(frame.index >= available) & (ends <= cutoff)].copy()
    if side == "high":
        wick_mask = observed.high > level
        close_mask = observed.close > level
        direction = "up"
    else:
        wick_mask = observed.low < level
        close_mask = observed.close < level
        direction = "down"

    def first(mask):
        selected = observed.loc[mask]
        if selected.empty:
            return None
        start = selected.index[0]
        row = selected.iloc[0]
        return {
            "bar_start_et": start.isoformat(),
            "available_at_bar_close_et": (start + pd.Timedelta(minutes=timeframe_minutes)).isoformat(),
            "open": float(row.open), "high": float(row.high),
            "low": float(row.low), "close": float(row.close),
        }

    wick = first(wick_mask)
    close = first(close_mask)
    if wick is None:
        status = "no_strict_wick_breach"
    elif close is None:
        status = "wick_only_by_cutoff"
    elif wick["available_at_bar_close_et"] == close["available_at_bar_close_et"]:
        status = "wick_and_close_beyond_same_bar"
    else:
        status = "wick_then_close_beyond_later_bar"

    return {
        "side_of_swing": side,
        "break_direction": direction,
        "timeframe_minutes": timeframe_minutes,
        "pivot_et": pivot.isoformat(),
        "swing_available_et": available.isoformat(),
        "swing_level": level,
        "as_of_et": cutoff.isoformat(),
        "completed_bars_observed_after_swing_available": int(len(observed)),
        "first_strict_wick_breach": wick,
        "first_strict_close_beyond": close,
        "wick_vs_close_observation": status,
        "scope": "unassigned",
        "swing_selection_source_adjudicated": False,
        "bos_choch_mss_label": None,
        "internal_to_external_promotion": None,
        "eligible_for_trade_signal": False,
    }


def build_audit() -> dict:
    minute, _ = load_symbol("MNQ")
    minute = minute.set_index("timestamp_local")
    events = pd.read_csv(ROOT / "reports" / "fede_b2026_priority_chronology_audit_2026-11-30.csv")
    rows = []
    for event in events.to_dict("records"):
        decision = parse_ts(event["ifvg_available_at_et"])
        freeze = parse_ts(event["penetration_available_at_et"]) - pd.Timedelta(minutes=1)
        history, dates = select_history(minute, event["trading_date"], decision)
        for tf in TIMEFRAMES:
            bars = completed_candles(history, tf)
            for width in WIDTHS:
                candidates = swings(bars, tf, width, freeze)
                for side in ("high", "low"):
                    for candidate_index, candidate in enumerate(candidates[side], start=1):
                        rows.append({
                            "event_id": event["event_id"],
                            "sweep_group_id": event["sweep_group_id"],
                            "timeframe_minutes": tf,
                            "pivot_width_sensitivity": width,
                            "candidate_side": side,
                            "candidate_index_chronological_among_last_two": candidate_index,
                            "history_sessions": dates,
                            "freeze_et": freeze.isoformat(),
                            "decision_et": decision.isoformat(),
                            "candidate_scope": "unassigned",
                            "pre_penetration": audit_swing_break(
                                bars, candidate, side, tf, freeze.isoformat()
                            ),
                            "at_ifvg_decision": audit_swing_break(
                                bars, candidate, side, tf, decision.isoformat()
                            ),
                            "structure_label": None,
                            "eligible_for_trade_signal": False,
                        })

    counts = {}
    for tf in TIMEFRAMES:
        for width in WIDTHS:
            group = [r for r in rows if r["timeframe_minutes"] == tf
                     and r["pivot_width_sensitivity"] == width]
            by_status = {}
            for row in group:
                status = row["at_ifvg_decision"]["wick_vs_close_observation"]
                by_status[status] = by_status.get(status, 0) + 1
            counts[f"{tf}m_width{width}"] = {
                "candidate_rows": len(group),
                "wick_vs_close_observations": by_status,
            }

    overall = {}
    for row in rows:
        status = row["at_ifvg_decision"]["wick_vs_close_observation"]
        overall[status] = overall.get(status, 0) + 1

    return {
        "status": "causal_swing_candidate_break_observation_only",
        "unique_sweep_groups": int(events.sweep_group_id.nunique()),
        "candidate_rows": len(rows),
        "timeframes_minutes": list(TIMEFRAMES),
        "pivot_widths_are_sensitivity_only": True,
        "per_timeframe_sensitivity_counts": counts,
        "overall_wick_vs_close_observations": overall,
        "rows": rows,
        "interpretation_limits": [
            "Pivot widths 1/2 are candidate sensitivities, not source-confirmed swing selectors.",
            "No candidate is adjudicated as the causal swing for an event.",
            "No candidate is assigned internal or external scope.",
            "Wick and candle-close events are both recorded; neither is selected as the definitive-2026 BOS/CHoCH qualification rule.",
            "Timeframe hierarchy from historical Day47 is context, not an automatic structure-promotion algorithm.",
            "All results are OHLC observations from the existing MNQ minute sample; no intrabar sequence is inferred.",
            "No structure label, trade signal, backtest trade, P&L or live order is generated.",
        ],
        "manual_swing_selections": 0,
        "structure_labels": 0,
        "trade_signals": 0,
        "live_orders": 0,
    }


def main():
    report = build_audit()
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "unique_sweep_groups": report["unique_sweep_groups"],
        "candidate_rows": report["candidate_rows"],
        "counts": report["per_timeframe_sensitivity_counts"],
        "manual_swing_selections": report["manual_swing_selections"],
        "structure_labels": report["structure_labels"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
