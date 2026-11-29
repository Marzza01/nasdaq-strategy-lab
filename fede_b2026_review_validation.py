"""Validate manually adjudicated Fede B-2026 events before any backtest."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "reports" / "fede_b2026_manual_adjudication_template_7_v2.csv"
DEFAULT_INPUT = ROOT / "reports" / "fede_b2026_manual_adjudication_completed.csv"

ENUMS = {
    "daily_bias": {"bullish", "bearish", "neutral", "unclear"},
    "day_conditions_good": {"yes", "no", "unclear"},
    "htf_clarity": {"clear", "mixed", "unclear"},
    "external_liquidity_side": {"buy_side", "sell_side", "both", "none", "unclear"},
    "internal_or_external": {"internal", "external", "both", "unclear", "not_applicable"},
    "poi_type": {"FVG", "IFVG", "order_block", "breaker", "other", "none", "unclear"},
    "poi_reaction_confirmed": {"yes", "no", "unclear", "not_applicable"},
    "opportunity_model": {"manipulation", "continuation", "pullback", "no_trade", "unclear"},
    "single_clear_fvg_on_path": {"yes", "no", "unclear", "not_applicable"},
    "ifvg_body_close_confirmed": {"yes", "no", "unclear", "not_applicable"},
    "ifvg_timeframe_minutes_verified": {"1", "5", "15", "60", "other", "unclear"},
    "clear_liquidity_target": {"yes", "no", "unclear"},
    "entry_timestamp_verified": {"yes", "no", "unclear", "not_applicable"},
    "reviewer_confidence": {"high", "medium", "low", "unclear"},
    "review_status": {"pending", "adjudicated_valid", "adjudicated_invalid", "needs_source", "inconclusive"},
}
FINAL = {"adjudicated_valid", "adjudicated_invalid"}
EVIDENCE_REQUIRED = ("source_video_timestamp", "reviewer_confidence", "reviewer_notes")


def read_rows(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = list(reader.fieldnames or [])
        return list(reader), headers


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

        status = (row.get("review_status") or "").strip() or "pending"
        statuses[status] = statuses.get(status, 0) + 1
        if status not in ENUMS["review_status"]:
            errors.append(f"{event_id}: invalid review_status={status!r}")
            pending += 1
            continue
        if status in FINAL:
            adjudicated += 1
            required = list(EVIDENCE_REQUIRED)
            if status == "adjudicated_valid":
                required.extend(("opportunity_model", "entry_trigger", "stop_reference", "take_profit_rule"))
            for field in required:
                if not (row.get(field) or "").strip():
                    errors.append(f"{event_id}: {field} is required for {status}")
        else:
            pending += 1

        for field, allowed in ENUMS.items():
            value = (row.get(field) or "").strip()
            if value and value not in allowed:
                errors.append(f"{event_id}: invalid {field}={value!r}; allowed={sorted(allowed)}")
        if (row.get("opportunity_model") or "").strip() == "no_trade":
            if not (row.get("no_trade_reason") or "").strip():
                errors.append(f"{event_id}: no_trade_reason is required when opportunity_model=no_trade")

    complete = len(rows) == len(template_rows) and pending == 0 and not errors
    return {
        "status": "complete" if complete else ("invalid" if errors else "incomplete"),
        "events": len(rows),
        "expected_events": len(template_rows),
        "adjudicated": adjudicated,
        "pending_or_unresolved": pending,
        "status_counts": statuses,
        "errors": errors,
        "backtest_gate": "pass" if complete else "blocked",
        "warning": "A completed manual review is necessary but not sufficient for a strategy backtest; rules, causal execution, costs and holdout must still be validated.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", nargs="?", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--template", type=Path, default=TEMPLATE)
    args = parser.parse_args(argv)
    if not args.csv_path.is_file():
        print(json.dumps({"status": "not_started", "expected_input": str(args.csv_path),
                          "message": "Export the completed CSV from the offline review console first."}, indent=2))
        return 2
    if not args.template.is_file():
        print(f"template not found: {args.template}")
        return 2
    rows, headers = read_rows(args.csv_path)
    template_rows, template_headers = read_rows(args.template)
    required_headers = set(template_headers)
    missing_headers = sorted(required_headers - set(headers))
    if missing_headers:
        print(json.dumps({"status": "invalid", "errors": [f"missing columns: {missing_headers}"]}, indent=2))
        return 1
    result = validate_rows(rows, template_rows, ROOT)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["status"] == "complete" else 1


if __name__ == "__main__":
    raise SystemExit(main())
