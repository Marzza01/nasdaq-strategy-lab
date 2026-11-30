"""Alternative repeated penetration/reclaim-cycle audit for Fede liquidity levels.

The original event scanner records only the first penetration and first reclaim
per level/session. This independent scanner resets after each reclaim and can
expose later cycles that the baseline cannot see. It is a candidate-discovery
sensitivity, not a source-confirmed Fede sweep definition or trade backtest.
"""
from __future__ import annotations

import json
from time import perf_counter
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, time, timedelta
from pathlib import Path
from typing import Any

import pandas as pd

from fede_full_session_data import NY, ROOT, load_symbol
from fede_sweep_ifvg_confluence_audit import (
    audit_fvg_path,
    collect_ifvg_events,
    collect_timeframe_frames,
)

DERIVED = ROOT / "data" / "derived" / "fede_full_session"
REPORTS = ROOT / "reports"
LEVELS = {
    "prev_day_high": "high",
    "prev_day_low": "low",
    "prev_week_high": "high",
    "prev_week_low": "low",
}
WINDOWS = {
    "asia_0800_0930": (time(8, 0), time(9, 30)),
    "ny_am_0930_1100": (time(9, 30), time(11, 0)),
}
OUT_CSV = REPORTS / "fede_liquidity_event_cycles_132.csv"
OUT_MATCHES = REPORTS / "fede_liquidity_cycle_sweep_ifvg_matches_132.csv"
OUT_SELECTED = REPORTS / "fede_liquidity_cycle_one_trade_per_window_132.csv"
OUT_JSON = REPORTS / "fede_liquidity_event_cycle_audit_2026-11-29.json"
OUT_MD = ROOT / "FEDE_LIQUIDITY_EVENT_CYCLE_AUDIT_2026-11-29.md"


def _window(timestamp: datetime) -> str:
    local_time = timestamp.astimezone(NY).time().replace(tzinfo=None)
    for name, (start, end) in WINDOWS.items():
        if start <= local_time < end:
            return name
    return "outside_strategy_windows"


def scan_reclaim_cycles(
    bars: list[dict[str, Any]], level_name: str, level_price: float
) -> list[dict[str, Any]]:
    """Return every penetration -> first close-back-inside cycle for one level.

    High: approach from below, trade above, then close below.
    Low: approach from above, trade below, then close above.
    A cycle resets after reclaim, permitting later independent cycles.
    """
    if level_name not in LEVELS:
        raise ValueError(f"unsupported level: {level_name}")
    if not pd.notna(level_price):
        return []
    if not bars:
        return []
    side = LEVELS[level_name]
    level = float(level_price)
    active: dict[str, Any] | None = None
    previous_close: float | None = None
    output: list[dict[str, Any]] = []

    for index, row in enumerate(bars):
        timestamp = row.get("timestamp")
        if not isinstance(timestamp, datetime) or timestamp.tzinfo is None:
            raise ValueError("each bar timestamp must be timezone-aware")
        o, h, l, c = (float(row[key]) for key in ("open", "high", "low", "close"))
        if not (l <= min(o, c) <= max(o, c) <= h):
            raise ValueError("invalid OHLC relationship")
        intersects = l <= level <= h

        if side == "high":
            approached_from_inside = o <= level or (
                previous_close is not None and previous_close <= level
            )
            penetrates_now = intersects and h > level and approached_from_inside
            close_back_inside = c < level
            excursion = max(0.0, h - level)
        else:
            approached_from_inside = o >= level or (
                previous_close is not None and previous_close >= level
            )
            penetrates_now = intersects and l < level and approached_from_inside
            close_back_inside = c > level
            excursion = max(0.0, level - l)

        if active is None and penetrates_now:
            active = {
                "penetration_index": index,
                "penetration_timestamp": timestamp,
                "penetration_open": o,
                "penetration_high": h,
                "penetration_low": l,
                "penetration_close": c,
                "max_excursion_points": excursion,
            }
        elif active is not None:
            active["max_excursion_points"] = max(
                float(active["max_excursion_points"]), excursion
            )

        if active is not None and close_back_inside:
            penetration_timestamp = active["penetration_timestamp"]
            available = timestamp + timedelta(minutes=1)
            output.append({
                "level_name": level_name,
                "level_side": side,
                "level_price": level,
                "event_type": "reclaim_candidate",
                "trading_date": str(row["trading_date"]),
                "bar_start_et": timestamp.isoformat(),
                "available_at_et": available.isoformat(),
                "window": _window(available),
                "bar_index": index,
                "open": o,
                "high": h,
                "low": l,
                "close": c,
                "close_offset_points": round(c - level, 4),
                "penetration_bar_index": int(active["penetration_index"]),
                "penetration_bar_start_et": penetration_timestamp.isoformat(),
                "penetration_available_at_et": (
                    penetration_timestamp + timedelta(minutes=1)
                ).isoformat(),
                "bars_since_penetration": index - int(active["penetration_index"]),
                "minutes_since_penetration": round(
                    (timestamp - penetration_timestamp).total_seconds() / 60.0, 2
                ),
                "same_bar_as_penetration": index == int(active["penetration_index"]),
                "penetration_open": float(active["penetration_open"]),
                "penetration_high": float(active["penetration_high"]),
                "penetration_low": float(active["penetration_low"]),
                "penetration_close": float(active["penetration_close"]),
                "penetration_max_excursion_points": round(
                    float(active["max_excursion_points"]), 4
                ),
                "reclaim_close_back_inside": True,
            })
            active = None

        previous_close = c

    return output


