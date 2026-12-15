"""Fede B-2026 manual execution specification and MNQ sizing gate.

Preserves the complete source event manifest and imports only manually entered
adjudication fields. Never infers labels, prices, fills, BE triggers or P&L.
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timedelta
from math import isfinite
from fractions import Fraction
from decimal import Decimal, InvalidOperation
from pathlib import Path
from fede_mnq_risk_arithmetic import planned_risk

from fede_2026_ifvg import (
    IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026,
    IFVG_RULE_SOURCE_VERSION,
    IFVG_RULE_STATUS_FOR_DEFINITIVE_2026,
)
from fede_2026_rules import NEW_YORK, strategy_window, authorized_strategy_window
from fede_2026_source_schedule import SOURCE_WINDOWS, review_source_schedule
from fede_b2026_review_schema import FIELDS as REVIEW_FIELDS

ROOT = Path(__file__).resolve().parent
QUEUE = ROOT / "reports" / "fede_liquidity_cycle_review_queue"
SOURCE = QUEUE / "fede_liquidity_cycle_adjudication_template_423.csv"
OUTPUT = ROOT / "reports" / "fede_b2026_execution_template_423.csv"
TICK, USD_TICK = 0.25, 0.50

# Legacy Asia label is retained for source-event matching; validation blocks execution specs.
WINDOWS = {"asia_0800_0930": "asia", "ny_am_0930_1100": "ny_am"}
ENTRY_MODES = {"inversion_close", "retest", "next_bar_open_assumption"}
STOP_REFS = {"ifvg_creator_candle_extreme", "relevant_swing"}
TARGET_REFS = {
    "PDH", "PDL", "PWH", "PWL", "Asia_High", "Asia_Low",
    "London_High", "London_Low", "Session_Pivot", "Other",
}
BE_MODES = {"disabled", "first_intermediate_swing_manual"}
SOURCE_RENAMES = {
    "entry_trigger": "source_entry_trigger",
    "stop_reference": "source_stop_reference",
    "break_even_rule": "source_break_even_rule",
    "take_profit_rule": "source_take_profit_rule",
}
EXECUTION_FIELDS = [
    "entry_mode", "entry_timestamp", "entry_price", "stop_reference",
    "stop_price", "target_reference", "target_price", "break_even_mode",
    "break_even_trigger_timestamp", "break_even_trigger_price",
    "account_equity_usd", "commission_round_trip_usd",
    "slippage_ticks_per_side", "execution_status",
]
IMMUTABLE_FIELDS = (
    "event_id", "candidate_timestamp", "queue_event_id", "chart_path",
    "chart_rel_path", "trading_date", "window", "ifvg_available_at",
)


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader), list(reader.fieldnames or [])


def number(value, name: str, positive: bool = False) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric") from exc
    if not isfinite(result) or (positive and result <= 0):
        raise ValueError(f"{name} must be finite" + (" and positive" if positive else ""))
    return result


def timestamp(value: str, name: str) -> datetime:
    try:
        result = datetime.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be ISO-8601") from exc
    if result.tzinfo is None or result.second or result.microsecond:
        raise ValueError(f"{name} must be timezone-aware and minute-aligned")
    return result


def price_ticks(value, name: str) -> tuple[float, int]:
    """Require an exact positive MNQ tick; never round an invalid input."""
    exact = exact_number(value, name)
    if exact <= 0:
        raise ValueError(f"{name} must be positive")
    count = exact * 4
    if count.denominator != 1:
        raise ValueError(f"{name} is not aligned to the {TICK} MNQ tick")
    try:
        price = float(exact)
    except OverflowError as exc:
        raise ValueError(f"{name} exceeds price representation") from exc
    if not isfinite(price) or Fraction(price) != exact:
        raise ValueError(f"{name} exceeds exact price representation")
    return price, int(count)


def exact_number(value, name: str) -> Fraction:
    """Parse decimal inputs without a binary floating-point budget tolerance."""
    try:
        d = Decimal(str(value))
        if not d.is_finite():
            raise ValueError
        return Fraction(d)
    except (InvalidOperation, TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a finite decimal number") from exc


def size_mnq(entry, stop, equity, risk_pct, commission, slip_ticks: int) -> dict:
    """Whole-contract nominal sizing with exact budget floor; no execution."""
    _, entry_ticks = price_ticks(entry, "entry_price")
    _, stop_ticks = price_ticks(stop, "stop_price")
    equity = exact_number(equity, "account_equity_usd")
    risk_pct = exact_number(risk_pct, "risk_percent")
    commission = exact_number(commission, "commission_round_trip_usd")
    if equity <= 0:
        raise ValueError("account_equity_usd must be positive")
    if not Fraction(1, 2) <= risk_pct <= Fraction(7, 10):
        raise ValueError("risk_percent must be between 0.5 and 0.7")
    if commission < 0:
        raise ValueError("commission cannot be negative")
    if type(slip_ticks) is not int or slip_ticks < 0:
        raise ValueError("slippage_ticks_per_side must be a nonnegative integer")
    distance = abs(entry_ticks - stop_ticks)
    if not distance:
        raise ValueError("entry and stop cannot be equal")
    budget, stop_cost, slippage_cost, per_contract, contracts = planned_risk(
        distance_ticks=distance, equity=equity, risk_percent=risk_pct,
        entry_fee=commission, exit_fee=Fraction(0),
        entry_slippage_ticks=slip_ticks, exit_slippage_ticks=slip_ticks,
    )
    total = contracts * per_contract
    def usd(x):
        return float(round(x, 2))
    return {
        "risk_budget_usd": usd(budget),
        "stop_distance_ticks": distance,
        "stop_distance_points": round(distance * TICK, 2),
        "stop_loss_before_costs_usd": usd(stop_cost),
        "round_trip_slippage_usd": usd(slippage_cost),
        "commission_round_trip_usd": usd(commission),
        "estimated_risk_per_contract_usd": usd(per_contract),
        "contracts": contracts,
        "estimated_total_risk_usd": usd(total),
        "unused_risk_budget_usd": usd(budget - total),
    }


def validate_execution_row(row: dict[str, str], *, clock_policy="legacy_research") -> dict:
    """Validate a manually completed row; never adjudicate it.

    Source-clock mode is an explicit, read-only numeric review of new rows.
    It uses NY civil-date identity, never converts legacy trading-date rows,
    and cannot return the legacy scenario-runner's ready status.
    """
    unresolved_ifvg_error = None
    try:
        if clock_policy not in ("legacy_research", "source_2026_research"):
            raise ValueError("Unknown execution clock policy")
        source_clock = clock_policy == "source_2026_research"
        if not source_clock and "ny_civil_date" in row:
            raise ValueError("Source-clock rows require explicit source_2026_research policy")
        if row.get("review_status", "").strip() != "adjudicated_valid":
            raise ValueError("only adjudicated_valid cases can receive an execution spec")
        model = row.get("opportunity_model", "").strip()
        if model == "retracement":
            raise ValueError(
                "Model 3 retracement is source-described as a fallback after neither opening manipulation "
                "nor expansion/continuation yields an entry; a captioned example shows a low sweep, "
                "POI reaction and IFVG in a globally bearish context, but exact event eligibility and "
                "direction relative to Daily Bias remain unadjudicated"
            )
        if model not in {"manipulation", "continuation"}:
            raise ValueError(
                "opportunity_model must be manipulation or continuation; Model 3 retracement "
                "remains blocked pending source adjudication"
            )
        direction = row.get("trade_direction", "").strip()
        if direction not in {"long", "short"}:
            raise ValueError("trade_direction must be long or short")
        side = 1 if direction == "long" else -1
        parts = row.get("event_id", "").split("|")
        labels = SOURCE_WINDOWS if source_clock else WINDOWS
        if len(parts) < 2 or parts[1] not in labels:
            raise ValueError("event_id must include date and known strategy window")
        window = parts[1] if source_clock else WINDOWS[parts[1]]
        candidate = timestamp(row.get("candidate_timestamp", ""), "candidate_timestamp")
        entry_time = timestamp(row.get("entry_timestamp", ""), "entry_timestamp")
        ny_day = candidate.astimezone(NEW_YORK).date()
        def classify(ts):
            if not source_clock:
                return strategy_window(ts)
            schedule = review_source_schedule(ts)
            return schedule["source_window"] if schedule["phase"] == "operating_window" else None
        def same_session(ts):
            return ts.astimezone(NEW_YORK).date() == ny_day and classify(ts) == window
        if source_clock:
            if (len(parts) != 3 or not parts[2].strip() or row.get("ny_civil_date") != parts[0]
                    or row.get("window") != parts[1] or row.get("trading_date")):
                raise ValueError("Explicit source window and NY civil date required; no legacy trading_date")
            if timestamp(row.get("ifvg_available_at", ""), "ifvg_available_at") != candidate:
                raise ValueError("candidate and IFVG availability mismatch")
        if ny_day.isoformat() != parts[0] or not same_session(candidate):
            raise ValueError("candidate timestamp/date/window mismatch")
        if not source_clock and authorized_strategy_window(candidate) != window:
            raise ValueError("asia_window_unresolved: legacy 08:00-09:30 ET is not the confirmed Asia PM source window")
        if not same_session(entry_time):
            raise ValueError("entry must remain inside the same session window")
        if not source_clock and authorized_strategy_window(entry_time) != window:
            raise ValueError("entry window is not source-authorized for the 2026 strategy")
        if not IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026:
            unresolved_ifvg_error = (
                "ifvg_definition_unresolved_for_2026: "
                f"{IFVG_RULE_SOURCE_VERSION} remains {IFVG_RULE_STATUS_FOR_DEFINITIVE_2026}"
            )
            if not source_clock:
                raise ValueError(unresolved_ifvg_error)
            # Continue only the independent numerical review. Its result cannot
            # certify the trigger or become eligible for scenario execution.
        mode = row.get("entry_mode", "").strip()
        if mode not in ENTRY_MODES:
            raise ValueError(f"entry_mode must be one of {sorted(ENTRY_MODES)}")
        if mode == "inversion_close" and entry_time != candidate:
            raise ValueError("inversion_close timestamp must equal IFVG availability")
        if mode == "next_bar_open_assumption" and entry_time != candidate + timedelta(minutes=1):
            raise ValueError("next_bar_open_assumption must use the immediately following minute")
        if mode == "retest" and entry_time <= candidate:
            raise ValueError("retest must occur after IFVG availability")

        entry, entry_ticks = price_ticks(row.get("entry_price", ""), "entry_price")
        stop, stop_ticks = price_ticks(row.get("stop_price", ""), "stop_price")
        _, target_ticks = price_ticks(row.get("target_price", ""), "target_price")
        if (entry_ticks - stop_ticks) * side <= 0:
            raise ValueError("stop is not beyond entry in the adverse direction")
        if (target_ticks - entry_ticks) * side <= 0:
            raise ValueError("target is not beyond entry in the favorable direction")
        if row.get("stop_reference", "").strip() not in STOP_REFS:
            raise ValueError("stop_reference must identify IFVG creator candle extreme or relevant swing")
        target_ref = row.get("target_reference", "").strip()
        if target_ref not in TARGET_REFS or row.get("target_type_verified", "").strip() != target_ref:
            raise ValueError("numeric target reference must match the adjudicated liquidity target type")

        be_mode = row.get("break_even_mode", "").strip()
        if be_mode not in BE_MODES:
            raise ValueError("break_even_mode must be disabled or first_intermediate_swing_manual")
        be_time = row.get("break_even_trigger_timestamp", "").strip()
        be_price = row.get("break_even_trigger_price", "").strip()
        if be_mode == "disabled":
            if be_time or be_price:
                raise ValueError("disabled break-even cannot contain a trigger")
        else:
            if not be_time or not be_price:
                raise ValueError("manual break-even requires trigger timestamp and price")
            trigger_time = timestamp(be_time, "break_even_trigger_timestamp")
            _, trigger_ticks = price_ticks(be_price, "break_even_trigger_price")
            if trigger_time <= entry_time or not same_session(trigger_time):
                raise ValueError("break-even trigger must occur after entry in the same window")
            if not min(entry_ticks, target_ticks) < trigger_ticks < max(entry_ticks, target_ticks):
                raise ValueError("break-even trigger must lie between entry and target")

        risk = number(row.get("risk_percent", ""), "risk_percent", True)
        if not 0.5 <= risk <= 0.7:
            raise ValueError("risk_percent must be between 0.5 and 0.7")
        equity = number(row.get("account_equity_usd", ""), "account_equity_usd", True)
        commission = number(row.get("commission_round_trip_usd", ""), "commission_round_trip_usd")
        slip_raw = row.get("slippage_ticks_per_side", "").strip()
        if not slip_raw.isdigit():
            raise ValueError("slippage_ticks_per_side must be explicit nonnegative integer ticks")
        if commission < 0:
            raise ValueError("commission cannot be negative")
        if not row.get("source_video_timestamp", "").strip() or not row.get("reviewer_notes", "").strip():
            raise ValueError("source timestamp and reviewer notes are required")
        if not row.get("source_stop_reference", "").strip() or not row.get("source_take_profit_rule", "").strip():
            raise ValueError("adjudicated stop and take-profit evidence must be retained")
        sizing = size_mnq(entry, stop, row["account_equity_usd"], row["risk_percent"],
                          row["commission_round_trip_usd"], int(slip_raw))
        if sizing["contracts"] < 1:
            raise ValueError("risk budget is insufficient for one MNQ contract after costs")
        result = {
            "status": "source_clock_numeric_review_only" if source_clock else "spec_validated_for_scenario_replay",
            "event_id": row["event_id"],
            "entry_mode_classification": (
                "research_assumption_not_source_rule"
                if mode == "next_bar_open_assumption"
                else "source_described_entry_type_requires_case_evidence"
            ),
            "break_even_classification": (
                "no_break_even_scenario"
                if be_mode == "disabled"
                else "manual_intermediate_swing_scenario_not_universal_source_rule"
            ),
            "max_trades_per_session": 1,
            "sizing": sizing,
            "historical_replay_executed": False,
        }
        if source_clock:
            result.update(clock_policy=clock_policy, ny_civil_date=ny_day.isoformat(), source_window=window,
                          trading_date_adjudicated=False, execution_authorized=False,
                          source_fidelity_certified=False, backtest_trade=False, live_order=False)
            if unresolved_ifvg_error is not None:
                # Keep the entire hypothetical numeric review under an explicit
                # diagnostic key. Never expose a ready status or top-level sizing.
                numeric = result
                return {
                    "status": "blocked_invalid_execution_spec",
                    "event_id": row["event_id"],
                    "errors": [unresolved_ifvg_error],
                    "numeric_review_status": "hypothetical_numeric_review_complete",
                    "numeric_review": numeric,
                    "clock_policy": clock_policy,
                    "historical_replay_executed": False,
                    "execution_authorized": False, "source_fidelity_certified": False,
                    "backtest_trade": False, "live_order": False,
                }
        return result
    except (TypeError, ValueError) as exc:
        result = {
            "status": "blocked_invalid_execution_spec",
            "event_id": row.get("event_id", ""),
            "errors": [str(exc)],
            "historical_replay_executed": False,
        }
        if clock_policy == "source_2026_research":
            result.update(clock_policy=clock_policy, execution_authorized=False,
                          source_fidelity_certified=False, backtest_trade=False, live_order=False,
                          numeric_review=None, numeric_review_status="not_completed")
            if unresolved_ifvg_error is not None:
                result["errors"] = [unresolved_ifvg_error, str(exc)]
        return result


def merge_adjudications(
    source_rows: list[dict[str, str]],
    source_headers: list[str],
    adjudication_path: Path | None,
) -> tuple[list[dict[str, str]], dict]:
    """Import only schema-defined human fields; source event metadata stays authoritative."""
    source_by_id = {row["event_id"]: row for row in source_rows}
    if len(source_by_id) != len(source_rows):
        raise ValueError("source template contains duplicate event IDs")
    annotations: dict[str, dict[str, str]] = {}
    annotation_count = 0
    if adjudication_path is not None:
        if not adjudication_path.is_file():
            raise FileNotFoundError(f"adjudication CSV not found: {adjudication_path}")
        annotation_rows, annotation_headers = read_csv(adjudication_path)
        if "event_id" not in annotation_headers:
            raise ValueError("adjudication CSV is missing event_id")
        missing = sorted(set(REVIEW_FIELDS) - set(annotation_headers))
        if missing:
            raise ValueError(f"adjudication CSV is missing manual fields: {missing}")
        for item in annotation_rows:
            event_id = (item.get("event_id") or "").strip()
            if not event_id:
                raise ValueError("adjudication CSV contains a blank event_id row")
            if event_id not in source_by_id:
                raise ValueError(f"unknown adjudication event ID: {event_id}")
            if event_id in annotations:
                raise ValueError(f"duplicate adjudication event ID: {event_id}")
            source = source_by_id[event_id]
            for field in IMMUTABLE_FIELDS:
                supplied = (item.get(field) or "").strip()
                expected = (source.get(field) or "").strip()
                if supplied and supplied != expected:
                    raise ValueError(f"{event_id}: immutable {field} differs from source template")
            annotations[event_id] = item
            annotation_count += 1

    output_rows = []
    for source in source_rows:
        row = {SOURCE_RENAMES.get(field, field): source.get(field, "") for field in source_headers}
        for field in REVIEW_FIELDS:
            row.setdefault(SOURCE_RENAMES.get(field, field), "")
        annotation = annotations.get(source["event_id"])
        if annotation:
            for field in REVIEW_FIELDS:
                output_field = SOURCE_RENAMES.get(field, field)
                row[output_field] = (annotation.get(field) or "").strip()
        # Keep an explicit provenance copy of the adjudicated management rules.
        row["source_entry_trigger"] = row.get("source_entry_trigger", "")
        row["source_stop_reference"] = row.get("source_stop_reference", "")
        row["source_break_even_rule"] = row.get("source_break_even_rule", "")
        row["source_take_profit_rule"] = row.get("source_take_profit_rule", "")
        status = (row.get("review_status") or "").strip() or "pending"
        row["review_status"] = status
        row["execution_status"] = (
            "not_applicable" if status == "adjudicated_invalid"
            else "pending_manual_execution_spec" if status == "adjudicated_valid"
            else "blocked_review_pending"
        )
        for field in EXECUTION_FIELDS:
            row.setdefault(field, "")
        output_rows.append(row)

    headers = [SOURCE_RENAMES.get(field, field) for field in source_headers]
    for field in REVIEW_FIELDS:
        output_field = SOURCE_RENAMES.get(field, field)
        if output_field not in headers:
            headers.append(output_field)
    for field in EXECUTION_FIELDS:
        if field not in headers:
            headers.append(field)
    if len(headers) != len(set(headers)):
        raise ValueError("source/ execution field-name collision after source-field preservation")
    return output_rows, {
        "adjudication_rows_imported": annotation_count,
        "adjudication_source": str(adjudication_path) if adjudication_path else None,
        "source_event_rows": len(source_rows),
        "output_columns": len(headers),
    }


def generate_template(
    source: Path = SOURCE,
    output: Path = OUTPUT,
    adjudications: Path | None = None,
) -> dict:
    source_rows, source_headers = read_csv(source)
    if not source_rows:
        raise ValueError(f"empty source review file: {source}")
    if "event_id" not in source_headers:
        raise ValueError("source template is missing event_id")
    rows, merge_summary = merge_adjudications(source_rows, source_headers, adjudications)
    output.parent.mkdir(parents=True, exist_ok=True)
    headers = [SOURCE_RENAMES.get(field, field) for field in source_headers]
    for field in REVIEW_FIELDS:
        output_field = SOURCE_RENAMES.get(field, field)
        if output_field not in headers:
            headers.append(output_field)
    for field in EXECUTION_FIELDS:
        if field not in headers:
            headers.append(field)
    with output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)
    counts = {}
    for row in rows:
        status = row["execution_status"]
        counts[status] = counts.get(status, 0) + 1
    return {
        "status": "template_generated",
        "output": str(output),
        "status_counts": counts,
        "numeric_prices_or_costs_invented": False,
        "historical_replay_executed": False,
        **merge_summary,
    }


def validate_rows(rows: list[dict[str, str]]) -> dict:
    errors, ready, groups = [], [], {}
    ids = [row.get("event_id", "") for row in rows]
    if len(ids) != len(set(ids)):
        errors.append("duplicate event_id values")
    for row in rows:
        if row.get("execution_status", "").strip() != "ready_for_scenario_replay":
            continue
        result = validate_execution_row(row)
        if result["status"] != "spec_validated_for_scenario_replay":
            errors.extend(f'{row.get("event_id", "")}: {error}' for error in result["errors"])
            continue
        ready.append(result)
        parts = row["event_id"].split("|")
        groups.setdefault((parts[0], parts[1]), []).append(row["event_id"])
    for group, event_ids in groups.items():
        if len(event_ids) > 1:
            errors.append(f"{group}: one-trade-per-session limit exceeded: {event_ids}")
    return {
        "status": "invalid" if errors else ("pass" if ready else "not_started"),
        "rows": len(rows),
        "ready_specs": len(ready),
        "blocked_or_pending": len(rows) - len(ready),
        "valid_specs": ready,
        "errors": errors,
        "historical_replay_executed": False,
        "live_trading_authorized": False,
    }


def cost_sensitivity(row: dict[str, str], commissions: list[float], slippage_ticks: list[int]) -> list[dict]:
    """Recalculate sizing only for explicitly supplied commission/slippage values."""
    if not commissions or not slippage_ticks:
        raise ValueError("explicit commission and slippage scenario lists are required")
    return [
        {
            "commission_round_trip_usd": fee,
            "slippage_ticks_per_side": slip,
            **size_mnq(
                row["entry_price"], row["stop_price"],
                row["account_equity_usd"], row["risk_percent"],
                fee, slip,
            ),
        }
        for fee in commissions for slip in slippage_ticks
    ]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--adjudications", type=Path, help="optional CSV exported from the 122-case or 423-case manual review")
    parser.add_argument("--validate", type=Path)
    args = parser.parse_args(argv)
    if args.validate:
        rows, _ = read_csv(args.validate)
        result = validate_rows(rows)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["status"] == "pass" else 1
    result = generate_template(args.source, args.output, args.adjudications)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
