"""Trade-level one-position portfolio replay across frozen A/B/C proxy ledgers.

Research diagnostic only. It consumes already simulated trade outcomes from the
frozen 132-session OHLCV report; it does not rebuild fills or establish edge.
Each exit timestamp is a 1-minute bar start, so occupancy conservatively ends
at exit_bar_start + 1 minute. One MNQ-equivalent position may be active.
"""
from __future__ import annotations

import csv
import hashlib
import itertools
import json
import math
import statistics
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "reports" / "amt_ohlcv_multiday_132.json"
OUT_JSON = ROOT / "reports" / "exclusive_portfolio_replay_2026-11-29.json"
OUT_TRADES = ROOT / "reports" / "exclusive_portfolio_selected_trades_2026-11-29.csv"
OUT_SKIPPED = ROOT / "reports" / "exclusive_portfolio_skipped_trades_2026-11-29.csv"
OUT_MD = ROOT / "EXCLUSIVE_PORTFOLIO_REPLAY_2026-11-29.md"

EXPECTED_SOURCE_SHA256 = "39305de94fd39e5cb3e4fbce8991e8cc1911fef3bb8d51a9f1934fdc3427cc9b"
MODELS = (
    "A_migration_breakout",
    "A_value_rejection",
    "B_refined_baseline",
    "C_migration_context",
    "C_rejection_context",
)
EXIT_BAR_DURATION = timedelta(minutes=1)


@dataclass(frozen=True)
class Trade:
    model: str
    session_date: str
    signal: datetime
    entry: datetime
    exit_bar_start: datetime
    exit_exclusive: datetime
    side: int
    net_usd: float
    reason: str


def _timestamp(value: Any, label: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{label} must be an ISO timestamp string")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{label} has invalid timestamp: {value}") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError(f"{label} must include a timezone")
    return result


