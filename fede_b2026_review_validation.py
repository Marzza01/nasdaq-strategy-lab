"""Validate human adjudications against the fail-closed Fede B-2026 evidence engine."""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path

from fede_b2026_candidate import B2026Evidence, evaluate_b2026_candidate
from fede_b2026_review_schema import (
    ENUMS, FINAL_STATUSES, MODEL_REQUIREMENTS, VALID_COMMON_REQUIRED,
)
from fede_2026_rules import strategy_window

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "reports" / "fede_b2026_manual_adjudication_template_7_v3.csv"
DEFAULT_INPUT = ROOT / "reports" / "fede_b2026_manual_adjudication_completed.csv"

EVIDENCE_REQUIRED = ("source_video_timestamp", "reviewer_confidence", "reviewer_notes")
BIAS_MAP = {"bullish": 1, "bearish": -1, "neutral": 0}
DIRECTION_MAP = {"long": 1, "short": -1}
BOOL_MAP = {"yes": True, "no": False, "unclear": None, "not_applicable": None}
# Event metadata may retain Asia for research; the candidate engine blocks final-valid Asia rows.
WINDOW_MAP = {"asia_0800_0930": "asia", "ny_am_0930_1100": "ny_am"}


def read_rows(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader), list(reader.fieldnames or [])


def _text(row: dict[str, str], field: str) -> str:
    return (row.get(field) or "").strip()


def _tri_bool(row: dict[str, str], field: str) -> bool | None:
    value = _text(row, field)
    if value not in BOOL_MAP:
        return None
    return BOOL_MAP[value]


def review_row_to_evidence(row: dict[str, str]) -> B2026Evidence:
    """Translate explicit review labels into the exact engine's tri-state evidence."""
    raw_timestamp = _text(row, "candidate_timestamp")
    try:
        timestamp = datetime.fromisoformat(raw_timestamp)
    except ValueError as exc:
        raise ValueError("candidate_timestamp must be an ISO-8601 timestamp") from exc
    if timestamp.tzinfo is None:
        raise ValueError("candidate_timestamp must include a timezone offset")
    daily_bias = _text(row, "daily_bias")
    trade_direction = _text(row, "trade_direction")
    try:
        risk = float(_text(row, "risk_percent"))
    except (TypeError, ValueError) as exc:
        raise ValueError("risk_percent must be numeric") from exc
    return B2026Evidence(
        timestamp=timestamp,
        daily_bias_direction=BIAS_MAP.get(daily_bias),
        trade_direction=DIRECTION_MAP.get(trade_direction),
        day_conditions_good=_tri_bool(row, "day_conditions_good"),
        higher_timeframe_clear={
            "clear": True, "mixed": False, "unclear": None,
        }.get(_text(row, "htf_clarity")),
        liquidity_context_confirmed=_tri_bool(row, "liquidity_context_confirmed"),
        ifvg_confirmed=_tri_bool(row, "ifvg_body_close_confirmed"),
        clear_liquidity_target=_tri_bool(row, "clear_liquidity_target"),
        single_clear_fvg_on_path=_tri_bool(row, "single_clear_fvg_on_path"),
        manipulation_opportunity_present=_tri_bool(row, "manipulation_opportunity_present"),
        manipulation_sweep_confirmed=_tri_bool(row, "manipulation_sweep_confirmed"),
        manipulation_poi_reaction_confirmed=_tri_bool(row, "manipulation_poi_reaction_confirmed"),
        continuation_opportunity_present=_tri_bool(row, "continuation_opportunity_present"),
        opening_expansion_confirmed=_tri_bool(row, "opening_expansion_confirmed"),
        continuation_pullback_to_poi_confirmed=_tri_bool(row, "continuation_pullback_to_poi_confirmed"),
        pullback_opportunity_present=_tri_bool(row, "pullback_opportunity_present"),
        pullback_meaningful_zone_confirmed=_tri_bool(row, "pullback_meaningful_zone_confirmed"),
        pullback_model_confirmation=_tri_bool(row, "pullback_model_confirmation"),
        trades_taken_this_window=0,
        risk_percent=risk,
    )


def _event_group(event_id: str) -> tuple[str, str] | None:
    parts = event_id.split("|")
    if len(parts) < 2 or parts[1] not in WINDOW_MAP:
        return None
    return parts[0], parts[1]


