"""Validate Fede B-2026 cases incrementally without weakening the full-cohort gate.

A reviewed case can be quality-checked on its own. A valid candidate is held
only until earlier candidates and exact-time ties in its date/window group are
resolved. Later candidates do not block an earlier opportunity. This is review
QA only: it does not run a historical replay or authorize trading.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fede_b2026_review_schema import FINAL_STATUSES
from fede_b2026_review_validation import (
    DEFAULT_INPUT,
    TEMPLATE,
    read_rows,
    validate_rows,
    json_report,
)

ROOT = Path(__file__).resolve().parent
DEFAULT_OUTPUT = ROOT / "reports" / "fede_b2026_incremental_review_status.json"


def _group(event_id: str) -> tuple[str, str] | None:
    parts = event_id.split("|")
    return (parts[0], parts[1]) if len(parts) >= 2 else None


def _timestamp_key(row: dict[str, str]):
    raw = (row.get("candidate_timestamp") or row.get("ifvg_available_at") or "").strip()
    try:
        timestamp = datetime.fromisoformat(raw)
    except ValueError:
        return None
    if timestamp.tzinfo is None:
        return None
    return timestamp.astimezone(timezone.utc)


def evaluate_incremental_review(
    rows: list[dict[str, str]],
    template_rows: list[dict[str, str]],
    root: Path = ROOT,
) -> dict[str, Any]:
    """Return per-case QA for any subset; the full-template gate stays strict."""
    template_ids = [row.get("event_id", "") for row in template_rows]
    input_ids = [row.get("event_id", "") for row in rows]
    errors: list[str] = []

    if not template_rows or any(not event_id for event_id in template_ids):
        errors.append("template must contain non-empty event IDs")
    if len(template_ids) != len(set(template_ids)):
        errors.append("template contains duplicate event IDs")
    if len(input_ids) != len(set(input_ids)):
        errors.append("input contains duplicate event IDs")
    if any(not event_id for event_id in input_ids):
        errors.append("input contains an empty event ID")

    template_by_id = {row["event_id"]: row for row in template_rows if row.get("event_id")}
    rows_by_id = {row["event_id"]: row for row in rows if row.get("event_id")}
    unknown = sorted(set(rows_by_id) - set(template_by_id))
    if unknown:
        errors.append(f"input contains unknown event IDs: {unknown}")

    case_reports: dict[str, dict[str, Any]] = {}
    for event_id, row in rows_by_id.items():
        if event_id not in template_by_id:
            continue
        status = (row.get("review_status") or "").strip() or "pending"
        validation = validate_rows([row], [template_by_id[event_id]], root)
        case_reports[event_id] = {
            "review_status": status,
            "validation_status": validation["status"],
            "validation_errors": validation["errors"],
            "review_validated": validation["status"] == "complete" and not validation["errors"],
            "candidate_gate": "not_applicable",
            "candidate_blockers": [],
        }

        item = case_reports[event_id]
        if validation["errors"]:
            errors.extend(validation["errors"])
        if status not in FINAL_STATUSES:
            item["candidate_gate"] = (
                "blocked_invalid_pending_row"
                if validation["errors"]
                else "awaiting_manual_adjudication"
            )
        elif not item["review_validated"]:
            item["candidate_gate"] = "blocked_invalid_adjudication"
        elif status == "adjudicated_invalid":
            item["candidate_gate"] = "reviewed_no_trade_or_invalid_excluded"
        elif validation["backtest_gate"] == "blocked_underdefined_pullback_model":
            item["candidate_gate"] = "blocked_underdefined_pullback_model"
        elif validation["backtest_gate"] != "pass":
            item["candidate_gate"] = "blocked_candidate_engine"
        else:
            item["candidate_gate"] = "pending_same_window_adjudication"

    # Chronological priority: only earlier candidates and exact-time ties
    # can block a candidate. Later events do not delay an earlier valid setup.
    template_by_id = {row.get("event_id", ""): row for row in template_rows}
    for event_id, item in case_reports.items():
        if item["candidate_gate"] != "pending_same_window_adjudication":
            continue
        group = _group(event_id)
        current_time = _timestamp_key(template_by_id[event_id])
        blockers: list[str] = []
        if current_time is None:
            blockers.append(f"{event_id}:candidate_timestamp_missing_or_invalid")
        else:
            earlier_or_tied = []
            for candidate in template_rows:
                sibling_id = candidate.get("event_id", "")
                if sibling_id == event_id or _group(sibling_id) != group:
                    continue
                sibling_time = _timestamp_key(candidate)
                if sibling_time is None:
                    blockers.append(f"{sibling_id}:candidate_timestamp_missing_or_invalid")
                elif sibling_time <= current_time:
                    earlier_or_tied.append((sibling_id, sibling_time))
            for sibling_id, sibling_time in earlier_or_tied:
                sibling_row = rows_by_id.get(sibling_id)
                sibling_report = case_reports.get(sibling_id)
                if sibling_row is None:
                    blockers.append(f"{sibling_id}:not_submitted")
                elif (sibling_row.get("review_status") or "").strip() not in FINAL_STATUSES:
                    blockers.append(f"{sibling_id}:not_final")
                elif sibling_report is None or not sibling_report["review_validated"]:
                    blockers.append(f"{sibling_id}:invalid_review")
                elif (sibling_row.get("review_status") or "").strip() == "adjudicated_valid":
                    reason = "earlier_candidate_already_valid" if sibling_time < current_time else "same_time_tie_also_valid"
                    blockers.append(f"{sibling_id}:{reason}")
        item["candidate_blockers"] = blockers
        item["candidate_gate"] = (
            "blocked_same_window_priority_unresolved"
            if blockers
            else "eligible_for_incremental_research_only"
        )

    final_count = sum(
        (rows_by_id.get(event_id, {}).get("review_status") or "").strip() in FINAL_STATUSES
        for event_id in template_by_id
    )
    submitted_count = len(set(rows_by_id) & set(template_by_id))
    pending_count = len(template_by_id) - final_count

    full_validation = None
    if not errors and set(input_ids) == set(template_ids) and len(input_ids) == len(set(input_ids)):
        full_validation = json_report(validate_rows(rows, template_rows, root))
        if full_validation["errors"]:
            errors.extend(full_validation["errors"])

    if errors:
        overall_status = "invalid"
    elif final_count == len(template_by_id) and full_validation and full_validation["status"] == "complete":
        overall_status = "complete"
    else:
        overall_status = "partial" if submitted_count or final_count else "not_started"

    if errors and set(template_ids).issubset(input_ids):
        full_gate = "blocked_invalid_full_review"
    elif full_validation and full_validation["status"] == "complete":
        if full_validation["backtest_gate"] == "pass":
            full_gate = "blocked_missing_numeric_execution_spec"
        elif full_validation["backtest_gate"] == "blocked_no_valid_candidates":
            full_gate = "blocked_no_valid_candidates"
        else:
            full_gate = "blocked_underdefined_model_or_rules"
    else:
        full_gate = "blocked_until_all_template_cases_are_final"

    return {
        "status": overall_status,
        "expected_cases": len(template_by_id),
        "submitted_cases": submitted_count,
        "final_adjudications": final_count,
        "pending_or_missing_cases": pending_count,
        "incrementally_research_eligible_cases": sum(
            item["candidate_gate"] == "eligible_for_incremental_research_only"
            for item in case_reports.values()
        ),
        "case_results": [
            {"event_id": event_id, **case_reports[event_id]}
            for event_id in template_ids
            if event_id in case_reports
        ],
        "structural_errors": errors,
        "full_cohort_validation": full_validation,
        "full_cohort_backtest_gate": full_gate,
        "execution_gate": "blocked_missing_numeric_execution_spec",
        "historical_replay_executed": False,
        "live_trading_authorized": False,
        "warning": (
            "Incremental eligibility is only a per-case evidence QA result. It is not a trade, "
            "historical replay, profitability claim, or live signal. Only earlier candidates and "
            "exact-time ties in the same window must be adjudicated before a later candidate can "
            "proceed; later candidates do not block an earlier one. The full template review and "
            "a separate numeric execution specification remain mandatory."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--template", type=Path, default=TEMPLATE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)

    template_rows, template_headers = read_rows(args.template)
    if args.csv.is_file():
        rows, headers = read_rows(args.csv)
        missing_headers = sorted(set(template_headers) - set(headers))
        if missing_headers:
            result = {
                "status": "invalid",
                "structural_errors": [f"missing columns: {missing_headers}"],
                "historical_replay_executed": False,
                "live_trading_authorized": False,
            }
        else:
            result = evaluate_incremental_review(rows, template_rows, ROOT)
    else:
        result = evaluate_incremental_review([], template_rows, ROOT)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if result["status"] == "invalid" else 0


if __name__ == "__main__":
    raise SystemExit(main())
