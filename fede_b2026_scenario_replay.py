"""Offline bridge from manually validated Fede B-2026 specs to MNQ 1m replay.

No signal adjudication, inferred prices, broker connectivity, or live routing.
Only rows explicitly marked ready_for_scenario_replay are considered.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

from fede_2026_rules import NEW_YORK, WINDOWS as RULE_WINDOWS
from fede_b2026_execution_spec import (
    read_csv, validate_execution_row, price_ticks, WINDOWS as EXEC_WINDOWS,
)
from fede_b2026_bracket_replay import Bar, Bracket, replay_bracket

ROOT = Path(__file__).resolve().parent
DEFAULT_SPECS = ROOT / "reports" / "fede_b2026_execution_template_423.csv"
DEFAULT_DATA = ROOT / "data" / "multialphas_sample" / "MNQ_1m_sample.csv"
DEFAULT_OUTPUT = ROOT / "reports" / "fede_b2026_scenario_replay_423.csv"
DEFAULT_REPORT = ROOT / "reports" / "fede_b2026_scenario_replay_423.json"
REQUIRED_DATA_COLUMNS = {"timestamp", "open", "high", "low", "close", "volume"}
MINUTE = timedelta(minutes=1)


def load_market_data(path: Path) -> tuple[pd.DataFrame, dict]:
    """Load and validate source MNQ 1m bar-start OHLCV data."""
    if not path.is_file():
        raise FileNotFoundError(path)
    frame = pd.read_csv(path)
    missing = sorted(REQUIRED_DATA_COLUMNS - set(frame.columns))
    if missing:
        raise ValueError(f"MNQ source is missing columns: {missing}")
    if frame.empty:
        raise ValueError("MNQ source contains no bars")
    frame = frame.loc[:, ["timestamp", "open", "high", "low", "close", "volume"]].copy()
    parsed = pd.to_datetime(frame["timestamp"], utc=True, errors="raise")
    if parsed.isna().any():
        raise ValueError("MNQ source contains null timestamps")
    if not bool((parsed == parsed.dt.floor("min")).all()):
        raise ValueError("MNQ source timestamps must be minute-aligned")
    frame["timestamp_local"] = parsed.dt.tz_convert(NEW_YORK)
    for field in ("open", "high", "low", "close", "volume"):
        frame[field] = pd.to_numeric(frame[field], errors="raise")
    if frame[["open", "high", "low", "close", "volume"]].isna().any().any():
        raise ValueError("MNQ source contains null OHLCV cells")
    if frame[["open", "high", "low", "close", "volume"]].isin([float("inf"), float("-inf")]).any().any():
        raise ValueError("MNQ source contains nonfinite OHLCV cells")
    if (frame[["open", "high", "low", "close"]] <= 0).any().any():
        raise ValueError("MNQ source contains nonpositive prices")
    if frame["timestamp_local"].duplicated().any():
        raise ValueError("MNQ source contains duplicate timestamps")
    if not frame["timestamp_local"].is_monotonic_increasing:
        raise ValueError("MNQ source timestamps are not chronological")
    valid = (
        (frame["low"] <= frame["open"])
        & (frame["low"] <= frame["close"])
        & (frame["high"] >= frame["open"])
        & (frame["high"] >= frame["close"])
        & (frame["low"] <= frame["high"])
        & (frame["volume"] >= 0)
    )
    if not bool(valid.all()):
        raise ValueError(f"MNQ source contains {int((~valid).sum())} invalid OHLCV rows")
    for field in ("open", "high", "low", "close"):
        ticks = frame[field] / 0.25
        if not bool(((ticks - ticks.round()).abs() <= 1e-7).all()):
            raise ValueError(f"MNQ source contains off-tick prices in {field}")
    return frame, {
        "status": "PASS",
        "rows": int(len(frame)),
        "first_local": frame["timestamp_local"].iloc[0].isoformat(),
        "last_local": frame["timestamp_local"].iloc[-1].isoformat(),
        "duplicate_timestamps": 0,
        "invalid_ohlcv_rows": 0,
        "off_tick_ohlc_values": 0,
        "timestamp_convention": "UTC bar start, converted to America/New_York",
    }


def build_market_index(frame: pd.DataFrame) -> tuple[dict[datetime, Bar], dict[tuple[str, str], list[Bar]], dict]:
    """Index bars by exact local timestamp and verify all strategy windows."""
    required = {"timestamp_local", "open", "high", "low", "close"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"normalized market frame is missing columns: {missing}")
    bar_by_time: dict[datetime, Bar] = {}
    for item in frame.itertuples(index=False):
        raw_ts = getattr(item, "timestamp_local")
        if pd.isna(raw_ts) or getattr(raw_ts, "nanosecond", 0):
            raise ValueError("market timestamps must be timezone-aware and minute-aligned")
        ts = raw_ts.to_pydatetime() if hasattr(raw_ts, "to_pydatetime") else raw_ts
        if not isinstance(ts, datetime) or ts.utcoffset() is None or ts.second or ts.microsecond:
            raise ValueError("market timestamps must be timezone-aware and minute-aligned")
        if ts in bar_by_time:
            raise ValueError(f"duplicate MNQ minute bar: {ts.isoformat()}")
        prices = [price_ticks(getattr(item, name), name) for name in ("open", "high", "low", "close")]
        o, h, l, c = (value[1] for value in prices)
        if not l <= min(o, c) <= max(o, c) <= h:
            raise ValueError("invalid OHLC geometry in normalized market frame")
        bar_by_time[ts] = Bar(ts, *(value[0] for value in prices))

    # The source is a CME Globex full-session series: bars at/after 18:00 ET
    # belong to the following trading date. Asia/NY-AM windows are daytime
    # bars and therefore index against that trading date's local calendar date.
    dates = sorted({
        local.date() + timedelta(days=1) if local.hour >= 18 else local.date()
        for ts in bar_by_time
        for local in (ts.astimezone(NEW_YORK),)
    })
    session_index: dict[tuple[str, str], list[Bar]] = {}
    incomplete = []
    for trading_day in dates:
        day_key = trading_day.isoformat()
        for window_name, (start_time, end_time) in RULE_WINDOWS.items():
            start = datetime.combine(trading_day, start_time, tzinfo=NEW_YORK)
            end = datetime.combine(trading_day, end_time, tzinfo=NEW_YORK)
            expected_count = int((end - start).total_seconds() // 60)
            bars = [bar_by_time.get(start + i * MINUTE) for i in range(expected_count)]
            if any(bar is None for bar in bars):
                missing_times = [
                    (start + i * MINUTE).isoformat()
                    for i, bar in enumerate(bars) if bar is None
                ]
                incomplete.append({
                    "trading_date": day_key, "window": window_name,
                    "missing_count": len(missing_times), "first_missing": missing_times[:3],
                })
            else:
                session_index[(day_key, window_name)] = bars
    return bar_by_time, session_index, {
        "trading_dates": len(dates),
        "complete_strategy_windows": len(session_index),
        "incomplete_strategy_windows": incomplete,
    }


def _parse_timestamp(value: str, field: str) -> datetime:
    try:
        result = datetime.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be an ISO-8601 timestamp") from exc
    if result.tzinfo is None or result.second or result.microsecond:
        raise ValueError(f"{field} must be timezone-aware and minute-aligned")
    return result


def _event_parts(row: dict[str, str]) -> tuple[str, str]:
    parts = (row.get("event_id") or "").split("|")
    if len(parts) != 3:
        raise ValueError("event_id must contain date, window and unique event key")
    if parts[1] not in EXEC_WINDOWS:
        raise ValueError(f"unsupported strategy window in event_id: {parts[1]}")
    if (row.get("trading_date") or "").strip() != parts[0]:
        raise ValueError("trading_date differs from immutable event_id date")
    if (row.get("window") or "").strip() != parts[1]:
        raise ValueError("window differs from immutable event_id window")
    return parts[0], EXEC_WINDOWS[parts[1]]


def _entry_reference(
    row: dict[str, str],
    candidate: datetime,
    entry_time: datetime,
    current_bar: Bar,
    bar_by_time: dict[datetime, Bar],
) -> tuple[float, str]:
    mode = (row.get("entry_mode") or "").strip()
    reference, reference_ticks = price_ticks(row.get("entry_price", ""), "entry_price")
    prior_bar = bar_by_time.get(entry_time - MINUTE)

    if mode == "inversion_close":
        if entry_time != candidate:
            raise ValueError("inversion_close must be timestamped at IFVG availability")
        if prior_bar is None:
            raise ValueError("prior 1m bar is unavailable to verify inversion-close fill")
        _, expected_ticks = price_ticks(prior_bar.close, "prior_bar_close")
        if reference_ticks != expected_ticks:
            raise ValueError("entry_price does not match the prior 1m close at IFVG inversion")
        return reference, "prior_1m_close_verified"

    if mode == "next_bar_open_assumption":
        if entry_time != candidate + MINUTE:
            raise ValueError("next-bar entry must occur one minute after IFVG availability")
        _, expected_ticks = price_ticks(current_bar.open, "entry_bar_open")
        if reference_ticks != expected_ticks:
            raise ValueError("entry_price does not match the next 1m bar open")
        return reference, "next_1m_bar_open_verified_research_assumption"

    if mode == "retest":
        if entry_time <= candidate:
            raise ValueError("retest entry must occur after IFVG availability")
        matches = []
        _, open_ticks = price_ticks(current_bar.open, "entry_bar_open")
        if reference_ticks == open_ticks:
            matches.append("entry_bar_open")
        if prior_bar is not None:
            _, close_ticks = price_ticks(prior_bar.close, "prior_bar_close")
            if reference_ticks == close_ticks:
                matches.append("prior_bar_close")
        if not matches:
            raise ValueError(
                "retest fill is intrabar or unverified by minute-boundary prices; "
                "tick/10-second execution data is required"
            )
        return reference, "retest_boundary_verified:" + "+".join(matches)

    raise ValueError(f"unsupported entry_mode: {mode}")


def _replay_execution_row(
    row: dict[str, str],
    bar_by_time: dict[datetime, Bar],
    session_index: dict[tuple[str, str], list[Bar]],
) -> dict:
    """Validate one explicit execution spec and replay its verified 1m path."""
    validated = validate_execution_row(row)
    if validated["status"] != "spec_validated_for_scenario_replay":
        return {
            "event_id": row.get("event_id", ""),
            "status": "blocked_invalid_execution_spec",
            "errors": validated["errors"],
            "historical_replay_executed": False,
        }

    day_key, window_name = _event_parts(row)
    candidate = _parse_timestamp(row["candidate_timestamp"], "candidate_timestamp")
    entry_time = _parse_timestamp(row["entry_timestamp"], "entry_timestamp")
    if candidate.isoformat() != (row.get("ifvg_available_at") or "").strip():
        raise ValueError("candidate timestamp does not match immutable IFVG availability")
    if candidate.astimezone(NEW_YORK).date().isoformat() != day_key:
        raise ValueError("candidate timestamp date does not match event_id")
    if entry_time.astimezone(NEW_YORK).date().isoformat() != day_key:
        raise ValueError("entry timestamp date does not match event_id")
    if entry_time.astimezone(NEW_YORK).time().replace(tzinfo=None) < RULE_WINDOWS[window_name][0]:
        raise ValueError("entry timestamp precedes strategy window")
    if entry_time.astimezone(NEW_YORK).time().replace(tzinfo=None) >= RULE_WINDOWS[window_name][1]:
        raise ValueError("entry timestamp is outside strategy window")

    current_bar = bar_by_time.get(entry_time)
    if current_bar is None:
        raise ValueError("no 1m bar starts at the explicit entry timestamp")
    session_bars = session_index.get((day_key, window_name))
    if session_bars is None:
        raise ValueError("the complete 90-minute strategy window is not available")
    bars = [bar for bar in session_bars if bar.start >= entry_time]
    if not bars or bars[0].start != entry_time:
        raise ValueError("replay path does not start exactly at the entry timestamp")

    entry_reference, entry_source = _entry_reference(
        row, candidate, entry_time, current_bar, bar_by_time
    )
    side = 1 if row["trade_direction"].strip() == "long" else -1
    break_even_mode = row["break_even_mode"].strip()
    be_time = None
    be_price = None
    if break_even_mode == "first_intermediate_swing_manual":
        be_time = _parse_timestamp(
            row["break_even_trigger_timestamp"], "break_even_trigger_timestamp"
        )
        be_price = float(row["break_even_trigger_price"])

    plan = Bracket(
        available_at=entry_time,
        side=side,
        stop=float(row["stop_price"]),
        target=float(row["target_price"]),
        slippage_ticks_per_side=int(row["slippage_ticks_per_side"]),
        commission_round_trip_usd=float(row["commission_round_trip_usd"]),
        break_even_trigger_at=be_time,
        break_even_trigger_price=be_price,
        entry_reference_price=entry_reference,
        contracts=validated["sizing"]["contracts"],
    )
    replay = replay_bracket(plan, bars)
    return {
        "event_id": row["event_id"],
        "status": replay["status"],
        "entry_mode": row["entry_mode"],
        "entry_reference_source": entry_source,
        "entry_reference_price": entry_reference,
        "execution_spec_status": validated["status"],
        "break_even_classification": validated["break_even_classification"],
        "risk_budget_usd": validated["sizing"]["risk_budget_usd"],
        "estimated_risk_per_contract_usd": validated["sizing"]["estimated_risk_per_contract_usd"],
        "estimated_total_risk_usd": validated["sizing"]["estimated_total_risk_usd"],
        "unused_risk_budget_usd": validated["sizing"]["unused_risk_budget_usd"],
        "contracts": validated["sizing"]["contracts"],
        **replay,
        "historical_replay_executed": True,
        "live_trading_authorized": False,
    }


def replay_execution_row(
    row: dict[str, str],
    bar_by_time: dict[datetime, Bar],
    session_index: dict[tuple[str, str], list[Bar]],
) -> dict:
    """Return a structured block instead of allowing an evidence error to escape."""
    try:
        return _replay_execution_row(row, bar_by_time, session_index)
    except (TypeError, ValueError, KeyError) as exc:
        return {
            "event_id": row.get("event_id", ""),
            "status": "blocked_market_or_entry_evidence",
            "errors": [str(exc)],
            "historical_replay_executed": False,
            "live_trading_authorized": False,
        }


def run_scenarios(
    rows: list[dict[str, str]],
    bar_by_time: dict[datetime, Bar],
    session_index: dict[tuple[str, str], list[Bar]],
) -> dict:
    """Run only manually marked, validated specs; block same-window conflicts."""
    ids = [row.get("event_id", "") for row in rows]
    if len(ids) != len(set(ids)):
        return {
            "status": "invalid_duplicate_event_ids",
            "input_rows": len(rows),
            "scenarios_executed": 0,
            "results": [],
            "errors": ["execution specification contains duplicate event_id values"],
            "historical_replay_executed": False,
            "live_trading_authorized": False,
        }

    ready_rows = [
        row for row in rows
        if (row.get("execution_status") or "").strip() == "ready_for_scenario_replay"
    ]
    if not ready_rows:
        return {
            "status": "blocked_no_ready_execution_specs",
            "input_rows": len(rows),
            "ready_specs": 0,
            "scenarios_executed": 0,
            "results": [],
            "historical_replay_executed": False,
            "live_trading_authorized": False,
            "message": "No rows are marked ready_for_scenario_replay; no historical scenario was run.",
        }

    groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in ready_rows:
        try:
            day_key, window_name = _event_parts(row)
            groups[(day_key, window_name)].append(row)
        except ValueError:
            # Leave malformed rows for the row-level validator to report.
            groups[("__invalid__", row.get("event_id", ""))].append(row)

    results = []
    for group, candidates in groups.items():
        if group[0] != "__invalid__" and len(candidates) > 1:
            for row in candidates:
                results.append({
                    "event_id": row.get("event_id", ""),
                    "status": "blocked_one_trade_per_window_conflict",
                    "errors": [f"{group[0]} {group[1]} has {len(candidates)} ready specs; resolve to one candidate"],
                    "historical_replay_executed": False,
                })
            continue
        for row in candidates:
            try:
                results.append(replay_execution_row(row, bar_by_time, session_index))
            except (TypeError, ValueError, KeyError) as exc:
                results.append({
                    "event_id": row.get("event_id", ""),
                    "status": "blocked_market_or_entry_evidence",
                    "errors": [str(exc)],
                    "historical_replay_executed": False,
                })

    counts = Counter(item["status"] for item in results)
    replayed = [item for item in results if item.get("historical_replay_executed")]
    executed = [
        item for item in replayed
        if item.get("status") == "simulated_bracket_scenario_only"
    ]
    summary = {
        "status": "scenario_replay_completed" if replayed else "blocked_or_no_executable_scenarios",
        "input_rows": len(rows),
        "ready_specs": len(ready_rows),
        "scenarios_executed": len(replayed),
        "filled_scenarios": len(executed),
        "result_status_counts": dict(counts),
        "results": results,
        "historical_replay_executed": bool(replayed),
        "live_trading_authorized": False,
        "warning": (
            "These are manually specified historical scenarios using 1m OHLC assumptions. "
            "They are not proof of source-strategy fidelity, quote-aware fills, independent "
            "out-of-sample performance, or live profitability."
        ),
    }
    if executed:
        net_values = [float(item["net_usd"]) for item in executed]
        gross_profit = sum(value for value in net_values if value > 0)
        gross_loss = -sum(value for value in net_values if value < 0)
        summary["scenario_metrics_not_strategy_validation"] = {
            "net_usd": round(sum(net_values), 2),
            "wins": sum(value > 0 for value in net_values),
            "losses": sum(value < 0 for value in net_values),
            "breakeven": sum(value == 0 for value in net_values),
            "profit_factor": round(gross_profit / gross_loss, 4) if gross_loss else None,
        }
    return summary


def write_outputs(results: list[dict], csv_path: Path, report: dict, report_path: Path) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "event_id", "status", "entry_mode", "entry_reference_source",
        "entry_reference_price", "entry_price", "contracts", "risk_budget_usd",
        "estimated_risk_per_contract_usd", "estimated_total_risk_usd",
        "exit_bar_start", "exit_bar_end", "exit_price", "reason",
        "ambiguous_stop_target", "break_even_activated",
        "gross_after_slippage_usd", "commission_per_contract_usd",
        "commission_round_trip_usd", "net_usd", "errors",
    ]
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for item in results:
            row = dict(item)
            if "errors" in row:
                row["errors"] = " | ".join(row["errors"])
            writer.writerow(row)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False, default=str), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--specs", type=Path, default=DEFAULT_SPECS)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args(argv)

    rows, headers = read_csv(args.specs)
    required_specs = {
        "event_id", "execution_status", "review_status", "candidate_timestamp",
        "ifvg_available_at", "entry_timestamp", "entry_price", "stop_price",
        "target_price", "entry_mode",
    }
    missing = sorted(required_specs - set(headers))
    if missing:
        raise ValueError(f"execution spec CSV is missing columns: {missing}")

    market, data_report = load_market_data(args.data)
    bar_index, session_index, index_report = build_market_index(market)
    report = run_scenarios(rows, bar_index, session_index)
    report["data_source"] = str(args.data)
    report["data_quality"] = data_report
    report["market_index"] = {
        "trading_dates": index_report["trading_dates"],
        "complete_strategy_windows": len(session_index),
        "incomplete_strategy_windows": index_report["incomplete_strategy_windows"],
    }
    report["spec_source"] = str(args.specs)
    report["historical_replay_executed"] = bool(report.get("scenarios_executed", 0))
    write_outputs(report["results"], args.output, report, args.report)
    print(json.dumps({
        "status": report["status"],
        "input_rows": report["input_rows"],
        "ready_specs": report.get("ready_specs", 0),
        "scenarios_executed": report["scenarios_executed"],
        "filled_scenarios": report.get("filled_scenarios", 0),
        "data_quality": data_report,
        "market_index": report["market_index"],
        "historical_replay_executed": report["historical_replay_executed"],
        "live_trading_authorized": False,
        "output": str(args.output),
        "report": str(args.report),
    }, indent=2, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
