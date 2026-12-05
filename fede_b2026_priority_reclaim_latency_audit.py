"""Causal penetration/reclaim timing audit for the seven Fede B-2026 priority cases.

This is a research QA diagnostic, not a source-confirmed sweep classifier or
strategy adjudication. It exposes both the first penetration and the later
close-back-inside event that the existing review charts currently call "sweep".
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from fede_full_session_data import load_symbol, ROOT
from fede_2026_rules import strategy_window

REPORTS = ROOT / "reports"
DERIVED = ROOT / "data" / "derived" / "fede_full_session"
TEMPLATE = REPORTS / "fede_b2026_manual_adjudication_template_7_v3.csv"
CANDIDATES = REPORTS / "fede_b2026_event_review_candidates_132.csv"
LEVEL_EVENTS = DERIVED / "MNQ_liquidity_level_events.parquet"
OUT_CSV = REPORTS / "fede_b2026_priority_reclaim_latency_audit_2026-11-29.csv"
OUT_JSON = REPORTS / "fede_b2026_priority_reclaim_latency_audit_2026-11-29.json"
OUT_MD = ROOT / "FEDE_B2026_PRIORITY_RECLAIM_LATENCY_AUDIT_2026-11-29.md"


def _ts(value: Any, label: str) -> pd.Timestamp:
    stamp = pd.Timestamp(value)
    if stamp.tzinfo is None:
        raise ValueError(f"{label} must be timezone-aware")
    return stamp


def _inside_close(level_side: str, close: float, level: float) -> bool:
    if level_side == "high":
        return close < level
    if level_side == "low":
        return close > level
    raise ValueError(f"unsupported level_side={level_side!r}")


def _penetrates(level_side: str, high: float, low: float, level: float) -> bool:
    if level_side == "high":
        return high > level
    if level_side == "low":
        return low < level
    raise ValueError(f"unsupported level_side={level_side!r}")


def _bar_record(frame: pd.DataFrame, timestamp: pd.Timestamp, label: str) -> dict[str, Any]:
    key = "timestamp_local"
    rows = frame.loc[frame[key] == timestamp]
    if len(rows) != 1:
        raise ValueError(f"{label}: expected exactly one source bar at {timestamp}, got {len(rows)}")
    row = rows.iloc[0]
    return {
        "timestamp": _ts(row[key], f"{label} timestamp"),
        "open": float(row["open"]),
        "high": float(row["high"]),
        "low": float(row["low"]),
        "close": float(row["close"]),
        "volume": int(row["volume"]),
    }


def _load_timeframe_frames(one_minute: pd.DataFrame) -> dict[int, pd.DataFrame]:
    frames = {1: one_minute.copy()}
    for timeframe in (5, 15):
        frame = pd.read_parquet(DERIVED / f"MNQ_{timeframe}m.parquet")
        frame = frame.loc[frame["complete"].astype(bool)].copy()
        frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True).dt.tz_convert("America/New_York")
        frame["bucket_end"] = pd.to_datetime(frame["bucket_end"], utc=True).dt.tz_convert("America/New_York")
        frames[timeframe] = frame.sort_values(["trading_date", "timestamp"]).reset_index(drop=True)
    return frames


def _timeframe_bar(
    frames: dict[int, pd.DataFrame], timeframe: int, trading_date: str, index: int
) -> dict[str, Any]:
    frame = frames[timeframe]
    group = frame.loc[frame["trading_date"].astype(str) == trading_date].sort_values(
        "timestamp_local" if timeframe == 1 else "timestamp"
    ).reset_index(drop=True) if timeframe == 1 else frame.loc[
        frame["trading_date"].astype(str) == trading_date
    ].sort_values("timestamp").reset_index(drop=True)
    if index < 0 or index >= len(group):
        raise ValueError(f"{timeframe}m index {index} outside {trading_date} group of {len(group)} bars")
    row = group.iloc[index]
    if timeframe == 1:
        start = _ts(row["timestamp_local"], "1m bar start")
        end = start + pd.Timedelta(minutes=1)
    else:
        start = _ts(row["timestamp"], f"{timeframe}m bar start")
        end = _ts(row["bucket_end"], f"{timeframe}m bar end")
    return {
        "start": start,
        "end": end,
        "open": float(row["open"]),
        "high": float(row["high"]),
        "low": float(row["low"]),
        "close": float(row["close"]),
    }


def audit_priority_candidates(*, write_outputs: bool = True, event_ids: list[str] | None = None) -> dict[str, Any]:
    if event_ids is None:
        template = pd.read_csv(TEMPLATE, dtype=str, keep_default_na=False)
        selected_event_ids = template["event_id"].astype(str).tolist()
    else:
        selected_event_ids = [str(value) for value in event_ids]
    if not selected_event_ids or len(selected_event_ids) != len(set(selected_event_ids)):
        raise ValueError("event_ids must be a non-empty unique sequence")
    manifest = pd.read_csv(CANDIDATES)
    event_log = pd.read_parquet(LEVEL_EVENTS)
    one_minute, source_summary = load_symbol("MNQ")
    one_minute["timestamp_local"] = pd.to_datetime(one_minute["timestamp_local"])
    one_minute["trading_date"] = one_minute["trading_date"].astype(str)
    frames = _load_timeframe_frames(one_minute)

    candidate_by_id = manifest.set_index("event_id")
    output: list[dict[str, Any]] = []

    for event_id in selected_event_ids:
        if event_id not in candidate_by_id.index:
            raise ValueError(f"priority event missing from source candidate manifest: {event_id}")
        candidate = candidate_by_id.loc[event_id]
        if isinstance(candidate, pd.DataFrame):
            raise ValueError(f"duplicate event_id in candidate manifest: {event_id}")

        trading_date = str(candidate["trading_date"])
        level_name = str(candidate["level_name"])
        level_price = float(candidate["level_price"])
        level_side = "high" if level_name.endswith("_high") else "low"
        direction = int(candidate["sweep_direction"])
        expected_direction = -1 if level_side == "high" else 1
        if direction != expected_direction:
            raise ValueError(f"{event_id}: candidate direction does not oppose swept liquidity side")

        reclaim_available = _ts(candidate["sweep_available_at"], f"{event_id} sweep_available_at")
        ifvg_available = _ts(candidate["ifvg_available_at"], f"{event_id} ifvg_available_at")
        if not ifvg_available > reclaim_available:
            raise ValueError(f"{event_id}: IFVG must be available strictly after reclaim")

        same_level = event_log.loc[
            (event_log["trading_date"].astype(str) == trading_date)
            & (event_log["level_name"] == level_name)
            & ((pd.to_numeric(event_log["level_price"], errors="coerce") - level_price).abs() < 1e-8)
        ].copy()
        for column in ("bar_start_et", "available_at_et"):
            same_level[column] = same_level[column].astype(str)
        reclaim_rows = same_level.loc[
            (same_level["event_type"] == "reclaim_candidate")
            & (same_level["available_at_et"] == reclaim_available.isoformat())
        ]
        if len(reclaim_rows) != 1:
            raise ValueError(f"{event_id}: expected one exact reclaim log row, got {len(reclaim_rows)}")
        reclaim = reclaim_rows.iloc[0]
        reclaim_bar_start = _ts(reclaim["bar_start_et"], f"{event_id} reclaim bar start")
        if reclaim_bar_start + pd.Timedelta(minutes=1) != reclaim_available:
            raise ValueError(f"{event_id}: reclaim availability must equal the next minute boundary")

        penetration_rows = same_level.loc[
            (same_level["event_type"] == "penetration")
            & (pd.to_numeric(same_level["bar_index"], errors="coerce") <= int(reclaim["bar_index"]))
        ].sort_values("bar_index")
        if penetration_rows.empty:
            raise ValueError(f"{event_id}: no source penetration event precedes reclaim")
        penetration = penetration_rows.iloc[0]
        penetration_bar_start = _ts(penetration["bar_start_et"], f"{event_id} penetration bar start")
        if penetration_bar_start > reclaim_bar_start:
            raise ValueError(f"{event_id}: penetration occurs after reclaim")

        day_bars = one_minute.loc[one_minute["trading_date"] == trading_date].copy()
        pen_bar = _bar_record(day_bars, penetration_bar_start, f"{event_id} penetration")
        rec_bar = _bar_record(day_bars, reclaim_bar_start, f"{event_id} reclaim")
        pen_geometry = _penetrates(level_side, pen_bar["high"], pen_bar["low"], level_price)
        reclaim_geometry = (
            _penetrates(level_side, rec_bar["high"], rec_bar["low"], level_price)
            and _inside_close(level_side, rec_bar["close"], level_price)
        )
        pen_close_outside = not _inside_close(level_side, pen_bar["close"], level_price)
        same_bar = penetration_bar_start == reclaim_bar_start
        if not pen_geometry or not reclaim_geometry:
            raise ValueError(
                f"{event_id}: source bar geometry failed "
                f"(penetration={pen_geometry}, reclaim={reclaim_geometry})"
            )
        if bool(reclaim.get("same_bar_as_penetration")) != same_bar:
            raise ValueError(f"{event_id}: same_bar_as_penetration flag does not reconcile")

        timeframe = int(candidate["ifvg_timeframe_minutes"])
        created_index = int(candidate["ifvg_created_index"])
        inverted_index = int(candidate["ifvg_inverted_index"])
        created_bar = _timeframe_bar(frames, timeframe, trading_date, created_index)
        inverted_bar = _timeframe_bar(frames, timeframe, trading_date, inverted_index)
        fvg_age_minutes = (reclaim_available - created_bar["end"]).total_seconds() / 60.0
        ifvg_close = float(candidate["inversion_close"])
        fvg_lower = float(candidate["fvg_lower"])
        fvg_upper = float(candidate["fvg_upper"])
        ifvg_body_close = (
            ifvg_close < fvg_lower if direction < 0 else ifvg_close > fvg_upper
        )
        if inverted_bar["end"] != ifvg_available:
            raise ValueError(f"{event_id}: IFVG availability does not match source inverted bar close")
        if abs(inverted_bar["close"] - ifvg_close) > 1e-8:
            raise ValueError(f"{event_id}: IFVG close does not reconcile to source bar")
        if not ifvg_body_close:
            raise ValueError(f"{event_id}: IFVG body close did not invert the FVG boundary")
        if int(candidate["structural_ifvg_direction"]) != direction:
            raise ValueError(f"{event_id}: IFVG direction does not match sweep direction")

        pen_window = strategy_window(pen_bar["timestamp"].to_pydatetime())
        reclaim_window = strategy_window(reclaim_available.to_pydatetime())
        ifvg_window = strategy_window(ifvg_available.to_pydatetime())
        output.append({
            "event_id": event_id,
            "trading_date": trading_date,
            "level_name": level_name,
            "level_side": level_side,
            "level_price": level_price,
            "candidate_trade_direction": "short" if direction < 0 else "long",
            "penetration_bar_start_et": penetration_bar_start.isoformat(),
            "penetration_available_at_et": (penetration_bar_start + pd.Timedelta(minutes=1)).isoformat(),
            "penetration_window_by_availability": str(penetration["window"]),
            "penetration_open": pen_bar["open"],
            "penetration_high": pen_bar["high"],
            "penetration_low": pen_bar["low"],
            "penetration_close": pen_bar["close"],
            "penetration_excursion_points": round(
                pen_bar["high"] - level_price if level_side == "high" else level_price - pen_bar["low"], 4
            ),
            "penetration_close_outside_level": bool(pen_close_outside),
            "reclaim_bar_start_et": reclaim_bar_start.isoformat(),
            "reclaim_available_at_et": reclaim_available.isoformat(),
            "reclaim_window": reclaim_window,
            "reclaim_open": rec_bar["open"],
            "reclaim_high": rec_bar["high"],
            "reclaim_low": rec_bar["low"],
            "reclaim_close": rec_bar["close"],
            "reclaim_close_back_inside": _inside_close(level_side, rec_bar["close"], level_price),
            "reclaim_bar_itself_penetrates_level": _penetrates(level_side, rec_bar["high"], rec_bar["low"], level_price),
            "reclaim_bar_opened_inside": (
                rec_bar["open"] <= level_price if level_side == "high" else rec_bar["open"] >= level_price
            ),
            "reclaim_bar_is_same_candle_wick_and_close_inside": bool(
                same_bar
                and (rec_bar["open"] <= level_price if level_side == "high" else rec_bar["open"] >= level_price)
                and reclaim_geometry
            ),
            "same_bar_penetration_reclaim": same_bar,
            "penetration_to_reclaim_minutes": round(
                (reclaim_bar_start - penetration_bar_start).total_seconds() / 60.0, 2
            ),
            "penetration_to_reclaim_bars": int(reclaim["bar_index"]) - int(penetration["bar_index"]),
            "penetration_to_ifvg_minutes": round(
                (ifvg_available - (penetration_bar_start + pd.Timedelta(minutes=1))).total_seconds() / 60.0, 2
            ),
            "penetration_bar_close_outside": pen_close_outside,
            "ifvg_timeframe_minutes": timeframe,
            "fvg_created_bar_start_et": created_bar["start"].isoformat(),
            "fvg_created_available_at_et": created_bar["end"].isoformat(),
            "fvg_age_minutes_from_bar_start": round(
                (reclaim_available - created_bar["start"]).total_seconds() / 60.0, 2
            ),
            "fvg_age_minutes_at_reclaim": round(fvg_age_minutes, 2),
            "ifvg_available_at_et": ifvg_available.isoformat(),
            "reclaim_to_ifvg_minutes": round((ifvg_available - reclaim_available).total_seconds() / 60.0, 2),
            "ifvg_window": ifvg_window,
            "fvg_lower": fvg_lower,
            "fvg_upper": fvg_upper,
            "ifvg_inversion_close": ifvg_close,
            "ifvg_body_close_confirmed": ifvg_body_close,
            "candidate_target_name_proxy": str(candidate["candidate_target_name"]),
            "candidate_target_price_proxy": float(candidate["candidate_target_price"]),
            "fvg_path_count_geometric": int(candidate["fvg_path_count"]),
            "fvg_path_count_untouched_proxy": int(candidate["fvg_path_count_untouched"]),
            "fvg_path_count_not_fully_filled_proxy": int(candidate["fvg_path_count_not_fully_filled"]),
            "exactly_one_untouched_fvg_proxy": bool(candidate["exactly_one_untouched_fvg_on_path"]),
            "exactly_one_not_fully_filled_fvg_proxy": bool(candidate["exactly_one_not_fully_filled_fvg_on_path"]),
            "candidate_adjudication": "pending_manual_visual_and_source_review",
        })

    result = pd.DataFrame(output).sort_values(["trading_date", "reclaim_available_at_et", "ifvg_timeframe_minutes"])
    duplicate_groups = []
    group_cols = ["trading_date", "level_name", "level_price", "reclaim_available_at_et"]
    for keys, group in result.groupby(group_cols, dropna=False):
        if len(group) > 1:
            duplicate_groups.append({
                "trading_date": keys[0],
                "level_name": keys[1],
                "level_price": float(keys[2]),
                "reclaim_available_at_et": keys[3],
                "candidate_count": int(len(group)),
                "ifvg_timeframes_minutes": sorted(int(x) for x in group["ifvg_timeframe_minutes"]),
                "one_trade_per_window_means_one_opportunity": True,
            })

    delayed = result.loc[~result["same_bar_penetration_reclaim"]]
    report = {
        "status": "source_bar_geometry_verified_candidate_timing_audit_not_strategy_adjudication",
        "source_sessions": source_summary["trading_sessions"],
        "priority_candidates": int(len(result)),
        "unique_penetration_reclaim_events": int(result[group_cols].drop_duplicates().shape[0]),
        "same_bar_penetration_reclaims": int(result["same_bar_penetration_reclaim"].sum()),
        "delayed_reclaims": int(len(delayed)),
        "delayed_reclaim_details": delayed[[
            "trading_date", "penetration_available_at_et", "penetration_window_by_availability",
            "reclaim_available_at_et", "penetration_to_reclaim_minutes", "penetration_to_reclaim_bars",
        ]].to_dict(orient="records"),
        "ifvg_body_close_verified": int(result["ifvg_body_close_confirmed"].sum()),
        "duplicate_sweep_groups_across_timeframes": duplicate_groups,
        "fvg_created_more_than_60_minutes_before_reclaim": int((result["fvg_age_minutes_at_reclaim"] > 60).sum()),
        "fvg_created_after_reclaim": int((result["fvg_age_minutes_at_reclaim"] < 0).sum()),
        "exactly_one_untouched_fvg_proxy": int(result["exactly_one_untouched_fvg_proxy"].sum()),
        "candidate_rows": result.to_dict(orient="records"),
        "interpretation_limits": [
            "A reclaim candidate is an engineering definition (penetration followed by a close back inside), not a source-confirmed universal Fede sweep rule.",
            "The first penetration and later reclaim are now shown separately; a delayed reclaim is not automatically valid or invalid.",
            "The source does not define a universal maximum penetration-to-reclaim delay or FVG age; no candidate is rejected on an invented time threshold.",
            "FVG path counts and untouched/not-fully-filled flags are geometric engineering proxies, not proof that a single FVG is visually clear or is the correct POI.",
            "The 2026 strategy source still requires manual Daily Bias, HTF clarity, day suitability, POI, model sequence, target, entry, stop, break-even and risk review.",
            "Two September 25 timeframes refer to one liquidity event; they cannot become two trades in the same window.",
            "This audit verifies source-bar geometry and timestamps only. It creates no trade, backtest, P&L, live signal or money-real authorization.",
        ],
        "live_trading_authorized": False,
    }
    if not write_outputs:
        return report
    result.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")

    lines = [
        "# Fede B-2026 priority reclaim latency audit",
        "",
        "Date: 2026-11-29 | Seven visual-priority rows | Research QA only",
        "",
        f"- Priority candidates: {report['priority_candidates']}",
        f"- Unique penetration/reclaim events: {report['unique_penetration_reclaim_events']}",
        f"- Same-bar penetration/reclaims: {report['same_bar_penetration_reclaims']}",
        f"- Delayed reclaims: {report['delayed_reclaims']}",
        f"- IFVG body-close checks passed: {report['ifvg_body_close_verified']}/7",
        f"- FVG older than 60 minutes at reclaim: {report['fvg_created_more_than_60_minutes_before_reclaim']}/7",
        f"- FVG created after reclaim: {report['fvg_created_after_reclaim']}/7",
        f"- Exactly one untouched FVG proxy: {report['exactly_one_untouched_fvg_proxy']}/7",
        "",
        "| Date | Level | Penetration available ET | Reclaim available ET | Delay min | IFVG TF | FVG age start / available min | Geometric / untouched path FVGs |",
        "|---|---|---|---|---:|---:|---:|---:|",
    ]
    for row in report["candidate_rows"]:
        lines.append(
            f"| {row['trading_date']} | {row['level_name']} | {row['penetration_available_at_et'][11:16]} | "
            f"{row['reclaim_available_at_et'][11:16]} | {row['penetration_to_reclaim_minutes']:.0f} | "
            f"{row['ifvg_timeframe_minutes']}m | {row['fvg_age_minutes_from_bar_start']:.0f} / "
            f"{row['fvg_age_minutes_at_reclaim']:.0f} | "
            f"{row['fvg_path_count_geometric']} / {row['fvg_path_count_untouched_proxy']} |"
        )
    lines += [
        "",
        "## Duplicate liquidity event",
        "",
    ]
    if duplicate_groups:
        for group in duplicate_groups:
            lines.append(
                f"- {group['trading_date']} {group['reclaim_available_at_et']}: one {group['level_name']} "
                f"reclaim generated {group['candidate_count']} timeframe candidates "
                f"({group['ifvg_timeframes_minutes']}m). This is one liquidity event, not two independent trades."
            )
    else:
        lines.append("- No duplicate liquidity event across candidate timeframes.")
    lines += [
        "",
        "## Findings and limits",
        "",
        "- The existing visual marker called “sweep” is the reclaim availability time. The original penetration can occur earlier and must be shown separately to interpret freshness.",
        "- Delayed reclaims are exposed for manual source review; no maximum delay is specified by the primary source, so none is imposed here.",
        "- FVG age is reported two ways: from the third candle start (matching the existing chart label) and from its close/availability (causal age). The FVG is not knowable until the third candle closes. Old zones are flagged, not auto-rejected.",
        "- Geometric FVG counts are not visual clarity labels. The single-untouched count is a sensitivity only.",
        "- The September 25 5m and 15m candidates share the same PDH reclaim. The one-trade-per-window rule prevents treating them as two independent entries.",
        "- No manual labels were populated and no candidate was adjudicated.",
        "",
        "## Outputs",
        "",
        "- reports/fede_b2026_priority_reclaim_latency_audit_2026-11-29.csv",
        "- reports/fede_b2026_priority_reclaim_latency_audit_2026-11-29.json",
        "- Run: py -3 fede_b2026_priority_reclaim_latency_audit.py",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report


def main() -> None:
    print(json.dumps(audit_priority_candidates(), indent=2))


if __name__ == "__main__":
    main()
