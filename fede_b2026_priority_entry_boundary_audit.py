"""Audit 1m boundary alignment for the seven Fede B-2026 priority cases.

This verifies timestamps and price references only. It does not adjudicate setups,
choose entry modes, assign stops/targets, or calculate strategy P&L.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from datetime import timedelta
from pathlib import Path

from fede_b2026_execution_spec import price_ticks, WINDOWS as EXEC_WINDOWS
from fede_b2026_scenario_replay import (
    DEFAULT_DATA, build_market_index, load_market_data, _parse_timestamp,
)

ROOT = Path(__file__).resolve().parent
DEFAULT_CANDIDATES = ROOT / "reports" / "fede_b2026_priority_reclaim_latency_audit_2026-11-29.csv"
DEFAULT_OUTPUT = ROOT / "reports" / "fede_b2026_priority_entry_boundary_audit_2026-11-29.csv"
DEFAULT_REPORT = ROOT / "reports" / "fede_b2026_priority_entry_boundary_audit_2026-11-29.json"


def audit_priority_candidates(
    rows: list[dict[str, str]],
    bar_by_time: dict,
    session_index: dict,
) -> dict:
    ids = [row.get("event_id", "") for row in rows]
    if not rows:
        raise ValueError("priority candidate input is empty")
    if len(ids) != len(set(ids)):
        raise ValueError("priority candidate input contains duplicate event IDs")

    groups = Counter()
    provisional = []
    for row in rows:
        event_id = (row.get("event_id") or "").strip()
        parts = event_id.split("|")
        if len(parts) < 3 or parts[1] not in EXEC_WINDOWS:
            provisional.append({
                "event_id": event_id, "status": "blocked_invalid_event_id",
                "errors": ["event_id must contain date, known window and candidate key"],
            })
            continue
        day_key, window_code = parts[0], parts[1]
        window_name = EXEC_WINDOWS[window_code]
        groups[(day_key, window_code)] += 1

        try:
            candidate = _parse_timestamp(row.get("ifvg_available_at_et", ""), "ifvg_available_at_et")
            if candidate.date().isoformat() != day_key:
                raise ValueError("IFVG availability date does not match event_id")
            if (row.get("ifvg_window") or "").strip() != window_name:
                raise ValueError("ifvg_window does not match event_id window")
            expected_close, expected_ticks = price_ticks(
                row.get("ifvg_inversion_close", ""), "ifvg_inversion_close"
            )
            prior = bar_by_time.get(candidate - timedelta(minutes=1))
            current = bar_by_time.get(candidate)
            following = bar_by_time.get(candidate + timedelta(minutes=1))
            session = session_index.get((day_key, window_name))
            if prior is None:
                raise ValueError("prior 1m bar missing; inversion-close reference cannot be checked")
            if current is None:
                raise ValueError("candidate timestamp does not align with a 1m bar start")
            if following is None:
                raise ValueError("next 1m bar missing; next-open reference cannot be checked")
            if session is None:
                raise ValueError("complete strategy window is unavailable")
            path = [bar for bar in session if bar.start >= candidate]
            if not path or path[0].start != candidate:
                raise ValueError("candidate does not align to the replay window's minute path")
            if len(path) != len(session) - next(
                i for i, bar in enumerate(session) if bar.start == candidate
            ):
                raise ValueError("minute path after candidate is not contiguous")

            _, observed_ticks = price_ticks(prior.close, "prior_1m_close")
            close_match = observed_ticks == expected_ticks
            result = {
                "event_id": event_id,
                "trading_date": day_key,
                "window": window_code,
                "candidate_timestamp": candidate.isoformat(),
                "ifvg_timeframe_minutes": row.get("ifvg_timeframe_minutes", ""),
                "ifvg_inversion_close_source": expected_close,
                "prior_1m_bar_start": prior.start.isoformat(),
                "prior_1m_close": prior.close,
                "inversion_close_matches_prior_1m_close": close_match,
                "candidate_1m_bar_start": current.start.isoformat(),
                "candidate_1m_open": current.open,
                "candidate_1m_close": current.close,
                "next_1m_bar_start": following.start.isoformat(),
                "next_1m_open": following.open,
                "bars_from_candidate_to_window_end": len(path),
                "complete_minute_path": True,
                "candidate_adjudication": row.get("candidate_adjudication", ""),
                "status": "PASS_BOUNDARY_ALIGNMENT" if close_match else "BLOCKED_CLOSE_PRICE_MISMATCH",
                "errors": [] if close_match else [
                    "source IFVG inversion close does not equal the previous 1m bar close"
                ],
            }
            provisional.append(result)
        except (TypeError, ValueError, StopIteration) as exc:
            provisional.append({
                "event_id": event_id,
                "trading_date": day_key,
                "window": window_code,
                "status": "BLOCKED_MARKET_DATA_ALIGNMENT",
                "errors": [str(exc)],
            })

    sibling_groups = [
        {"trading_date": day, "window": window, "candidate_count": count}
        for (day, window), count in sorted(groups.items()) if count > 1
    ]
    passed = sum(item.get("status") == "PASS_BOUNDARY_ALIGNMENT" for item in provisional)
    return {
        "status": "PASS" if passed == len(rows) else "BLOCKED",
        "cases": len(rows),
        "boundary_alignment_pass": passed,
        "boundary_alignment_blocked": len(rows) - passed,
        "unique_date_window_groups": len(groups),
        "same_window_multi_candidate_groups": sibling_groups,
        "manual_adjudications": 0,
        "historical_replay_executed": False,
        "live_trading_authorized": False,
        "results": provisional,
        "limitations": [
            "A prior-close match verifies minute-bar timestamp/price alignment only; it does not validate the Fede signal or an executable fill.",
            "The 1m OHLC dataset cannot establish intrabar sequence, spread, queue position, latency or quote-aware fills.",
            "No numeric stop/target, risk sizing, BE trigger, or P&L is inferred.",
            "The two 2026-09-25 NY-AM candidates remain a same-window priority conflict; neither is selected automatically.",
        ],
    }


def write_report(report: dict, output: Path, report_path: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "event_id", "trading_date", "window", "candidate_timestamp",
        "ifvg_timeframe_minutes", "ifvg_inversion_close_source",
        "prior_1m_bar_start", "prior_1m_close",
        "inversion_close_matches_prior_1m_close",
        "candidate_1m_bar_start", "candidate_1m_open", "candidate_1m_close",
        "next_1m_bar_start", "next_1m_open", "bars_from_candidate_to_window_end",
        "complete_minute_path", "candidate_adjudication", "status", "errors",
    ]
    with output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for item in report["results"]:
            row = dict(item)
            if "errors" in row:
                row["errors"] = " | ".join(row["errors"])
            writer.writerow(row)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", type=Path, default=DEFAULT_CANDIDATES)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args(argv)

    with args.candidates.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    market, data_report = load_market_data(args.data)
    bar_index, session_index, index_report = build_market_index(market)
    report = audit_priority_candidates(rows, bar_index, session_index)
    report["candidate_source"] = str(args.candidates)
    report["market_data_source"] = str(args.data)
    report["data_quality"] = data_report
    report["market_index"] = {
        "trading_dates": index_report["trading_dates"],
        "complete_strategy_windows": len(session_index),
        "incomplete_strategy_windows": index_report["incomplete_strategy_windows"],
    }
    write_report(report, args.output, args.report)
    print(json.dumps({
        "status": report["status"],
        "cases": report["cases"],
        "boundary_alignment_pass": report["boundary_alignment_pass"],
        "boundary_alignment_blocked": report["boundary_alignment_blocked"],
        "unique_date_window_groups": report["unique_date_window_groups"],
        "same_window_multi_candidate_groups": report["same_window_multi_candidate_groups"],
        "manual_adjudications": 0,
        "historical_replay_executed": False,
        "data_quality": data_report,
        "market_index": report["market_index"],
        "output": str(args.output),
        "report": str(args.report),
    }, indent=2, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