def _validate_candidate_timestamp(row: dict[str, str], event_id: str, errors: list[str]) -> None:
    raw = _text(row, "candidate_timestamp")
    try:
        timestamp = datetime.fromisoformat(raw)
    except ValueError:
        errors.append(f"{event_id}: candidate_timestamp must be a valid ISO-8601 timestamp")
        return
    if timestamp.tzinfo is None:
        errors.append(f"{event_id}: candidate_timestamp must include a timezone offset")
        return
    group = _event_group(event_id)
    if group is None:
        errors.append(f"{event_id}: event_id must contain trading date and strategy window")
        return
    from fede_2026_rules import NEW_YORK
    if timestamp.astimezone(NEW_YORK).date().isoformat() != group[0]:
        errors.append(f"{event_id}: candidate_timestamp date differs from event_id")
    expected_window = WINDOW_MAP[group[1]]
    if strategy_window(timestamp) != expected_window:
        errors.append(f"{event_id}: candidate_timestamp falls outside event_id strategy window")


def validate_rows(
    rows: list[dict[str, str]],
    template_rows: list[dict[str, str]],
    root: Path = ROOT,
) -> dict:
    errors: list[str] = []
    template_by_id = {row["event_id"]: row for row in template_rows}
    ids = [row.get("event_id", "") for row in rows]
    if len(ids) != len(set(ids)):
        errors.append("duplicate event_id values in adjudication CSV")
    if set(ids) != set(template_by_id):
        missing = sorted(set(template_by_id) - set(ids))
        extra = sorted(set(ids) - set(template_by_id))
        errors.append(f"event set mismatch; missing={missing}; extra={extra}")

    pending = 0
    adjudicated = 0
    statuses: dict[str, int] = {}
    valid_by_window: dict[tuple[str, str], list[str]] = {}
    unresolved_pullback: list[str] = []

    for row in rows:
        event_id = row.get("event_id", "")
        if event_id not in template_by_id:
            continue
        expected = template_by_id[event_id]
        if row.get("chart_path", "") != expected.get("chart_path", ""):
            errors.append(f"{event_id}: chart_path differs from the source template")
        chart = root / expected.get("chart_path", "")
        if not chart.is_file():
            errors.append(f"{event_id}: chart file is missing: {expected.get('chart_path', '')}")
        if _text(row, "candidate_timestamp") != _text(expected, "candidate_timestamp"):
            errors.append(f"{event_id}: candidate_timestamp differs from the source event manifest")
        _validate_candidate_timestamp(row, event_id, errors)

        for field, allowed in ENUMS.items():
            value = _text(row, field)
            if value and value not in allowed:
                errors.append(f"{event_id}: invalid {field}={value!r}; allowed={sorted(allowed)}")

        status = _text(row, "review_status") or "pending"
        statuses[status] = statuses.get(status, 0) + 1
        if status not in ENUMS["review_status"]:
            errors.append(f"{event_id}: invalid review_status={status!r}")
            pending += 1
            continue
        if status not in FINAL_STATUSES:
            pending += 1
        else:
            adjudicated += 1
            for field in EVIDENCE_REQUIRED:
                if not _text(row, field):
                    errors.append(f"{event_id}: {field} is required for {status}")
            if not _text(row, "opportunity_model"):
                errors.append(f"{event_id}: opportunity_model is required for a final adjudication")
            if _text(row, "reviewer_confidence") == "unclear":
                errors.append(f"{event_id}: reviewer_confidence cannot be unclear for a final adjudication")
            model = _text(row, "opportunity_model")
            if model == "no_trade":
                if status != "adjudicated_invalid":
                    errors.append(f"{event_id}: no_trade must be adjudicated_invalid, not adjudicated_valid")
                if not _text(row, "no_trade_reason"):
                    errors.append(f"{event_id}: no_trade_reason is required when opportunity_model=no_trade")

            if status == "adjudicated_valid":
                for field in VALID_COMMON_REQUIRED:
                    if not _text(row, field):
                        errors.append(f"{event_id}: {field} is required for adjudicated_valid")
                required_yes = {
                    "day_conditions_good", "liquidity_context_confirmed",
                    "single_clear_fvg_on_path", "ifvg_body_close_confirmed",
                    "clear_liquidity_target", "entry_timestamp_verified",
                }
                for field in required_yes:
                    if _text(row, field) != "yes":
                        errors.append(f"{event_id}: {field} must be yes for adjudicated_valid")
                if _text(row, "htf_clarity") != "clear":
                    errors.append(f"{event_id}: htf_clarity must be clear for adjudicated_valid")
                if _text(row, "daily_bias") not in {"bullish", "bearish"}:
                    errors.append(f"{event_id}: daily_bias must be bullish or bearish for adjudicated_valid")
                if _text(row, "trade_direction") not in {"long", "short"}:
                    errors.append(f"{event_id}: trade_direction must be long or short for adjudicated_valid")
                expected_direction = {"bullish": "long", "bearish": "short"}.get(_text(row, "daily_bias"))
                if model in {"manipulation", "continuation"} and expected_direction and _text(row, "trade_direction") != expected_direction:
                    errors.append(f"{event_id}: trade_direction must align with daily_bias for model={model}")
                if _text(row, "external_liquidity_side") in {"", "none", "unclear"}:
                    errors.append(f"{event_id}: external_liquidity_side must identify a verified side")
                if _text(row, "internal_or_external") in {"", "unclear", "not_applicable"}:
                    errors.append(f"{event_id}: internal_or_external must be classified")
                if _text(row, "poi_type") in {"", "none", "unclear"}:
                    errors.append(f"{event_id}: poi_type must identify a verified POI")
                if _text(row, "ifvg_timeframe_minutes_verified") in {"", "unclear"}:
                    errors.append(f"{event_id}: IFVG timeframe must be verified")
                if _text(row, "target_type_verified") in {"", "Unclear"}:
                    errors.append(f"{event_id}: target_type_verified must identify a verified target")
                try:
                    risk = float(_text(row, "risk_percent"))
                    if not 0.5 <= risk <= 0.7:
                        errors.append(f"{event_id}: risk_percent must be between 0.5 and 0.7")
                except ValueError:
                    errors.append(f"{event_id}: risk_percent must be numeric")

                if model not in MODEL_REQUIREMENTS:
                    errors.append(f"{event_id}: {model!r} is not an executable 2026 model label")
                else:
                    for field, expected_value in MODEL_REQUIREMENTS[model].items():
                        if _text(row, field) != expected_value:
                            errors.append(
                                f"{event_id}: {field} must be {expected_value} for model={model}"
                            )
                    if model == "pullback":
                        unresolved_pullback.append(event_id)
                    else:
                        try:
                            evidence = review_row_to_evidence(row)
                            decision = evaluate_b2026_candidate(evidence)
                            if decision.status != "eligible_for_backtest_only" or decision.setup != model:
                                errors.append(
                                    f"{event_id}: candidate engine rejected {model}; "
                                    f"status={decision.status}, reason={decision.reason}, blockers={list(decision.blockers)}"
                                )
                        except (TypeError, ValueError) as exc:
                            errors.append(f"{event_id}: candidate evidence mapping failed: {exc}")

                group = _event_group(event_id)
                if group is not None:
                    valid_by_window.setdefault(group, []).append(event_id)

    for group, event_ids in valid_by_window.items():
        if len(event_ids) > 1:
            errors.append(
                f"{group[0]} {group[1]}: more than one adjudicated_valid candidate violates the one-trade-per-window rule: {event_ids}"
            )

    complete = len(rows) == len(template_rows) and pending == 0 and not errors
    if not complete:
        status_result = "invalid" if errors else "incomplete"
    else:
        status_result = "complete"
    backtest_gate = "blocked"
    valid_candidate_count = sum(len(event_ids) for event_ids in valid_by_window.values())
    if complete and not valid_candidate_count:
        backtest_gate = "blocked_no_valid_candidates"
    elif complete and unresolved_pullback:
        backtest_gate = "blocked_underdefined_pullback_model"
    elif complete:
        backtest_gate = "pass"

    return {
        "status": status_result,
        "events": len(rows),
        "expected_events": len(template_rows),
        "adjudicated": adjudicated,
        "pending_or_unresolved": pending,
        "status_counts": statuses,
        "valid_candidates_by_window": valid_by_window,
        "underdefined_pullback_candidates": unresolved_pullback,
        "errors": errors,
        "backtest_gate": backtest_gate,
        "warning": (
            "A completed manual review only validates documented labels. It does not demonstrate profitability. "
            "A pullback selection remains blocked because the source does not mechanically define the third 2026 model; "
            "all candidates still require causal execution, costs and a future chronological holdout."
        ),
    }


def json_report(result: dict) -> dict:
    """Preserve tuple-key grouping internally; expose JSON-safe records at the CLI."""
    return {
        **result,
        "valid_candidates_by_window": [
            {"trading_date": date, "window": window, "event_ids": ids}
            for (date, window), ids in sorted(result["valid_candidates_by_window"].items())
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", nargs="?", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--template", type=Path, default=TEMPLATE)
    args = parser.parse_args(argv)
    if not args.csv_path.is_file():
        print(json.dumps({
            "status": "not_started", "expected_input": str(args.csv_path),
            "message": "Export the completed CSV from the offline review console first.",
        }, indent=2))
        return 2
    if not args.template.is_file():
        print(f"template not found: {args.template}")
        return 2
    rows, headers = read_rows(args.csv_path)
    template_rows, template_headers = read_rows(args.template)
    missing_headers = sorted(set(template_headers) - set(headers))
    if missing_headers:
        print(json.dumps({"status": "invalid", "errors": [f"missing columns: {missing_headers}"]}, indent=2))
        return 1
    result = validate_rows(rows, template_rows, ROOT)
    print(json.dumps(json_report(result), indent=2, ensure_ascii=False))
    return 0 if result["status"] == "complete" and result["backtest_gate"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
