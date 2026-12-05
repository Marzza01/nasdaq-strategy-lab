"""Sensitivity audit: first wick penetration versus historical Day-28 body-close IFVG.

This is not a 2026 IFVG rule decision. The definitive-2026 source says an FVG is
invalidated and used as the entry trigger, but does not specify body-close versus
wick-only invalidation. This script measures the timestamp difference for the
already-selected eleven candidate FVG zones only.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from fede_full_session_data import load_symbol, ROOT

REPORTS = ROOT / "reports"
CHRONOLOGY = REPORTS / "fede_b2026_same_sweep_chronology_11_variants_2026-12-05.csv"
OUT_CSV = REPORTS / "fede_b2026_ifvg_wick_body_sensitivity_11_variants_2026-12-05.csv"
OUT_JSON = REPORTS / "fede_b2026_ifvg_wick_body_sensitivity_2026-12-05.json"
OUT_MD = ROOT / "FEDE_B2026_IFVG_WICK_BODY_SENSITIVITY_2026-12-05.md"
ET = "America/New_York"


def _stamp(value: Any, label: str) -> pd.Timestamp:
    result = pd.Timestamp(value)
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError(f"{label} must be timezone-aware")
    return result.tz_convert(ET)


def _normalize_bars(bars: pd.DataFrame, timeframe: int) -> pd.DataFrame:
    frame = bars.copy()
    if timeframe == 1:
        frame["bar_start"] = pd.to_datetime(frame["timestamp_local"])
        frame["bar_end"] = frame["bar_start"] + pd.Timedelta(minutes=1)
    else:
        frame["bar_start"] = pd.to_datetime(frame["timestamp"], utc=True).dt.tz_convert(ET)
        frame["bar_end"] = pd.to_datetime(frame["bucket_end"], utc=True).dt.tz_convert(ET)
        frame = frame.loc[frame["complete"].astype(bool)].copy()
    frame["trading_date"] = frame["trading_date"].astype(str)
    return frame[["trading_date", "bar_start", "bar_end", "open", "high", "low", "close"]].sort_values(
        ["trading_date", "bar_start"]
    ).reset_index(drop=True)


def analyze_variant(row: dict[str, Any], bars: pd.DataFrame) -> dict[str, Any]:
    timeframe = int(row["ifvg_timeframe_minutes"])
    trading_date = str(row["trading_date"])
    direction = str(row["candidate_trade_direction"])
    if direction not in {"long", "short"}:
        raise ValueError(f"unsupported candidate direction: {direction}")
    lower = float(row["fvg_lower"])
    upper = float(row["fvg_upper"])
    if not lower < upper:
        raise ValueError("FVG lower boundary must be below upper boundary")

    available = _stamp(row["fvg_created_available_at_et"], "FVG availability")
    penetration = _stamp(row["penetration_available_at_et"], "penetration availability")
    reclaim = _stamp(row["reclaim_available_at_et"], "reclaim availability")
    candidate_ifvg = _stamp(row["ifvg_available_at_et"], "candidate IFVG availability")
    day = bars.loc[
        bars["trading_date"].eq(trading_date)
        & (bars["bar_start"] >= available)
    ].sort_values("bar_start").reset_index(drop=True)
    if day.empty:
        raise ValueError(f"{row['event_id']}: no complete bars after FVG availability")

    if direction == "short":
        wick_cross = day["low"].astype(float) < lower
        body_close = day["close"].astype(float) < lower
        boundary = lower
        wick_field = "low"
        close_condition = "close < FVG lower"
    else:
        wick_cross = day["high"].astype(float) > upper
        body_close = day["close"].astype(float) > upper
        boundary = upper
        wick_field = "high"
        close_condition = "close > FVG upper"

    wick_positions = [i for i, value in enumerate(wick_cross.tolist()) if bool(value)]
    body_positions = [i for i, value in enumerate(body_close.tolist()) if bool(value)]
    if not body_positions:
        raise ValueError(f"{row['event_id']}: no body-close inversion found in source bars")
    if not wick_positions:
        raise ValueError(f"{row['event_id']}: body close exists but no wick crossed boundary")
    first_wick_i = wick_positions[0]
    first_body_i = body_positions[0]
    if first_wick_i > first_body_i:
        raise ValueError(f"{row['event_id']}: wick crossing occurs after body close")
    wick_bar = day.iloc[first_wick_i]
    body_bar = day.iloc[first_body_i]
    wick_available = _stamp(wick_bar["bar_end"], "first wick-cross availability")
    body_available = _stamp(body_bar["bar_end"], "first body-close availability")
    if body_available != candidate_ifvg:
        raise ValueError(
            f"{row['event_id']}: recomputed body close {body_available} "
            f"does not match selected IFVG {candidate_ifvg}"
        )
    wick_only = int(sum(
        bool(wick_cross.iloc[i]) and not bool(body_close.iloc[i])
        for i in range(first_wick_i, first_body_i)
    ))
    if wick_available < penetration:
        wick_vs_penetration = "before_penetration"
    elif wick_available == penetration:
        wick_vs_penetration = "same_availability_as_penetration"
    else:
        wick_vs_penetration = "after_penetration"
    if wick_available < reclaim:
        wick_vs_reclaim = "before_reclaim"
    elif wick_available == reclaim:
        wick_vs_reclaim = "same_availability_as_reclaim"
    else:
        wick_vs_reclaim = "after_reclaim"
    return {
        "event_id": str(row["event_id"]),
        "trading_date": trading_date,
        "candidate_trade_direction": direction,
        "ifvg_timeframe_minutes": timeframe,
        "fvg_lower": lower,
        "fvg_upper": upper,
        "invalidation_boundary": boundary,
        "wick_cross_field": wick_field,
        "wick_cross_condition": f"{wick_field} crosses boundary strictly",
        "body_close_condition": close_condition,
        "fvg_created_available_at_et": available.isoformat(),
        "penetration_available_at_et": penetration.isoformat(),
        "reclaim_available_at_et": reclaim.isoformat(),
        "first_wick_cross_available_at_et": wick_available.isoformat(),
        "first_wick_cross_vs_penetration": wick_vs_penetration,
        "first_wick_cross_vs_reclaim": wick_vs_reclaim,
        "first_wick_cross_bar_start_et": _stamp(wick_bar["bar_start"], "wick bar start").isoformat(),
        "first_wick_cross_ohlc": {
            "open": float(wick_bar["open"]), "high": float(wick_bar["high"]),
            "low": float(wick_bar["low"]), "close": float(wick_bar["close"]),
        },
        "first_body_close_available_at_et": body_available.isoformat(),
        "first_body_close_bar_start_et": _stamp(body_bar["bar_start"], "body bar start").isoformat(),
        "first_body_close_ohlc": {
            "open": float(body_bar["open"]), "high": float(body_bar["high"]),
            "low": float(body_bar["low"]), "close": float(body_bar["close"]),
        },
        "wick_to_body_delay_minutes": float((body_available - wick_available).total_seconds() / 60),
        "wick_only_bars_before_body_close": wick_only,
        "wick_and_body_same_bar": bool(first_wick_i == first_body_i),
        "body_close_matches_selected_candidate": True,
        "candidate_ifvg_available_at_et": candidate_ifvg.isoformat(),
        "rule_status_for_definitive_2026": "unresolved_body_vs_wick",
        "interpretation": (
            "Wick-only crossing is a sensitivity observation, not a confirmed 2026 entry. "
            "The selected candidate timestamp uses the historical Day-28 body-close detector."
        ),
    }


def build_report() -> dict[str, Any]:
    chronology = pd.read_csv(CHRONOLOGY, dtype={"event_id": str})
    one_minute, _ = load_symbol("MNQ")
    frames: dict[int, pd.DataFrame] = {1: _normalize_bars(one_minute, 1)}
    for timeframe in (5, 15):
        source = pd.read_parquet(ROOT / "data" / "derived" / "fede_full_session" / f"MNQ_{timeframe}m.parquet")
        frames[timeframe] = _normalize_bars(source, timeframe)

    rows = []
    for row in chronology.to_dict("records"):
        rows.append(analyze_variant(row, frames[int(row["ifvg_timeframe_minutes"])]))
    result = pd.DataFrame(rows).sort_values(
        ["trading_date", "first_body_close_available_at_et", "ifvg_timeframe_minutes"]
    ).reset_index(drop=True)
    same_bar = int(result["wick_and_body_same_bar"].sum())
    earlier_wick = int((~result["wick_and_body_same_bar"]).sum())
    before_penetration = int(result["first_wick_cross_vs_penetration"].eq("before_penetration").sum())
    same_penetration = int(result["first_wick_cross_vs_penetration"].eq("same_availability_as_penetration").sum())
    after_pen_before_reclaim = int((
        result["first_wick_cross_vs_penetration"].eq("after_penetration")
        & result["first_wick_cross_vs_reclaim"].eq("before_reclaim")
    ).sum())
    before_reclaim = int(result["first_wick_cross_vs_reclaim"].eq("before_reclaim").sum())
    after_reclaim = int(result["first_wick_cross_vs_reclaim"].eq("after_reclaim").sum())
    summary = {
        "status": "wick_body_sensitivity_complete_rule_unresolved_for_2026",
        "variants": int(len(result)),
        "first_wick_and_body_same_bar": same_bar,
        "wick_only_preceded_body_close": earlier_wick,
        "first_wick_before_penetration": before_penetration,
        "first_wick_same_availability_as_penetration": same_penetration,
        "first_wick_after_penetration_before_reclaim": after_pen_before_reclaim,
        "first_wick_before_reclaim": before_reclaim,
        "first_wick_after_reclaim": after_reclaim,
        "wick_only_bars_before_body_close_total": int(result["wick_only_bars_before_body_close"].sum()),
        "max_wick_to_body_delay_minutes": float(result["wick_to_body_delay_minutes"].max()),
        "body_close_candidate_timestamps_reconciled": int(result["body_close_matches_selected_candidate"].sum()),
        "definitive_2026_body_vs_wick_rule": "unresolved",
        "historical_detector_basis": "Fede Bootcamp Day 28 / 2025 IFVG primary review",
        "trade_signals": 0,
        "backtest_trades": 0,
        "live_trading_authorized": False,
    }
    return {"summary": summary, "variants": result}


def write_report(report: dict[str, Any]) -> None:
    report["variants"].to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    payload = {
        "summary": report["summary"],
        "variants": report["variants"].to_dict("records"),
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    s = report["summary"]
    lines = [
        "# Fede B-2026 — IFVG wick/body-close sensitivity audit",
        "",
        "Date: 2026-12-05",
        "",
        "## Result",
        "",
        f"- Selected IFVG variants examined: {s['variants']}.",
        f"- First wick crossing and body close occur in the same bar: {s['first_wick_and_body_same_bar']}.",
        f"- Wick-only crossing occurs before the first body-close inversion: {s['wick_only_preceded_body_close']}.",
        f"- Wick-only bars before body-close inversion: {s['wick_only_bars_before_body_close_total']}.",
        f"- Maximum wick-to-body delay: {s['max_wick_to_body_delay_minutes']:.0f} minutes.",
        f"- First wick cross before penetration: {s['first_wick_before_penetration']}.",
        f"- First wick cross at the same availability time as penetration: {s['first_wick_same_availability_as_penetration']}.",
        f"- First wick cross after penetration but before reclaim: {s['first_wick_after_penetration_before_reclaim']}.",
        f"- First wick cross after reclaim: {s['first_wick_after_reclaim']}.",
        f"- Recomputed body-close timestamps matching the selected candidates: {s['body_close_candidate_timestamps_reconciled']}/{s['variants']}.",
        "",
        "| Date | TF | First wick cross | vs penetration | vs reclaim | Body close / selected IFVG | Delay (min) | Wick-only bars |",
        "|---|---:|---|---|---|---|---:|---:|",
    ]
    for row in report["variants"].to_dict("records"):
        lines.append(
            f"| {row['trading_date']} | {row['ifvg_timeframe_minutes']}m | "
            f"{str(row['first_wick_cross_available_at_et'])[11:16]} | "
            f"{row['first_wick_cross_vs_penetration']} | "
            f"{row['first_wick_cross_vs_reclaim']} | "
            f"{str(row['first_body_close_available_at_et'])[11:16]} | "
            f"{row['wick_to_body_delay_minutes']:.0f} | {row['wick_only_bars_before_body_close']} |"
        )
    lines += [
        "",
        "## Variants where a wick-only reading changes the event sequence",
        "",
        f"- Variants whose first wick cross is available before the reclaim: {s['first_wick_before_reclaim']}.",
        "- 2026-08-07 1m: first wick cross at 08:30 ET, one minute before the first penetration at 08:31; the selected body-close IFVG is not available until 10:05.",
        "- 2026-07-31 1m: first wick cross is available at 10:07, the same availability time as the penetration and before the 10:21 reclaim; the selected body-close IFVG is not available until 10:36.",
        "- 2026-08-07 5m and 15m: first wick crosses at 09:35 and 09:45, respectively, both before the 09:58 reclaim; the selected body-close IFVGs are available at 10:00.",
        "These are sensitivity observations on the selected zones only. They show why the invalidation definition affects chronology; they do not establish wick-only IFVGs or alternative trades.",
        "",
        "## Source boundary",
        "",
        "The definitive 2026 video says that an FVG on the path is invalidated rather than respected and then used as an IFVG entry trigger. It does not define in the reviewed passage whether invalidation requires a body close beyond the boundary or whether a wick crossing is sufficient. The strict body-close detector used to generate this candidate set is traceable to the historical Bootcamp Day 28 / 2025 IFVG material, which explicitly rejects wick-only penetration. That historical rule is not silently promoted to the definitive 2026 model.",
        "",
        "This audit examines only the eleven already-selected candidate FVG zones. It does not discover a new full-session wick-only candidate inventory, choose a POI, infer a target, or determine whether a wick-cross event would be tradable. Wick-only timestamps are sensitivity data, not alternative entries.",
        "",
        "## Engineering decision",
        "",
        "- Keep the existing Day-28 body-close detector as a versioned historical component.",
        "- Mark its use in B-2026 candidate chronology as an engineering proxy, not a confirmed 2026 invalidation rule.",
        "- Keep all six event adjudications pending until the 2026 IFVG invalidation criterion is supported by primary evidence or manually adjudicated.",
        "- No detector default, signal, backtest or live-order behavior is changed by this audit.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    report = build_report()
    write_report(report)
    print(json.dumps(report["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
