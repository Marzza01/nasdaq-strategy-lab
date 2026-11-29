"""Directional and monthly stability audit of frozen A/B OHLCV proxies."""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "reports" / "amt_ohlcv_multiday_132.json"
MODELS = ("A_migration_breakout", "A_value_rejection", "B_refined_baseline")


def load_source(path=SOURCE):
    raw = path.read_bytes()
    report = json.loads(raw.decode("utf-8"))
    if report.get("sessions") != 132:
        raise ValueError("expected frozen 132-session source report")
    if report.get("status") != "exploratory_ohlcv_profile_proxy_not_fabio_reproduction":
        raise ValueError("unexpected source report status")
    for model in MODELS:
        if model not in report.get("ledgers", {}) or model not in report.get("summary", {}):
            raise ValueError(f"missing source model: {model}")
        if any(model not in month_models for month_models in report.get("monthly", {}).values()):
            raise ValueError(f"missing monthly source model: {model}")
    return report, hashlib.sha256(raw).hexdigest()


def flatten_model(report, model):
    trades = []
    session_rows = report["ledgers"][model]
    previous_signal = None
    for session in session_rows:
        day = session["date"]
        previous_exit = None
        if len(session["ledger"]) != session["trades"]:
            raise ValueError(f"{model} {day}: session trade count does not reconcile")
        for trade in session["ledger"]:
            signal, entry, exit_ = (trade[k] for k in ("signal", "entry", "exit"))
            if signal[:10] != day or not signal < entry <= exit_:
                raise ValueError(f"{model} {day}: invalid trade chronology")
            if previous_exit is not None and signal <= previous_exit:
                raise ValueError(f"{model} {day}: overlapping positions")
            if previous_signal is not None and signal <= previous_signal:
                raise ValueError(f"{model}: ledger is not chronologically ordered")
            previous_exit = exit_
            previous_signal = signal
            trades.append(dict(trade))
    return trades


def metrics(trades):
    nets = [float(t["net"]) for t in trades]
    gross_profit = sum(x for x in nets if x > 0)
    gross_loss = -sum(x for x in nets if x < 0)
    equity = peak = drawdown = 0.0
    streak = max_streak = 0
    for net in nets:
        equity += net
        peak = max(peak, equity)
        drawdown = max(drawdown, peak - equity)
        streak = streak + 1 if net < 0 else 0
        max_streak = max(max_streak, streak)
    count = len(trades)
    return {
        "trades": count,
        "wins": sum(x > 0 for x in nets),
        "losses": sum(x < 0 for x in nets),
        "win_rate_pct": round(100 * sum(x > 0 for x in nets) / count, 2) if count else None,
        "profit_factor": round(gross_profit / gross_loss, 4) if gross_loss else None,
        "net_usd": round(sum(nets), 2),
        "mean_trade_usd": round(sum(nets) / count, 2) if count else None,
        "closed_trade_drawdown_usd": round(drawdown, 2),
        "max_consecutive_losses": max_streak,
    }


def by_month(trades):
    grouped = defaultdict(list)
    for trade in trades:
        grouped[trade["signal"][:7]].append(trade)
    return {month: metrics(rows) for month, rows in sorted(grouped.items())}


def by_direction(trades):
    output = {}
    for side, label in ((1, "long"), (-1, "short")):
        output[label] = metrics([t for t in trades if int(t["side"]) == side])
    return output