def build_cycle_event_log() -> pd.DataFrame:
    mnq, _ = load_symbol("MNQ")
    mnq["trading_date"] = mnq["trading_date"].astype(str)
    daily = pd.read_parquet(DERIVED / "MNQ_daily_context.parquet")
    daily["trading_date"] = daily["trading_date"].astype(str)
    grouped = {day: group.sort_values("timestamp_local") for day, group in mnq.groupby("trading_date")}
    rows: list[dict[str, Any]] = []

    for context in daily.itertuples(index=False):
        day = str(context.trading_date)
        frame = grouped.get(day)
        if frame is None:
            continue
        bars = [
            {
                "trading_date": day,
                "timestamp": row.timestamp_local.to_pydatetime(),
                "open": float(row.open),
                "high": float(row.high),
                "low": float(row.low),
                "close": float(row.close),
                "volume": int(row.volume),
            }
            for row in frame.itertuples(index=False)
        ]
        for level_name in LEVELS:
            value = getattr(context, level_name, None)
            if value is None or pd.isna(value):
                continue
            cycles = scan_reclaim_cycles(bars, level_name, float(value))
            for event in cycles:
                if event["window"] == "outside_strategy_windows":
                    continue
                event.update({
                    "prev_day_high": float(context.prev_day_high) if pd.notna(context.prev_day_high) else None,
                    "prev_day_low": float(context.prev_day_low) if pd.notna(context.prev_day_low) else None,
                    "prev_week_high": float(context.prev_week_high) if pd.notna(context.prev_week_high) else None,
                    "prev_week_low": float(context.prev_week_low) if pd.notna(context.prev_week_low) else None,
                })
                rows.append(event)
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows).sort_values(
        ["trading_date", "available_at_et", "level_name", "bar_index"]
    ).reset_index(drop=True)


def _ifvg_event_key(event: dict[str, Any]) -> tuple[str, int, int, int]:
    return (
        str(event["trading_date"]),
        int(event["timeframe"]),
        int(event["created_index"]),
        int(event["inverted_index"]),
    )