def _number(value: Any, label: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{label} must be numeric, not boolean")
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be numeric") from exc
    if not math.isfinite(result):
        raise ValueError(f"{label} must be finite")
    return result


def load_trades(path: Path = SOURCE) -> tuple[dict[str, Any], str, list[Trade]]:
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_SOURCE_SHA256:
        raise ValueError("frozen source SHA-256 mismatch; re-audit before using changed ledgers")
    report = json.loads(raw.decode("utf-8-sig"))
    if report.get("status") != "exploratory_ohlcv_profile_proxy_not_fabio_reproduction":
        raise ValueError("unexpected source status; refusing to mix different research baselines")
    if report.get("sessions") != 132:
        raise ValueError("expected frozen 132-session source")
    execution = report.get("execution", {})
    if execution.get("instrument") != "MNQ" or execution.get("contracts") != 1:
        raise ValueError("expected one MNQ contract per source trade")
    expected_execution = {
        "point_value_usd": 2.0,
        "round_trip_fee_usd": 1.5,
        "slippage_points_per_side": 0.25,
        "stop_points": 20.0,
        "target_points": 30.0,
        "max_holding_bars": 15,
        "stop_first_if_both_touched": True,
    }
    if any(execution.get(key) != value for key, value in expected_execution.items()):
        raise ValueError("frozen execution assumptions changed; re-audit before replay")
    if set(report.get("ledgers", {})) != set(MODELS):
        raise ValueError("source model set differs from frozen five-proxy baseline")

    trades: list[Trade] = []
    for model in MODELS:
        previous_exit_exclusive: datetime | None = None
        previous_signal: datetime | None = None
        count = 0
        net = 0.0
        for session in report["ledgers"][model]:
            session_date = str(session.get("date", ""))
            date.fromisoformat(session_date)
            ledger = session.get("ledger")
            if not isinstance(ledger, list) or len(ledger) != session.get("trades"):
                raise ValueError(f"{model} {session_date}: ledger count mismatch")
            for raw_trade in ledger:
                signal = _timestamp(raw_trade.get("signal"), f"{model} signal")
                entry = _timestamp(raw_trade.get("entry"), f"{model} entry")
                exit_bar = _timestamp(raw_trade.get("exit"), f"{model} exit")
                if not signal < entry <= exit_bar:
                    raise ValueError(f"{model} {session_date}: invalid signal/entry/exit chronology")
                if any(ts.second or ts.microsecond for ts in (signal, entry, exit_bar)):
                    raise ValueError(f"{model} {session_date}: timestamps must be minute aligned")
                if entry - signal != timedelta(minutes=1):
                    raise ValueError(f"{model} {session_date}: entry must be the next 1-minute bar")
                if exit_bar - entry > timedelta(minutes=execution["max_holding_bars"]):
                    raise ValueError(f"{model} {session_date}: trade exceeds frozen max holding bars")
                if signal.date().isoformat() != session_date:
                    raise ValueError(f"{model} {session_date}: signal date mismatch")
                if previous_signal is not None and signal <= previous_signal:
                    raise ValueError(f"{model}: signals are not strictly chronological")
                exit_exclusive = exit_bar + EXIT_BAR_DURATION
                if previous_exit_exclusive is not None and entry < previous_exit_exclusive:
                    raise ValueError(f"{model} {session_date}: same-model trades overlap")
                side = raw_trade.get("side")
                if type(side) is not int or side not in (-1, 1):
                    raise ValueError(f"{model} {session_date}: invalid side")
                pnl = _number(raw_trade.get("net"), f"{model} net")
                reason = str(raw_trade.get("reason", "unknown"))
                trades.append(Trade(
                    model=model,
                    session_date=session_date,
                    signal=signal,
                    entry=entry,
                    exit_bar_start=exit_bar,
                    exit_exclusive=exit_exclusive,
                    side=side,
                    net_usd=pnl,
                    reason=reason,
                ))
                previous_signal = signal
                previous_exit_exclusive = exit_exclusive
                count += 1
                net += pnl
        source_summary = report["summary"][model]
        if count != source_summary.get("trades"):
            raise ValueError(f"{model}: total trade count does not reconcile")
        if round(net, 2) != round(float(source_summary.get("net_usd")), 2):
            raise ValueError(f"{model}: total net does not reconcile")
    return report, digest, trades


def trade_metrics(trades: list[Trade]) -> dict[str, Any]:
    values = [t.net_usd for t in trades]
    gross_profit = sum(x for x in values if x > 0)
    gross_loss = -sum(x for x in values if x < 0)
    equity = peak = max_dd = 0.0
    losing_streak = max_losing_streak = 0
    for value in values:
        equity += value
        peak = max(peak, equity)
        max_dd = max(max_dd, peak - equity)
        losing_streak = losing_streak + 1 if value < 0 else 0
        max_losing_streak = max(max_losing_streak, losing_streak)
    count = len(values)
    return {
        "trades": count,
        "wins": sum(v > 0 for v in values),
        "losses": sum(v < 0 for v in values),
        "flat": sum(v == 0 for v in values),
        "win_rate_pct": round(100 * sum(v > 0 for v in values) / count, 4) if count else None,
        "profit_factor": round(gross_profit / gross_loss, 6) if gross_loss else (None if not gross_profit else "infinite"),
        "gross_profit_usd": round(gross_profit, 2),
        "gross_loss_usd": round(gross_loss, 2),
        "net_usd": round(sum(values), 2),
        "mean_trade_usd": round(statistics.mean(values), 4) if count else None,
        "median_trade_usd": round(statistics.median(values), 4) if count else None,
        "max_closed_trade_drawdown_usd": round(max_dd, 2),
        "max_consecutive_losses": max_losing_streak,
    }


def _group_by_entry(trades: list[Trade]) -> list[tuple[datetime, list[Trade]]]:
    grouped: dict[datetime, list[Trade]] = defaultdict(list)
    for trade in trades:
        grouped[trade.entry].append(trade)
    return [(entry, sorted(group, key=lambda t: (t.signal, t.model))) for entry, group in sorted(grouped.items())]


def replay_exclusive(
    trades: list[Trade],
    priority_order: tuple[str, ...] | None = None,
    reject_simultaneous_ties: bool = True,
) -> dict[str, Any]:
    """One MNQ position at a time; ties either all rejected or resolved by fixed priority."""
    if priority_order is not None and (len(priority_order) != len(MODELS) or set(priority_order) != set(MODELS)):
        raise ValueError("priority_order must contain each frozen model exactly once")
    rank = {model: index for index, model in enumerate(priority_order or MODELS)}
    selected: list[Trade] = []
    skipped: list[dict[str, str]] = []
    active_until: datetime | None = None
    tie_groups = tie_candidates = overlap_candidates = 0

    for entry, group in _group_by_entry(trades):
        if active_until is not None and entry < active_until:
            overlap_candidates += len(group)
            for trade in group:
                skipped.append({"model": trade.model, "signal": trade.signal.isoformat(),
                                "entry": trade.entry.isoformat(), "reason": "position_already_open"})
            continue

        if len(group) > 1:
            tie_groups += 1
            tie_candidates += len(group)
            if reject_simultaneous_ties:
                for trade in group:
                    skipped.append({"model": trade.model, "signal": trade.signal.isoformat(),
                                    "entry": trade.entry.isoformat(), "reason": "simultaneous_entry_tie_rejected"})
                continue
            winner = min(group, key=lambda t: (rank[t.model], t.signal, t.model))
            for trade in group:
                if trade is not winner:
                    skipped.append({"model": trade.model, "signal": trade.signal.isoformat(),
                                    "entry": trade.entry.isoformat(), "reason": f"simultaneous_tie_lost_to_{winner.model}"})
        else:
            winner = group[0]

        selected.append(winner)
        active_until = winner.exit_exclusive

    selected.sort(key=lambda t: (t.entry, t.signal, t.model))
    skipped.sort(key=lambda r: (r["entry"], r["signal"], r["model"]))
    metrics = trade_metrics(selected)
    metrics.update({
        "candidate_trades": len(trades),
        "selected_trades": len(selected),
        "skipped_trades": len(skipped),
        "skipped_while_position_open": overlap_candidates,
        "simultaneous_entry_tie_groups": tie_groups,
        "candidates_in_simultaneous_tie_groups": tie_candidates,
        "one_position_at_a_time": True,
        "exit_bar_occupancy_minutes": 1,
        "tie_policy": "reject_all" if reject_simultaneous_ties else "fixed_priority",
        "priority_order": list(priority_order) if priority_order else None,
        "selected_by_model": {model: Counter(t.model for t in selected).get(model, 0) for model in MODELS},
        "skipped_by_model": {model: Counter(row["model"] for row in skipped).get(model, 0) for model in MODELS},
        "skipped_by_reason": dict(Counter(row["reason"] for row in skipped)),
    })
    return {"metrics": metrics, "selected": selected, "skipped": skipped}


def pairwise_overlap_counts(trades: list[Trade]) -> dict[str, dict[str, int]]:
    output = {model: {} for model in MODELS}
    by_model = {model: sorted((t for t in trades if t.model == model), key=lambda t: t.entry) for model in MODELS}
    for i, left in enumerate(MODELS):
        for right in MODELS[i + 1:]:
            a = by_model[left]
            b = by_model[right]
            overlaps = 0
            for ta in a:
                for tb in b:
                    if ta.entry < tb.exit_exclusive and tb.entry < ta.exit_exclusive:
                        overlaps += 1
            output[left][right] = overlaps
            output[right][left] = overlaps
    for model in MODELS:
        output[model][model] = 0
    return output


def _quantile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("cannot calculate quantile of empty values")
    position = (len(ordered) - 1) * p
    low = math.floor(position)
    high = math.ceil(position)
    if low == high:
        return ordered[low]
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def priority_sensitivity(trades: list[Trade]) -> dict[str, Any]:
    rows = []
    for order in itertools.permutations(MODELS):
        result = replay_exclusive(trades, order, reject_simultaneous_ties=False)
        metrics = result["metrics"]
        rows.append({
            "priority_order": list(order),
            "net_usd": metrics["net_usd"],
            "trades": metrics["trades"],
            "profit_factor": metrics["profit_factor"],
            "max_closed_trade_drawdown_usd": metrics["max_closed_trade_drawdown_usd"],
        })
    nets = [float(row["net_usd"]) for row in rows]
    return {
        "permutations_tested": len(rows),
        "positive_net_permutations": sum(value > 0 for value in nets),
        "negative_net_permutations": sum(value < 0 for value in nets),
        "flat_net_permutations": sum(value == 0 for value in nets),
        "net_usd_min": round(min(nets), 2),
        "net_usd_p05": round(_quantile(nets, 0.05), 2),
        "net_usd_median": round(statistics.median(nets), 2),
        "net_usd_p95": round(_quantile(nets, 0.95), 2),
        "net_usd_max": round(max(nets), 2),
        "trades_min": min(row["trades"] for row in rows),
        "trades_median": statistics.median(row["trades"] for row in rows),
        "trades_max": max(row["trades"] for row in rows),
        "max_drawdown_min_usd": round(min(row["max_closed_trade_drawdown_usd"] for row in rows), 2),
        "max_drawdown_median_usd": round(statistics.median(row["max_closed_trade_drawdown_usd"] for row in rows), 2),
        "max_drawdown_max_usd": round(max(row["max_closed_trade_drawdown_usd"] for row in rows), 2),
        "all_orders": rows,
        "warning": "Sensitivity envelope only; no priority order is selected from these outcomes.",
    }


def build_report(report: dict[str, Any], digest: str, trades: list[Trade]) -> dict[str, Any]:
    neutral = replay_exclusive(trades, reject_simultaneous_ties=True)
    sensitivity = priority_sensitivity(trades)
    standalone = {
        model: trade_metrics([trade for trade in trades if trade.model == model])
        for model in MODELS
    }
    overlap = pairwise_overlap_counts(trades)
    gross_independent_net = round(sum(t.net_usd for t in trades), 2)
    selected = neutral["selected"]
    session_dates = sorted(str(row["date"]) for row in report["session_results"][MODELS[0]])
    reference_dates = set(session_dates)
    for model in MODELS:
        dates = {str(row["date"]) for row in report["session_results"][model]}
        if dates != reference_dates:
            raise ValueError(f"{model}: source session dates do not align")
    daily: dict[str, float] = {day: 0.0 for day in session_dates}
    months = sorted({day[:7] for day in session_dates})
    monthly: dict[str, float] = {month: 0.0 for month in months}
    for trade in selected:
        daily[trade.session_date] += trade.net_usd
        monthly[trade.session_date[:7]] += trade.net_usd
    positive_days = sum(value > 0 for value in daily.values())
    negative_days = sum(value < 0 for value in daily.values())
    flat_days = sum(value == 0 for value in daily.values())
    positive_months = [month for month, value in sorted(monthly.items()) if value > 0]
    negative_months = [month for month, value in sorted(monthly.items()) if value < 0]

    return {
        "status": "one_position_trade_level_hypothetical_not_oos_not_live",
        "source_report": "reports/amt_ohlcv_multiday_132.json",
        "source_sha256": digest,
        "source_sessions": report["sessions"],
        "source_date_range": report["date_range"],
        "instrument": "MNQ",
        "contracts": 1,
        "point_value_usd": 2.0,
        "source_costs": report["execution"],
        "candidate_trade_count": len(trades),
        "independent_books_gross_net_usd": gross_independent_net,
        "standalone_model_metrics": standalone,
        "cross_model_pairwise_overlapping_trade_pairs": overlap,
        "neutral_exclusive_policy": {
            "description": "Earliest executable entry wins; if multiple models enter at the exact same timestamp, reject all tied candidates; skip any candidate whose entry occurs before the active position's exit bar closes.",
            "metrics": neutral["metrics"],
            "daily_net_usd": dict(sorted(daily.items())),
            "monthly_net_usd": dict(sorted(monthly.items())),
            "total_sessions": len(session_dates),
            "positive_sessions": positive_days,
            "negative_sessions": negative_days,
            "flat_sessions": flat_days,
            "positive_months": positive_months,
            "negative_months": negative_months,
        },
        "fixed_priority_sensitivity_120": sensitivity,
        "assumptions": [
            "Source ledgers already include the frozen one-MNQ trade P&L, $1.50 round-trip fee and 0.25-point per-side slippage; no extra cost is added.",
            "Each trade's exit timestamp is interpreted as the start of its 1-minute exit bar; the position is held until that bar ends.",
            "At most one position is active across all five research proxies.",
            "Signals whose entry falls during an open position are discarded, not queued or shifted to a later price.",
            "Exact simultaneous entry ties are all discarded in the neutral policy to avoid inventing model priority.",
            "The 120 fixed-priority permutations are a sensitivity envelope only and are not used to select a profitable ordering.",
        ],
        "limitations": [
            "The five models are research proxies, not authenticated reproductions of the proprietary strategies.",
            "All 132 sessions were previously inspected during development; no result here is out-of-sample.",
            "The source outcomes were simulated from 1-minute OHLC bars; intrabar ordering, bid/ask spread, queue position, latency and real fills are unknown.",
            "One-minute exit-bar occupancy is conservative but cannot recover the true intrabar exit instant.",
            "C variants derive from A/B logic; treating them as competing signal sources does not make them independent strategies.",
            "This diagnostic does not optimize model weights, risk, parameters or entry/exit rules.",
            "A positive outcome under any priority permutation would be a selection-sensitive in-sample artifact until independently validated.",
        ],
        "historical_replay_rebuilt": False,
        "live_trading_authorized": False,
    }


def write_outputs(result: dict[str, Any], neutral: dict[str, Any]) -> None:
    OUT_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    for path, rows in (
        (OUT_TRADES, [asdict(t) for t in neutral["selected"]]),
        (OUT_SKIPPED, neutral["skipped"]),
    ):
        with path.open("w", newline="", encoding="utf-8-sig") as handle:
            if rows:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
                writer.writeheader()
                for row in rows:
                    writer.writerow({
                        key: value.isoformat() if isinstance(value, datetime) else value
                        for key, value in row.items()
                    })
            else:
                handle.write("")

    policy = result["neutral_exclusive_policy"]
    metrics = policy["metrics"]
    sensitivity = result["fixed_priority_sensitivity_120"]
    lines = [
        "# Trade-level exclusive A/B/C portfolio replay",
        "",
        "Date: 2026-11-29 | Research-only | One MNQ position at a time",
        "",
        f"- Source sessions: {result['source_sessions']} ({result['source_date_range'][0]} to {result['source_date_range'][1]})",
        f"- Frozen source SHA-256: {result['source_sha256']}",
        f"- Candidate trades across five proxies: {result['candidate_trade_count']}",
        f"- Independent-book aggregate net (five full-size books): USD {result['independent_books_gross_net_usd']:.2f}",
        "",
        "## Neutral first-entry policy",
        "",
        "The earliest executable entry is accepted. Exact simultaneous entry ties are all rejected. Any entry during an open position is skipped. An exit occupies its full 1-minute exit bar.",
        "",
        "| Metric | Result |",
        "|---|---:|",
        f"| Selected trades | {metrics['selected_trades']} |",
        f"| Skipped candidates | {metrics['skipped_trades']} |",
        f"| Skipped while a position was open | {metrics['skipped_while_position_open']} |",
        f"| Simultaneous tie groups rejected | {metrics['simultaneous_entry_tie_groups']} |",
        f"| Net P&L | USD {metrics['net_usd']:.2f} |",
        f"| Trade-level PF | {metrics['profit_factor']} |",
        f"| Win rate | {metrics['win_rate_pct']}% |",
        f"| Max closed-trade drawdown | USD {metrics['max_closed_trade_drawdown_usd']:.2f} |",
        f"| Max consecutive losses | {metrics['max_consecutive_losses']} |",
        f"| Positive / negative / flat sessions | {policy['positive_sessions']} / {policy['negative_sessions']} / {policy['flat_sessions']} of {policy['total_sessions']} |",
        f"| Negative months | {len(policy['negative_months'])} / {len(policy['monthly_net_usd'])} |",
        "",
        "### Selected trade count by proxy",
        "",
    ]
    lines.extend(f"- {model}: {count}" for model, count in metrics["selected_by_model"].items())
    lines += [
        "",
        "### Monthly result under the neutral policy",
        "",
        "| Month | Net USD |",
        "|---|---:|",
    ]
    for month, value in policy["monthly_net_usd"].items():
        lines.append(f"| {month} | {value:.2f} |")
    lines += [
        "",
        "## Cross-model overlap pairs",
        "",
        "| Model | " + " | ".join(MODELS) + " |",
        "|---|" + "|".join(["---:"] * len(MODELS)) + "|",
    ]
    overlap = result["cross_model_pairwise_overlapping_trade_pairs"]
    for model in MODELS:
        lines.append("| " + model + " | " + " | ".join(str(overlap[model][other]) for other in MODELS) + " |")
    lines += [
        "",
        "## Fixed-priority sensitivity (all 120 permutations)",
        "",
        "| Metric | Result |",
        "|---|---:|",
        f"| Positive-net priority orders | {sensitivity['positive_net_permutations']} / 120 |",
        f"| Net minimum | USD {sensitivity['net_usd_min']:.2f} |",
        f"| Net 5th percentile | USD {sensitivity['net_usd_p05']:.2f} |",
        f"| Net median | USD {sensitivity['net_usd_median']:.2f} |",
        f"| Net 95th percentile | USD {sensitivity['net_usd_p95']:.2f} |",
        f"| Net maximum | USD {sensitivity['net_usd_max']:.2f} |",
        f"| Trade count min / median / max | {sensitivity['trades_min']} / {sensitivity['trades_median']} / {sensitivity['trades_max']} |",
        "",
        "The priority orders are not ranked or selected. A positive maximum is not evidence of a valid strategy.",
        "",
        "## Standalone frozen proxies",
        "",
        "| Proxy | Trades | Net USD | PF |",
        "|---|---:|---:|---:|",
    ]
    for model, item in result["standalone_model_metrics"].items():
        lines.append(f"| {model} | {item['trades']} | {item['net_usd']:.2f} | {item['profit_factor']} |")
    lines += [
        "",
        "## Limitations and controls",
        "",
    ]
    lines.extend(f"- {item}" for item in result["limitations"])
    lines.extend(f"- {item}" for item in result["assumptions"])
    lines += [
        "",
        "## Reproducibility",
        "",
        "Run py -3 exclusive_portfolio_replay.py. Outputs: reports/exclusive_portfolio_replay_2026-11-29.json, reports/exclusive_portfolio_selected_trades_2026-11-29.csv, and reports/exclusive_portfolio_skipped_trades_2026-11-29.csv.",
        "",
        "No strategy parameters were changed. No broker, orders or live feed are connected.",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    report, digest, trades = load_trades()
    result = build_report(report, digest, trades)
    neutral = replay_exclusive(trades, reject_simultaneous_ties=True)
    write_outputs(result, neutral)
    print(json.dumps({
        "status": result["status"],
        "candidate_trades": result["candidate_trade_count"],
        "neutral_policy": result["neutral_exclusive_policy"]["metrics"],
        "priority_sensitivity": {
            key: value for key, value in result["fixed_priority_sensitivity_120"].items()
            if key != "all_orders" and key != "warning"
        },
        "outputs": [str(p.relative_to(ROOT)) for p in (OUT_JSON, OUT_TRADES, OUT_SKIPPED, OUT_MD)],
        "live_trading_authorized": False,
    }, indent=2))


if __name__ == "__main__":
    main()