def build_outputs(report):
    monthly_rows = []
    direction_rows = []
    monthly_direction_rows = []
    leave_rows = []
    cost_rows = []
    summaries = {}
    for model in MODELS:
        trades = flatten_model(report, model)
        total = metrics(trades)
        monthly = by_month(trades)
        direction = by_direction(trades)
        source_summary = report["summary"][model]
        if total["trades"] != source_summary["trades"] or total["net_usd"] != source_summary["net_usd"]:
            raise ValueError(f"{model}: ledger does not reconcile to source summary")
        for month, values in monthly.items():
            source_month = report["monthly"][month][model]
            if values["trades"] != source_month["trades"] or values["net_usd"] != source_month["net_usd"]:
                raise ValueError(f"{model} {month}: ledger does not reconcile to source monthly summary")
            monthly_rows.append({"model": model, "month": month, **values})
            for side, label in ((1, "long"), (-1, "short")):
                side_trades = [t for t in trades if t["signal"][:7] == month and int(t["side"]) == side]
                monthly_direction_rows.append({
                    "model": model, "month": month, "direction": label, **metrics(side_trades)
                })
        for label, values in direction.items():
            direction_rows.append({"model": model, "direction": label, **values})
        for month, values in monthly.items():
            remaining = [t for t in trades if t["signal"][:7] != month]
            leave_rows.append({"model": model, "excluded_month": month, **metrics(remaining)})
        for extra in (0.0, 0.5, 1.0, 2.0, 5.0):
            stressed = [dict(t, net=float(t["net"]) - extra) for t in trades]
            cost_rows.append({
                "model": model, "extra_round_trip_cost_usd": extra, **metrics(stressed)
            })
        positive_months = [m for m, v in monthly.items() if v["net_usd"] > 0]
        negative_months = [m for m, v in monthly.items() if v["net_usd"] < 0]
        positive_month_gross = sum(monthly[m]["net_usd"] for m in positive_months)
        top_two = sorted(positive_months, key=lambda m: monthly[m]["net_usd"], reverse=True)[:2]
        summaries[model] = {
            **total,
            "positive_months": positive_months,
            "negative_months": negative_months,
            "top_two_positive_months": top_two,
            "top_two_positive_months_net_usd": round(sum(monthly[m]["net_usd"] for m in top_two), 2),
            "top_two_share_of_positive_month_net_pct": (
                round(100 * sum(monthly[m]["net_usd"] for m in top_two) / positive_month_gross, 2)
                if positive_month_gross else None
            ),
            "net_excluding_top_two_positive_months_usd": round(
                total["net_usd"] - sum(monthly[m]["net_usd"] for m in top_two), 2
            ),
            "direction": direction,
        }
    return summaries, monthly_rows, direction_rows, monthly_direction_rows, leave_rows, cost_rows


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    report, digest = load_source()
    summaries, monthly, direction, monthly_direction, leave, cost = build_outputs(report)
    output = {
        "status": "in_sample_stability_diagnostic_not_oos_validation",
        "source_report": "reports/amt_ohlcv_multiday_132.json",
        "source_sha256": digest,
        "sessions": report["sessions"],
        "date_range": report["date_range"],
        "execution_assumptions": report["execution"],
        "models": summaries,
        "limitations": [
            "All 132 sessions were used during model development; this is not an untouched holdout.",
            "A variants are OHLCV profile proxies, not Fabio's proprietary order-flow method.",
            "B_refined_baseline is a mechanical IFVG/invalidation proxy, not Fede's complete 2026 strategy.",
            "Fills are simulated from one-minute OHLC; intrabar order, spread, queue, latency and true fills are unknown.",
            "Monthly and directional splits are diagnostics, not permission to select a profitable subset.",
        ],
    }
    reports = ROOT / "reports"
    (reports / "ab_stability_audit.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    write_csv(reports / "ab_stability_monthly.csv", monthly)
    write_csv(reports / "ab_stability_direction.csv", direction)
    write_csv(reports / "ab_stability_monthly_direction.csv", monthly_direction)
    write_csv(reports / "ab_stability_leave_one_month_out.csv", leave)
    write_csv(reports / "ab_stability_cost_stress.csv", cost)

    lines = [
        "# A/B proxy stability audit - 2026-11-29", "",
        "Frozen ledger audit only. No model parameters or signals were changed.", "",
        f"Source SHA-256: {digest}. Sessions: 132. Dates: {report['date_range'][0]} to {report['date_range'][1]}.",
        "", "## Aggregate results", "",
        "| Model | Trades | Win rate | PF | Net | Mean/trade | Closed DD | Max loss streak |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for model, value in summaries.items():
        lines.append(
            f"| {model} | {value['trades']} | {value['win_rate_pct']:.2f}% | {value['profit_factor']} | "
            f"USD {value['net_usd']:.2f} | USD {value['mean_trade_usd']:.2f} | "
            f"USD {value['closed_trade_drawdown_usd']:.2f} | {value['max_consecutive_losses']} |"
        )
    lines += ["", "## Monthly results", "", "| Model | Month | Trades | Win rate | PF | Net |",
              "|---|---|---:|---:|---:|---:|"]
    for row in monthly:
        lines.append(
            f"| {row['model']} | {row['month']} | {row['trades']} | {row['win_rate_pct']}% | "
            f"{row['profit_factor']} | USD {row['net_usd']:.2f} |"
        )
    lines += ["", "## Directional results", "", "| Model | Direction | Trades | Win rate | PF | Net |",
              "|---|---|---:|---:|---:|---:|"]
    for row in direction:
        lines.append(
            f"| {row['model']} | {row['direction']} | {row['trades']} | {row['win_rate_pct']}% | "
            f"{row['profit_factor']} | USD {row['net_usd']:.2f} |"
        )
    lines += ["", "## Leave-one-month-out sensitivity", "",
              "| Model | Excluded month | Remaining trades | Remaining net | PF |",
              "|---|---|---:|---:|---:|"]
    for row in leave:
        lines.append(
            f"| {row['model']} | {row['excluded_month']} | {row['trades']} | "
            f"USD {row['net_usd']:.2f} | {row['profit_factor']} |"
        )
    lines += ["", "## Cost stress", "", "| Model | Extra cost/trade | Net | PF |",
              "|---|---:|---:|---:|"]
    for row in cost:
        lines.append(
            f"| {row['model']} | USD {row['extra_round_trip_cost_usd']:.2f} | "
            f"USD {row['net_usd']:.2f} | {row['profit_factor']} |"
        )
    lines += ["", "## Interpretation", ""]
    for model, value in summaries.items():
        lines.append(
            f"- {model}: {len(value['positive_months'])} positive months and "
            f"{len(value['negative_months'])} negative months; long net "
            f"USD {value['direction']['long']['net_usd']:.2f}, short net "
            f"USD {value['direction']['short']['net_usd']:.2f}."
        )
    lines += ["", "## Limitations", ""]
    lines.extend(f"- {item}" for item in output["limitations"])
    lines += ["", "No direction-only or month-only variant is promoted. A/B remain frozen research proxies; validation requires the actual strategy definitions, reliable fills, and a new untouched chronological sample.", ""]
    (ROOT / "AB_STABILITY_AUDIT_2026-11-29.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(output, indent=2))
    print("MONTH_ROWS", len(monthly), "DIRECTION_ROWS", len(direction),
          "MONTH_DIRECTION_ROWS", len(monthly_direction), "LEAVE_OUT_ROWS", len(leave),
          "COST_ROWS", len(cost))


if __name__ == "__main__":
    main()