def match_sweeps_to_ifvg_fast(sweeps: pd.DataFrame, ifvgs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Equivalent greedy one-to-one matcher using grouped sorted IFVGs + binary search.

    The reference implementation scans every IFVG for every sweep. This version
    preserves the same ordering and strict-after semantics but avoids O(S*I)
    full-list filtering on large repeated-cycle candidate sets.
    """
    if sweeps.empty or not ifvgs:
        return []
    candidates = sweeps.loc[sweeps["event_type"] == "reclaim_candidate"].copy()
    if "available_at_et" in candidates.columns:
        candidates["available_at"] = candidates["available_at_et"].map(
            lambda value: pd.Timestamp(value).to_pydatetime()
        )
    elif "timestamp_et" in candidates.columns:
        candidates["available_at"] = candidates["timestamp_et"].map(
            lambda value: pd.Timestamp(value).to_pydatetime() + timedelta(minutes=1)
        )
    else:
        raise ValueError("sweep event log needs available_at_et or timestamp_et")
    candidates["window"] = candidates["available_at"].map(_window)
    candidates = candidates.loc[candidates["window"].isin(WINDOWS.keys())].copy()
    candidates = candidates.sort_values(
        ["available_at", "trading_date", "level_name"]
    ).reset_index(drop=True)

    grouped: dict[tuple[str, str, int], list[dict[str, Any]]] = defaultdict(list)
    for event in ifvgs:
        key = (
            str(event["trading_date"]),
            str(event["window"]),
            int(event["direction"]),
        )
        grouped[key].append(event)
    times_by_group: dict[tuple[str, str, int], list[datetime]] = {}
    for key, events in grouped.items():
        events.sort(key=lambda x: (
            x["available_at"], str(x["trading_date"]),
            int(x["created_index"]), int(x["inverted_index"]),
        ))
        times_by_group[key] = [event["available_at"] for event in events]

    pointers: dict[tuple[str, str, int], int] = {}
    used_ifvg_keys: set[tuple[str, int, int, int]] = set()
    matches: list[dict[str, Any]] = []

    for sweep in candidates.itertuples(index=False):
        direction = -1 if sweep.level_side == "high" else 1
        group_key = (str(sweep.trading_date), str(sweep.window), direction)
        events = grouped.get(group_key, [])
        if not events:
            continue
        start = bisect_right(times_by_group[group_key], sweep.available_at)
        index = max(pointers.get(group_key, 0), start)
        while index < len(events) and _ifvg_event_key(events[index]) in used_ifvg_keys:
            index += 1
        if index >= len(events):
            pointers[group_key] = len(events)
            continue

        event = events[index]
        event_key = _ifvg_event_key(event)
        used_ifvg_keys.add(event_key)
        pointers[group_key] = index + 1

        if direction > 0:
            target_options = [
                (name, getattr(sweep, name, None))
                for name in ("prev_day_high", "prev_week_high")
            ]
            eligible_targets = [
                (name, float(value)) for name, value in target_options
                if value is not None and pd.notna(value)
                and float(value) > float(event["inversion_close"])
            ]
            target_name, target_price = (
                min(eligible_targets, key=lambda item: item[1])
                if eligible_targets else (None, None)
            )
        else:
            target_options = [
                (name, getattr(sweep, name, None))
                for name in ("prev_day_low", "prev_week_low")
            ]
            eligible_targets = [
                (name, float(value)) for name, value in target_options
                if value is not None and pd.notna(value)
                and float(value) < float(event["inversion_close"])
            ]
            target_name, target_price = (
                max(eligible_targets, key=lambda item: item[1])
                if eligible_targets else (None, None)
            )

        matches.append({
            "trading_date": str(sweep.trading_date),
            "level_name": sweep.level_name,
            "level_price": float(sweep.level_price),
            "sweep_direction": direction,
            "window": sweep.window,
            "sweep_available_at": sweep.available_at.isoformat(),
            "ifvg_available_at": event["available_at"].isoformat(),
            "ifvg_timeframe_minutes": event["timeframe"],
            "ifvg_created_index": event["created_index"],
            "ifvg_inverted_index": event["inverted_index"],
            "same_bar_close": False,
            "minutes_after_sweep": (
                event["available_at"] - sweep.available_at
            ).total_seconds() / 60,
            "fvg_lower": event["fvg_lower"],
            "fvg_upper": event["fvg_upper"],
            "inversion_close": event["inversion_close"],
            "candidate_target_name": target_name,
            "candidate_target_price": target_price,
            "candidate_target_distance_points": (
                abs(float(target_price) - float(event["inversion_close"]))
                if target_price is not None else None
            ),
        })
    return matches


def _match_key(row: Any) -> tuple[str, str, float, str, str]:
    return (
        str(row["trading_date"]),
        str(row["level_name"]),
        round(float(row["level_price"]), 6),
        str(row["sweep_available_at"]),
        str(row["ifvg_available_at"]),
    )


def select_one_per_window(matches: list[dict[str, Any]] | pd.DataFrame) -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    """Select earliest IFVG confirmation per date/window; reject exact-time ties.

    First collapse multiple IFVG timeframes for the same penetration/reclaim event.
    This is a chronological, outcome-blind candidate selection policy only.
    """
    frame = matches.copy() if isinstance(matches, pd.DataFrame) else pd.DataFrame(matches)
    if frame.empty:
        return pd.DataFrame(), []
    required = {"trading_date", "window", "level_name", "level_price",
                "sweep_available_at", "ifvg_available_at", "ifvg_timeframe_minutes"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"matches missing required selection fields: {missing}")
    frame["sweep_available_at"] = pd.to_datetime(
        frame["sweep_available_at"], utc=True
    ).dt.tz_convert("America/New_York")
    frame["ifvg_available_at"] = pd.to_datetime(
        frame["ifvg_available_at"], utc=True
    ).dt.tz_convert("America/New_York")
    event_key = ["trading_date", "window", "level_name", "level_price", "sweep_available_at"]
    frame = frame.sort_values(["ifvg_available_at", "ifvg_timeframe_minutes"])
    unique_events = frame.drop_duplicates(event_key, keep="first")
    selected = []
    ties = []
    for (day, window), group in unique_events.groupby(["trading_date", "window"], sort=True):
        first_time = group["ifvg_available_at"].min()
        earliest = group.loc[group["ifvg_available_at"] == first_time]
        if len(earliest) == 1:
            selected.append(earliest.iloc[0].to_dict())
        else:
            ties.append({
                "trading_date": str(day),
                "window": str(window),
                "ifvg_available_at": first_time.isoformat(),
                "tied_candidates": int(len(earliest)),
                "policy": "reject_all_exact_time_ties",
            })
    return pd.DataFrame(selected), ties


def run_audit() -> dict[str, Any]:
    audit_started = perf_counter()
    cycle_log = build_cycle_event_log()
    baseline_log = pd.read_parquet(DERIVED / "MNQ_liquidity_level_events.parquet")
    baseline_reclaims = baseline_log.loc[
        (baseline_log["event_type"] == "reclaim_candidate")
        & baseline_log["window"].isin(WINDOWS.keys())
    ].copy()
    baseline_key_columns = ["trading_date", "level_name", "level_price", "available_at_et"]
    cycle_key_columns = ["trading_date", "level_name", "level_price", "available_at_et"]
    baseline_keys = {
        (str(row[0]), str(row[1]), round(float(row[2]), 6), str(row[3]))
        for row in baseline_reclaims[baseline_key_columns].itertuples(index=False, name=None)
    }
    cycle_keys = {
        (str(row[0]), str(row[1]), round(float(row[2]), 6), str(row[3]))
        for row in cycle_log[cycle_key_columns].itertuples(index=False, name=None)
    }
    preserved_baseline_events = len(baseline_keys & cycle_keys)
    missing_baseline_events = len(baseline_keys - cycle_keys)
    cycle_log.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

    frames, columns = collect_timeframe_frames()
    ifvgs_by_tf = collect_ifvg_events(frames)
    match_rows: list[dict[str, Any]] = []
    baseline_match_rows: list[dict[str, Any]] = []
    per_tf: dict[str, Any] = {}
    for timeframe in (1, 5, 15):
        old = pd.read_parquet(DERIVED / f"MNQ_sweep_ifvg_matches_{timeframe}m.parquet")
        baseline_match_rows.extend(old.to_dict("records"))
        new_matches = match_sweeps_to_ifvg_fast(cycle_log, ifvgs_by_tf[timeframe])
        new_matches = audit_fvg_path(
            new_matches, frames[timeframe], timeframe, columns[timeframe][0]
        )
        new_frame = pd.DataFrame(new_matches)
        old_keys = {_match_key(row) for row in old.to_dict("records")}
        new_keys = {_match_key(row) for row in new_matches}
        additions = new_keys - old_keys
        for row in new_matches:
            row["candidate_generation"] = "repeated_cycle_diagnostic"
            row["is_new_vs_first_reclaim_baseline"] = _match_key(row) in additions
            match_rows.append(row)
        per_tf[f"{timeframe}m"] = {
            "baseline_strict_matches": int(len(old)),
            "repeated_cycle_strict_matches": int(len(new_frame)),
            "new_matches_vs_baseline": int(len(additions)),
            "repeated_cycle_matched_sessions": int(new_frame["trading_date"].nunique()) if not new_frame.empty else 0,
            "new_matches_with_target_proxy": int(new_frame["candidate_target_price"].notna().sum()) if not new_frame.empty else 0,
            "new_matches_with_exactly_one_untouched_fvg_proxy": int(
                new_frame["exactly_one_untouched_fvg_on_path"].fillna(False).sum()
            ) if not new_frame.empty else 0,
        }
    matches = pd.DataFrame(match_rows)
    if not matches.empty:
        matches.to_csv(OUT_MATCHES, index=False, encoding="utf-8-sig")
    else:
        OUT_MATCHES.write_text("", encoding="utf-8")

    selected, tie_windows = select_one_per_window(matches)
    baseline_selected, baseline_ties = select_one_per_window(baseline_match_rows)
    if not selected.empty:
        selected.to_csv(OUT_SELECTED, index=False, encoding="utf-8-sig")
    else:
        OUT_SELECTED.write_text("", encoding="utf-8")

    cycle_reclaims = cycle_log.loc[cycle_log["window"].isin(WINDOWS.keys())]
    source_sessions = int(pd.read_parquet(DERIVED / "MNQ_daily_context.parquet")["trading_date"].astype(str).nunique())
    summary = {
        "status": "alternative_repeated_penetration_reclaim_cycle_sensitivity_not_strategy_backtest",
        "instrument": "MNQ",
        "matching_engine": "grouped_sorted_ifvg_buckets_with_bisect_right_strict_after_one_to_one",
        "source_sessions": source_sessions,
        "sessions_with_repeated_cycle_reclaims": int(cycle_reclaims["trading_date"].nunique()),
        "baseline_first_reclaim_events_in_windows": int(len(baseline_reclaims)),
        "repeated_cycle_reclaim_events_in_windows": int(len(cycle_reclaims)),
        "additional_reclaim_cycles_vs_baseline": int(len(cycle_reclaims) - len(baseline_reclaims)),
        "baseline_reclaim_events_preserved_in_cycle_scanner": int(preserved_baseline_events),
        "baseline_reclaim_events_missing_from_cycle_scanner": int(missing_baseline_events),
        "baseline_reclaim_sessions": int(baseline_reclaims["trading_date"].nunique()),
        "repeated_cycle_reclaim_sessions": int(cycle_reclaims["trading_date"].nunique()),
        "cycles_with_same_bar_penetration_reclaim": int(cycle_reclaims["same_bar_as_penetration"].sum()),
        "cycles_with_delayed_reclaim": int((~cycle_reclaims["same_bar_as_penetration"]).sum()),
        "cycle_count_by_level": {
            str(k): int(v) for k, v in cycle_reclaims["level_name"].value_counts().sort_index().items()
        },
        "cycle_count_by_window": {
            str(k): int(v) for k, v in cycle_reclaims["window"].value_counts().sort_index().items()
        },
        "strict_ifvg_matches_by_timeframe": per_tf,
        "unique_reclaim_events_with_ifvg_across_timeframes": int(
            matches[["trading_date", "window", "level_name", "level_price", "sweep_available_at"]]
            .drop_duplicates().shape[0]
        ) if not matches.empty else 0,
        "windows_with_ifvg_candidate": int(
            matches[["trading_date", "window"]].drop_duplicates().shape[0]
        ) if not matches.empty else 0,
        "one_trade_per_window_policy": "collapse timeframe duplicates for the same reclaim; take earliest IFVG confirmation in each date/window; reject all exact-time ties",
        "one_trade_per_window_selected": int(len(selected)),
        "one_trade_per_window_tie_windows_rejected": int(len(tie_windows)),
        "one_trade_per_window_tie_details": tie_windows,
        "baseline_one_trade_per_window_selected": int(len(baseline_selected)),
        "baseline_one_trade_per_window_tie_windows_rejected": int(len(baseline_ties)),
        "additional_one_trade_per_window_candidates_vs_baseline": int(len(selected) - len(baseline_selected)),
        "selected_by_window": {
            str(k): int(v) for k, v in selected["window"].value_counts().sort_index().items()
        } if not selected.empty else {},
        "selected_by_ifvg_timeframe": {
            str(k): int(v) for k, v in selected["ifvg_timeframe_minutes"].value_counts().sort_index().items()
        } if not selected.empty else {},
        "dates_with_selected_candidate": int(selected["trading_date"].nunique()) if not selected.empty else 0,
        "source_sessions_without_selected_candidate": source_sessions - (
            int(selected["trading_date"].nunique()) if not selected.empty else 0
        ),
        "outputs": [
            str(OUT_CSV.relative_to(ROOT)),
            str(OUT_MATCHES.relative_to(ROOT)),
            str(OUT_SELECTED.relative_to(ROOT)),
        ],
        "limitations": [
            "This alternative scanner uses the same candidate PDH/PDL/PWH/PWL levels and penetration/close-back-inside proxy as the baseline.",
            "The only changed rule is that a new penetration/reclaim cycle can start after a prior reclaim; this is a sensitivity, not a source-confirmed Fede rule.",
            "The one-to-one IFVG matcher is greedy per timeframe; the same market event can still appear in multiple timeframes.",
            "More candidate matches do not mean more valid setups or positive expectancy.",
            "No Daily Bias, day quality, HTF clarity, POI, complete liquidity map, entry, stop, target execution, fees, slippage, P&L or broker is simulated.",
            "The 2026 strategy source must adjudicate whether delayed reclaim cycles and repeated sweeps are valid.",
        ],
        "live_trading_authorized": False,
    }
    summary["full_audit_wall_seconds"] = round(perf_counter() - audit_started, 2)
    OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    lines = [
        "# Fede liquidity repeated-cycle audit",
        "",
        "Date: 2026-11-29 | Alternative candidate-generation sensitivity only",
        "",
        f"- Source sessions: {summary['source_sessions']}",
        f"- Matcher: {summary['matching_engine']}",
        f"- Full audit runtime seconds: {summary['full_audit_wall_seconds']}",
        f"- Sessions with at least one repeated-cycle reclaim: {summary['sessions_with_repeated_cycle_reclaims']}",
        f"- Baseline first-reclaim candidates in windows: {summary['baseline_first_reclaim_events_in_windows']}",
        f"- Repeated-cycle reclaim candidates in windows: {summary['repeated_cycle_reclaim_events_in_windows']}",
        f"- Baseline events preserved / missing: {summary['baseline_reclaim_events_preserved_in_cycle_scanner']} / {summary['baseline_reclaim_events_missing_from_cycle_scanner']}",
        f"- Additional cycles: {summary['additional_reclaim_cycles_vs_baseline']}",
        f"- Sessions with at least one baseline/repeated-cycle reclaim: {summary['baseline_reclaim_sessions']} / {summary['sessions_with_repeated_cycle_reclaims']}",
        f"- Same-bar / delayed cycles: {summary['cycles_with_same_bar_penetration_reclaim']} / {summary['cycles_with_delayed_reclaim']}",
        f"- Unique reclaim events with IFVG across timeframes: {summary['unique_reclaim_events_with_ifvg_across_timeframes']}",
        f"- Date/windows with an IFVG candidate: {summary['windows_with_ifvg_candidate']}",
        f"- One-trade-per-window selected candidates: {summary['one_trade_per_window_selected']}",
        f"- Exact-time tie windows rejected: {summary['one_trade_per_window_tie_windows_rejected']}",
        f"- Baseline one-trade-per-window selected: {summary['baseline_one_trade_per_window_selected']}",
        f"- Additional selected windows vs baseline: {summary['additional_one_trade_per_window_candidates_vs_baseline']}",
        "",
        "| IFVG timeframe | Baseline matches | Repeated-cycle matches | New matches |",
        "|---|---:|---:|---:|",
    ]
    for timeframe, values in per_tf.items():
        lines.append(
            f"| {timeframe} | {values['baseline_strict_matches']} | "
            f"{values['repeated_cycle_strict_matches']} | {values['new_matches_vs_baseline']} |"
        )
    lines += ["", "## One-trade-per-window selection", ""]
    lines.append(
        "The selector collapses the same sweep represented in multiple IFVG timeframes, then chooses the earliest IFVG confirmation in each trading-date/window. Exact-time ties are rejected rather than ranked by outcome."
    )
    lines.append("")
    lines.append(f"- Selected: {summary['one_trade_per_window_selected']}")
    lines.append(f"- Baseline selected under the same policy: {summary['baseline_one_trade_per_window_selected']}")
    lines.append(f"- Additional candidates vs baseline: {summary['additional_one_trade_per_window_candidates_vs_baseline']}")
    lines.append("")
    lines += ["", "## Candidate cycles by level", ""]
    lines.extend(f"- {key}: {value}" for key, value in summary["cycle_count_by_level"].items())
    lines += ["", "## Limitations", ""]
    lines.extend(f"- {value}" for value in summary["limitations"])
    lines += [
        "",
        "No model parameter was optimized. No candidate is treated as a trade. Existing first-reclaim baseline files are not overwritten.",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    print(json.dumps(run_audit(), indent=2))


if __name__ == "__main__":
    main()
