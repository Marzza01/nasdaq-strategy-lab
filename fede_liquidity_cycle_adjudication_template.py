"""Build the 423-event Fede B-2026 adjudication template for incremental review."""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from fede_b2026_review_schema import FIELDS

ROOT = Path(__file__).resolve().parent
QUEUE_DIR = ROOT / "reports" / "fede_liquidity_cycle_review_queue"
SOURCE_TEMPLATE = QUEUE_DIR / "fede_liquidity_cycle_review_template_423.csv"
TRIAGE_CSV = QUEUE_DIR / "fede_liquidity_cycle_variant_triage_423.csv"
OUTPUT = QUEUE_DIR / "fede_liquidity_cycle_adjudication_template_423.csv"
SUMMARY = QUEUE_DIR / "fede_liquidity_cycle_adjudication_template_summary.json"

EXTRA_FIELDS = [
    "queue_event_id",
    "candidate_timestamp",
    "chart_rel_path",
    "review_tier",
    "review_tier_rank",
    "has_any_single_zone_proxy",
    "single_total_fvg_timeframes",
    "single_untouched_fvg_timeframes",
    "single_not_fully_filled_fvg_timeframes",
]


def _read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader), list(reader.fieldnames or [])


def build_template(
    source_template: Path = SOURCE_TEMPLATE,
    triage_csv: Path = TRIAGE_CSV,
    output: Path = OUTPUT,
    root: Path = ROOT,
    expected_count: int | None = 423,
) -> dict[str, Any]:
    if not source_template.is_file() or not triage_csv.is_file():
        raise FileNotFoundError("the 423-event source template and variant triage CSV are required")
    source_rows, source_headers = _read_csv(source_template)
    triage_rows, _ = _read_csv(triage_csv)
    triage_by_id = {row["event_id"]: row for row in triage_rows}
    if len(triage_by_id) != len(triage_rows):
        raise ValueError("triage CSV contains duplicate queue event IDs")
    if (expected_count is not None and len(source_rows) != expected_count) or len({row["event_id"] for row in source_rows}) != len(source_rows):
        raise ValueError(f"source review template must contain {expected_count} unique sweep events")

    headers = list(source_headers)
    for field in EXTRA_FIELDS:
        if field not in headers:
            headers.append(field)
    output_rows: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    for source in source_rows:
        queue_id = source["event_id"]
        triage = triage_by_id.get(queue_id)
        if triage is None:
            raise ValueError(f"{queue_id}: missing variant triage row")
        date = source["trading_date"]
        window = source["window"]
        timestamp = source["ifvg_available_at"]
        parsed = datetime.fromisoformat(timestamp)
        if parsed.tzinfo is None:
            raise ValueError(f"{queue_id}: IFVG timestamp must include timezone")
        event_id = f"{date}|{window}|{queue_id}"
        if event_id in seen_ids:
            raise ValueError(f"duplicate adjudication event ID: {event_id}")
        seen_ids.add(event_id)

        row = dict(source)
        row["queue_event_id"] = queue_id
        row["event_id"] = event_id
        row["candidate_timestamp"] = timestamp
        row["chart_rel_path"] = source["chart_path"]
        row["chart_path"] = (
            Path("reports") / "fede_liquidity_cycle_review_queue" / source["chart_path"]
        ).as_posix()
        for field in EXTRA_FIELDS:
            if field in triage:
                row[field] = str(triage[field])
        for field in FIELDS:
            row[field] = ""
        chart = root / row["chart_path"]
        if not chart.is_file():
            raise FileNotFoundError(f"{event_id}: chart missing: {chart}")
        output_rows.append(row)

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(output_rows)

    summary_path = output.parent / "fede_liquidity_cycle_adjudication_template_summary.json"
    summary = {
        "status": "PASS",
        "event_count": len(output_rows),
        "unique_event_ids": len(seen_ids),
        "manual_fields_per_event": len(FIELDS),
        "manual_fields_all_blank": all(
            not str(row.get(field, "")).strip()
            for row in output_rows for field in FIELDS
        ),
        "timezone_aware_candidate_timestamps": all(
            datetime.fromisoformat(row["candidate_timestamp"]).tzinfo is not None
            for row in output_rows
        ),
        "chart_files_verified": len(output_rows),
        "initial_or_tied_candidates": sum(
            row["priority_bucket"] in {"first_candidate", "first_candidate_tie"}
            for row in output_rows
        ),
        "later_fallback_candidates": sum(
            row["priority_bucket"] == "later_candidate" for row in output_rows
        ),
        "outputs": [str(output.relative_to(root)), str(summary_path.relative_to(root))],
        "incremental_validation_command": (
            "py -3 fede_b2026_incremental_review.py --csv "
            "reports/fede_liquidity_cycle_review_queue/fede_liquidity_cycle_adjudications_completed.csv "
            "--template reports/fede_liquidity_cycle_review_queue/fede_liquidity_cycle_adjudication_template_423.csv "
            "--output reports/fede_liquidity_cycle_review_queue/fede_liquidity_cycle_adjudication_status_423.json"
        ),
        "limitations": [
            "A candidate is only incrementally eligible after every earlier candidate and exact-time tie in its date/window is finally adjudicated.",
            "Later candidates do not block an earlier candidate; an earlier valid candidate blocks later candidates in that same window.",
            "This is evidence QA only, not a historical replay, profitability result, or live signal.",
            "The numeric execution specification remains a separate mandatory gate.",
        ],
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-template", type=Path, default=SOURCE_TEMPLATE)
    parser.add_argument("--triage", type=Path, default=TRIAGE_CSV)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    print(json.dumps(build_template(args.source_template, args.triage, args.output), indent=2))


if __name__ == "__main__":
    main()
