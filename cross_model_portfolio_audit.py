"""Fixed-weight cross-model portfolio diagnostic for the frozen 132-session proxy sample.

This is a daily P&L compatibility audit, not a trade-level execution simulator,
portfolio optimizer, out-of-sample validation, or profitability claim.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import statistics
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "reports" / "amt_ohlcv_multiday_132.json"
OUT_JSON = ROOT / "reports" / "cross_model_portfolio_audit_2026-11-29.json"
OUT_CSV = ROOT / "reports" / "cross_model_portfolio_daily_2026-11-29.csv"
OUT_MD = ROOT / "CROSS_MODEL_PORTFOLIO_AUDIT_2026-11-29.md"

MODEL_KEYS = (
    "A_migration_breakout",
    "A_value_rejection",
    "B_refined_baseline",
    "C_migration_context",
    "C_rejection_context",
)
PORTFOLIO_WEIGHTS = {
    "equal_five_sleeves": {key: 0.2 for key in MODEL_KEYS},
    "equal_A_B_C_families": {
        "A_migration_breakout": 1 / 6,
        "A_value_rejection": 1 / 6,
        "B_refined_baseline": 1 / 3,
        "C_migration_context": 1 / 6,
        "C_rejection_context": 1 / 6,
    },
}
COST_STRESS_USD_PER_TRADE = (0.0, 1.0, 2.0, 5.0)


def _finite_number(value: Any, label: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{label} must be numeric, not boolean")
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be numeric") from exc
    if not math.isfinite(result):
        raise ValueError(f"{label} must be finite")
    return result


def _extract_daily_matrix(report: dict[str, Any]) -> tuple[list[str], dict[str, dict[str, dict[str, float]]]]:
    session_results = report.get("session_results")
    if not isinstance(session_results, dict):
        raise ValueError("source report is missing session_results")
    missing_models = sorted(set(MODEL_KEYS) - set(session_results))
    if missing_models:
        raise ValueError(f"source report is missing models: {missing_models}")

    by_model: dict[str, dict[str, dict[str, float]]] = {}
    for model in MODEL_KEYS:
        rows = session_results[model]
        if not isinstance(rows, list) or not rows:
            raise ValueError(f"{model} must contain a non-empty session list")
        indexed: dict[str, dict[str, float]] = {}
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError(f"{model} contains a non-object session row")
            session_date = str(row.get("date", ""))
            try:
                date.fromisoformat(session_date)
            except ValueError as exc:
                raise ValueError(f"{model} has invalid session date: {session_date}") from exc
            if session_date in indexed:
                raise ValueError(f"{model} has duplicate session date: {session_date}")
            trades = _finite_number(row.get("trades"), f"{model} {session_date} trades")
            if trades < 0 or not trades.is_integer():
                raise ValueError(f"{model} {session_date} trades must be a non-negative integer")
            net = _finite_number(row.get("net_usd"), f"{model} {session_date} net_usd")
            indexed[session_date] = {"trades": trades, "net_usd": net}
        by_model[model] = indexed

    reference_dates = sorted(by_model[MODEL_KEYS[0]])
    reference_set = set(reference_dates)
    for model, indexed in by_model.items():
        if set(indexed) != reference_set:
            missing = sorted(reference_set - set(indexed))
            extra = sorted(set(indexed) - reference_set)
            raise ValueError(f"{model} session dates do not align; missing={missing}, extra={extra}")
    declared_sessions = report.get("sessions")
    if declared_sessions is not None and int(declared_sessions) != len(reference_dates):
        raise ValueError(
            f"declared sessions ({declared_sessions}) do not match aligned rows ({len(reference_dates)})"
        )
    return reference_dates, by_model


def _max_drawdown(values: list[float]) -> float:
    cumulative = 0.0
    peak = 0.0
    drawdown = 0.0
    for value in values:
        cumulative += value
        peak = max(peak, cumulative)
        drawdown = max(drawdown, peak - cumulative)
    return round(drawdown, 4)


def _max_losing_streak(values: list[float]) -> int:
    current = longest = 0
    for value in values:
        current = current + 1 if value < 0 else 0
        longest = max(longest, current)
    return longest


def _metrics(
    values: list[float],
    trade_equivalents: float,
    weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    positive_sum = sum(value for value in values if value > 0)
    negative_abs = -sum(value for value in values if value < 0)
    total = sum(values)
    stress = {}
    for extra_cost in COST_STRESS_USD_PER_TRADE:
        stress[f"{extra_cost:.2f}"] = round(total - extra_cost * trade_equivalents, 4)
    return {
        "sessions": len(values),
        "trade_equivalents": round(trade_equivalents, 4),
        "net_usd": round(total, 4),
        "session_profit_factor": round(positive_sum / negative_abs, 6) if negative_abs else None,
        "positive_sessions": sum(value > 0 for value in values),
        "negative_sessions": sum(value < 0 for value in values),
        "flat_sessions": sum(value == 0 for value in values),
        "positive_session_pct": round(100 * sum(value > 0 for value in values) / len(values), 4) if values else None,
        "mean_session_usd": round(statistics.mean(values), 4) if values else None,
        "stdev_session_usd": round(statistics.pstdev(values), 4) if values else None,
        "best_session_usd": round(max(values), 4) if values else None,
        "worst_session_usd": round(min(values), 4) if values else None,
        "max_daily_equity_drawdown_usd": _max_drawdown(values),
        "max_consecutive_losing_sessions": _max_losing_streak(values),
        "additional_cost_sensitivity_net_usd": stress,
        "weights": {key: round(value, 8) for key, value in weights.items()} if weights else None,
    }


def _pearson(left: list[float], right: list[float]) -> float | None:
    if len(left) != len(right) or len(left) < 2:
        return None
    if statistics.pstdev(left) == 0 or statistics.pstdev(right) == 0:
        return None
    return round(statistics.correlation(left, right), 6)


def build_audit(report: dict[str, Any], source_sha256: str = "not-provided") -> dict[str, Any]:
    dates, matrix = _extract_daily_matrix(report)
    model_daily = {
        model: [matrix[model][session_date]["net_usd"] for session_date in dates]
        for model in MODEL_KEYS
    }
    model_trades = {
        model: sum(matrix[model][session_date]["trades"] for session_date in dates)
        for model in MODEL_KEYS
    }

    model_metrics = {
        model: _metrics(model_daily[model], model_trades[model])
        for model in MODEL_KEYS
    }

    portfolio_daily: dict[str, list[float]] = {}
    portfolio_metrics: dict[str, Any] = {}
    for name, weights in PORTFOLIO_WEIGHTS.items():
        if set(weights) != set(MODEL_KEYS) or not math.isclose(sum(weights.values()), 1.0, abs_tol=1e-10):
            raise ValueError(f"{name} weights must cover every model and sum to one")
        daily = [
            sum(model_daily[model][index] * weights[model] for model in MODEL_KEYS)
            for index in range(len(dates))
        ]
        trade_equivalents = sum(model_trades[model] * weights[model] for model in MODEL_KEYS)
        portfolio_daily[name] = daily
        portfolio_metrics[name] = _metrics(daily, trade_equivalents, weights)

    correlation = {}
    loss_overlap = {}
    for left in MODEL_KEYS:
        correlation[left] = {}
        loss_overlap[left] = {}
        for right in MODEL_KEYS:
            correlation[left][right] = _pearson(model_daily[left], model_daily[right])
            loss_overlap[left][right] = sum(
                a < 0 and b < 0 for a, b in zip(model_daily[left], model_daily[right])
            )

    monthly: dict[str, dict[str, Any]] = {}
    for index, session_date in enumerate(dates):
        month = session_date[:7]
        monthly.setdefault(month, {"sessions": 0, "models": {}, "portfolios": {}})
        monthly[month]["sessions"] += 1
        for model in MODEL_KEYS:
            monthly[month]["models"][model] = monthly[month]["models"].get(model, 0.0) + model_daily[model][index]
        for name in PORTFOLIO_WEIGHTS:
            monthly[month]["portfolios"][name] = monthly[month]["portfolios"].get(name, 0.0) + portfolio_daily[name][index]
    for month_data in monthly.values():
        month_data["models"] = {key: round(value, 4) for key, value in month_data["models"].items()}
        month_data["portfolios"] = {key: round(value, 4) for key, value in month_data["portfolios"].items()}

    daily_rows = []
    for index, session_date in enumerate(dates):
        row: dict[str, Any] = {"date": session_date}
        for model in MODEL_KEYS:
            row[f"{model}_net_usd"] = round(model_daily[model][index], 4)
        for name in PORTFOLIO_WEIGHTS:
            row[f"{name}_net_usd"] = round(portfolio_daily[name][index], 4)
        daily_rows.append(row)

    return {
        "status": "fixed_weight_daily_overlay_not_execution_or_oos_validation",
        "source_report": "reports/amt_ohlcv_multiday_132.json",
        "source_sha256": source_sha256,
        "source_chronology": report.get("chronology"),
        "sessions": len(dates),
        "date_range": [dates[0], dates[-1]],
        "instrument": report.get("execution", {}).get("instrument", "MNQ"),
        "source_status": report.get("status"),
        "model_metrics": model_metrics,
        "portfolio_metrics": portfolio_metrics,
        "daily_pnl_correlation": correlation,
        "pairwise_shared_losing_sessions": loss_overlap,
        "monthly_net_usd": monthly,
        "daily_rows": daily_rows,
        "portfolio_definitions": {
            "equal_five_sleeves": "20% weight in each of the five frozen proxies; total normalized exposure weight = 100%.",
            "equal_A_B_C_families": "One-third weight per family: A split equally across its two variants, B assigned one-third, C split equally across its two variants.",
        },
        "limitations": [
            "All 132 sessions were already inspected during development; this is not an untouched holdout or prospective validation.",
            "The five inputs are OHLCV-based research proxies, not complete reproductions of the proprietary A/B/C strategies.",
            "This is a daily aggregated P&L overlay. It does not model simultaneous positions, intraday capital conflicts, order priority, margin, or trade-level portfolio drawdown.",
            "Fractional sleeve weights are analytical exposure normalization; 0.2 MNQ or 1/6 MNQ is not directly executable as a single futures contract.",
            "The fixed weights were specified for a diagnostic comparison, not optimized or selected from the sample.",
            "Costs already embedded in the source are retained. Additional-cost sensitivity is linear and uses weighted trade-equivalents; it is not a fill simulation.",
            "The source data are OHLCV proxies and do not provide multi-day executed order flow, BBO, MBP, or MBO.",
            "A positive daily overlay would still not establish a tradable edge; a negative overlay cannot be repaired by relabeling the portfolio.",
        ],
    }


def write_outputs(audit: dict[str, Any]) -> None:
    OUT_JSON.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    fieldnames = list(audit["daily_rows"][0])
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(audit["daily_rows"])

    lines = [
        "# Cross-model portfolio compatibility audit",
        "",
        "Date: 2026-11-29 | Fixed weights | Daily P&L overlay only",
        "",
        "**Purpose:** test whether the five existing A/B/C OHLCV proxies offset one another under two predeclared equal-weight schemes. This is not a portfolio optimizer, trade-level execution simulator, or out-of-sample test.",
        "",
        f"- Sessions: {audit['sessions']} ({audit['date_range'][0]} to {audit['date_range'][-1]})",
        f"- Source status: {audit['source_status']}",
        f"- Source SHA-256: {audit['source_sha256']}",
        "",
        "## Standalone model diagnostics",
        "",
        "| Proxy | Trades | Net USD | Session PF | Positive sessions | Max daily DD USD |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for model, metrics in audit["model_metrics"].items():
        lines.append(
            f"| {model} | {metrics['trade_equivalents']:.0f} | {metrics['net_usd']:.2f} | "
            f"{metrics['session_profit_factor']:.3f} | {metrics['positive_sessions']} | "
            f"{metrics['max_daily_equity_drawdown_usd']:.2f} |"
        )
    lines += [
        "",
        "## Fixed-weight portfolio overlays",
        "",
        "| Overlay | Weighted trade equivalents | Net USD | Session PF | Positive sessions | Max daily DD USD |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, metrics in audit["portfolio_metrics"].items():
        lines.append(
            f"| {name} | {metrics['trade_equivalents']:.2f} | {metrics['net_usd']:.2f} | "
            f"{metrics['session_profit_factor']:.3f} | {metrics['positive_sessions']} | "
            f"{metrics['max_daily_equity_drawdown_usd']:.2f} |"
        )
    lines += [
        "",
        "## Additional cost sensitivity",
        "",
        "| Overlay | +$0/trade | +$1/trade | +$2/trade | +$5/trade |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, metrics in audit["portfolio_metrics"].items():
        stress = metrics["additional_cost_sensitivity_net_usd"]
        lines.append(
            f"| {name} | {stress['0.00']:.2f} | {stress['1.00']:.2f} | "
            f"{stress['2.00']:.2f} | {stress['5.00']:.2f} |"
        )
    lines += [
        "",
        "## Daily P&L correlation matrix",
        "",
        "| Model | " + " | ".join(MODEL_KEYS) + " |",
        "|---|" + "|".join(["---:"] * len(MODEL_KEYS)) + "|",
    ]
    for left in MODEL_KEYS:
        cells = []
        for right in MODEL_KEYS:
            value = audit["daily_pnl_correlation"][left][right]
            cells.append("n/a" if value is None else f"{value:.3f}")
        lines.append("| " + left + " | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Monthly net P&L (USD)",
        "",
        "| Month | " + " | ".join(MODEL_KEYS) + " | Equal five | Equal A/B/C |",
        "|---|" + "|".join(["---:"] * (len(MODEL_KEYS) + 2)) + "|",
    ]
    for month, month_data in audit["monthly_net_usd"].items():
        cells = [f"{month_data['models'][model]:.2f}" for model in MODEL_KEYS]
        cells += [
            f"{month_data['portfolios']['equal_five_sleeves']:.2f}",
            f"{month_data['portfolios']['equal_A_B_C_families']:.2f}",
        ]
        lines.append("| " + month + " | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Interpretation",
        "",
        "- The overlays are fixed, not optimized. No best-weight combination is selected.",
        "- Session profit factor is calculated from positive and negative daily P&L totals; it is not trade-level profit factor.",
        "- Pairwise correlations use daily net P&L, not percentage returns. Low correlation alone does not imply diversification benefit when the components have negative expectancy.",
        "- The portfolio weights normalize exposure to one MNQ-equivalent unit. Fractional MNQ sleeves are not directly executable.",
        "- C_rejection_context is only +USD 18 across 21 trades in the source sample; its small sample and instability do not establish an edge.",
        "- The equal-weight overlays remain materially negative. Combining the proxies does not solve their negative expectancy.",
        "- Review monthly results and the daily CSV before any further hypothesis. Do not promote a model or enable live execution from this diagnostic.",
        "",
        "## Limitations",
        "",
    ]
    lines.extend(f"- {item}" for item in audit["limitations"])
    lines += [
        "",
        "## Reproducibility",
        "",
        "Run py -3 cross_model_portfolio_audit.py. Outputs: reports/cross_model_portfolio_audit_2026-11-29.json, reports/cross_model_portfolio_daily_2026-11-29.csv, and this report.",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    if not SOURCE.is_file():
        raise FileNotFoundError(SOURCE)
    source_bytes = SOURCE.read_bytes()
    report = json.loads(source_bytes.decode("utf-8-sig"))
    audit = build_audit(report, hashlib.sha256(source_bytes).hexdigest())
    write_outputs(audit)
    print(json.dumps({
        "status": audit["status"],
        "sessions": audit["sessions"],
        "date_range": audit["date_range"],
        "model_net_usd": {key: value["net_usd"] for key, value in audit["model_metrics"].items()},
        "portfolio_net_usd": {key: value["net_usd"] for key, value in audit["portfolio_metrics"].items()},
        "outputs": [str(path.relative_to(ROOT)) for path in (OUT_JSON, OUT_CSV, OUT_MD)],
    }, indent=2))


if __name__ == "__main__":
    main()
