"""Stability audit for hybrid C variants using the frozen 132-session ledger."""
from __future__ import annotations
import csv
import json
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "reports" / "amt_ohlcv_multiday_132.json"
OUT_JSON = ROOT / "reports" / "hybrid_c_stability_audit.json"
OUT_CSV = ROOT / "reports" / "hybrid_c_monthly_stability.csv"
OUT_DIRECTION_CSV = ROOT / "reports" / "hybrid_c_monthly_direction.csv"
OUT_MD = ROOT / "HYBRID_C_STABILITY_AUDIT_2026-11-29.md"
MODELS = ("C_migration_context", "C_rejection_context")
EXTRA_COSTS = (0.0, 0.5, 18.0 / 21.0, 1.0, 2.0, 5.0)


def flatten_sessions(sessions):
    trades = []
    for session in sessions:
        session_date = session.get("date")
        for item in session.get("ledger", []):
            trade = dict(item)
            trade["date"] = session_date or str(item.get("signal", ""))[:10]
            trade["net"] = float(item["net"])
            trades.append(trade)
    return sorted(trades, key=lambda x: (x.get("signal", ""), x.get("date", "")))


def profit_factor(values):
    gross_win = sum(x for x in values if x > 0)
    gross_loss = -sum(x for x in values if x < 0)
    if gross_loss == 0:
        return None
    return round(gross_win / gross_loss, 6)


def max_losing_streak(trades):
    best = current = 0
    for trade in trades:
        if trade["net"] < 0:
            current += 1
            best = max(best, current)
        else:
            current = 0
    return best


def max_drawdown(trades):
    equity = peak = worst = 0.0
    for trade in trades:
        equity += trade["net"]
        peak = max(peak, equity)
        worst = max(worst, peak - equity)
    return round(worst, 2)


def trade_metrics(trades):
    values = [float(t["net"]) for t in trades]
    wins = [x for x in values if x > 0]
    losses = [x for x in values if x < 0]
    avg_win = mean(wins) if wins else None
    avg_loss = mean(losses) if losses else None
    be = (abs(avg_loss) / (avg_win + abs(avg_loss))) if avg_win is not None and avg_loss is not None else None
    return {
        "trades": len(values),
        "wins": len(wins),
        "losses": len(losses),
        "flats": len(values) - len(wins) - len(losses),
        "net_usd": round(sum(values), 2),
        "win_rate_pct": round(100 * len(wins) / len(values), 2) if values else None,
        "profit_factor": profit_factor(values),
        "avg_win_usd": round(avg_win, 2) if avg_win is not None else None,
        "avg_loss_usd": round(avg_loss, 2) if avg_loss is not None else None,
        "breakeven_win_rate_pct": round(100 * be, 2) if be is not None else None,
        "win_rate_minus_breakeven_pp": round(100 * (len(wins) / len(values) - be), 2) if values and be is not None else None,
        "mean_trade_usd": round(mean(values), 2) if values else None,
        "median_trade_usd": round(median(values), 2) if values else None,
        "best_trade_usd": round(max(values), 2) if values else None,
        "worst_trade_usd": round(min(values), 2) if values else None,
        "max_losing_streak": max_losing_streak(trades),
        "trade_sequence_max_drawdown_usd": max_drawdown(trades),
        "break_even_additional_cost_per_trade_usd": round(sum(values) / len(values), 4) if values else None,
    }


def monthly_rows(trades):
    groups = {}
    for trade in trades:
        groups.setdefault(trade["date"][:7], []).append(trade)
    rows = []
    for month in sorted(groups):
        subset = groups[month]
        m = trade_metrics(subset)
        rows.append({"month": month, **m})
    return rows


def monthly_direction_rows(trades):
    months = sorted({t["date"][:7] for t in trades})
    rows = []
    for month in months:
        for side, label in ((1, "long"), (-1, "short")):
            subset = [t for t in trades if t["date"][:7] == month and int(t.get("side", 0)) == side]
            rows.append({"month": month, "direction": label, **trade_metrics(subset)})
    return rows


def audit_model(sessions, expected_monthly):
    trades = flatten_sessions(sessions)
    months = monthly_rows(trades)
    monthly_net = {row["month"]: row["net_usd"] for row in months}
    total = sum(t["net"] for t in trades)
    month_exclusion = [
        {"excluded_month": month, "remaining_net_usd": round(total - net, 2), "excluded_month_net_usd": net}
        for month, net in sorted(monthly_net.items())
    ]
    all_months = []
    reconciliation = []
    for month, expected in sorted(expected_monthly.items()):
        actual = next((r for r in months if r["month"] == month), None)
        month_metrics = actual if actual else trade_metrics([])
        actual_trades = month_metrics["trades"]
        actual_net = month_metrics["net_usd"]
        all_months.append({"month": month, **month_metrics})
        if actual_trades != expected.get("trades") or abs(actual_net - float(expected.get("net_usd", 0))) > 0.001:
            reconciliation.append({"month": month, "expected_trades": expected.get("trades"), "actual_trades": actual_trades, "expected_net_usd": expected.get("net_usd"), "actual_net_usd": actual_net})
    sessions_with_trades = [s for s in sessions if s.get("trades", 0) > 0]
    pos_sessions = sum(float(s.get("net_usd", 0)) > 0 for s in sessions)
    neg_sessions = sum(float(s.get("net_usd", 0)) < 0 for s in sessions)
    flat_sessions = len(sessions) - pos_sessions - neg_sessions
    values = [t["net"] for t in trades]
    costs = []
    for extra in EXTRA_COSTS:
        adjusted = [x - extra for x in values]
        costs.append({"additional_cost_per_trade_usd": round(extra, 4), "net_usd": round(sum(adjusted), 2), "profit_factor": profit_factor(adjusted)})
    positive_months = [r for r in months if r["net_usd"] > 0]
    negative_months = [r for r in months if r["net_usd"] < 0]
    positive_month_gross = sum(r["net_usd"] for r in positive_months)
    top_two_positive = sum(sorted((r["net_usd"] for r in positive_months), reverse=True)[:2])
    by_direction = {}
    direction_leave_one_month_out = {}
    direction_month_concentration = {}
    monthly_by_direction = monthly_direction_rows(trades)
    for side, label in ((1, "long"), (-1, "short")):
        side_trades = [t for t in trades if int(t.get("side", 0)) == side]
        by_direction[label] = trade_metrics(side_trades)
        side_month_net = {}
        for trade in side_trades:
            side_month_net.setdefault(trade["date"][:7], 0.0)
            side_month_net[trade["date"][:7]] += trade["net"]
        side_total = sum(t["net"] for t in side_trades)
        direction_leave_one_month_out[label] = [
            {"excluded_month": month, "remaining_net_usd": round(side_total - net, 2), "excluded_month_net_usd": round(net, 2)}
            for month, net in sorted(side_month_net.items())
        ]
        positive_side_months = sorted(((month, net) for month, net in side_month_net.items() if net > 0), key=lambda x: x[1], reverse=True)
        top_two_side_months = positive_side_months[:2]
        top_two_side_net = sum(net for _, net in top_two_side_months)
        direction_month_concentration[label] = {
            "positive_months": [{"month": month, "net_usd": round(net, 2)} for month, net in positive_side_months],
            "top_two_positive_months": [{"month": month, "net_usd": round(net, 2)} for month, net in top_two_side_months],
            "top_two_positive_months_share_pct": round(100 * top_two_side_net / sum(net for _, net in positive_side_months), 2) if positive_side_months else None,
            "net_excluding_top_two_positive_months_usd": round(side_total - top_two_side_net, 2),
        }
    return {
        "metrics": trade_metrics(trades),
        "sessions": {"total": len(sessions), "with_trades": len(sessions_with_trades), "positive": pos_sessions, "negative": neg_sessions, "flat": flat_sessions},
        "monthly": all_months,
        "months_with_profit": len(positive_months),
        "months_with_loss": len(negative_months),
        "positive_month_gross_usd": round(positive_month_gross, 2),
        "top_two_positive_months_share_pct": round(100 * top_two_positive / positive_month_gross, 2) if positive_month_gross else None,
        "leave_one_month_out": month_exclusion,
        "additional_cost_sensitivity": costs,
        "by_direction": by_direction,
        "monthly_by_direction": monthly_by_direction,
        "direction_leave_one_month_out": direction_leave_one_month_out,
        "direction_month_concentration": direction_month_concentration,
        "source_monthly_reconciliation_errors": reconciliation,
        "trades": trades,
    }


def build_report(data):
    report = {
        "status": "diagnostic_of_frozen_exploratory_sample_not_oos_validation",
        "source_report": "reports/amt_ohlcv_multiday_132.json",
        "date_range": data["date_range"],
        "sessions": data["sessions"],
        "instrument": data["execution"]["instrument"],
        "execution_assumptions": data["execution"],
        "models": {},
        "limitations": [
            "The 132 sessions are exploratory and were already used during model development; they are not an untouched holdout.",
            "A and C are profile/volume-at-typical-price OHLCV proxies, not verified reproductions of Fabio's proprietary order-flow method.",
            "Fills are inferred from 1-minute OHLC bars; intrabar path, queue, latency and quote-aware slippage are unavailable.",
            "Month-exclusion results are sensitivity diagnostics, not independent out-of-sample tests.",
            "The bootstrap in the source report is descriptive and must not be interpreted as a future profitability probability.",
        ],
    }
    csv_rows = []
    direction_csv_rows = []
    for model in MODELS:
        expected = {month: data["monthly"][month][model] for month in data["monthly"]}
        audit = audit_model(data["ledgers"][model], expected)
        report["models"][model] = {k: v for k, v in audit.items() if k != "trades"}
        for row in audit["monthly"]:
            csv_rows.append({"model": model, **row})
        for row in audit["monthly_by_direction"]:
            direction_csv_rows.append({"model": model, **row})
    return report, csv_rows, direction_csv_rows


def write_outputs(report, csv_rows, direction_csv_rows):
    OUT_JSON.parent.mkdir(exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["model", "month", "trades", "wins", "losses", "flats", "net_usd", "win_rate_pct", "profit_factor", "avg_win_usd", "avg_loss_usd"])
        writer.writeheader()
        for row in csv_rows:
            writer.writerow({k: row.get(k) for k in writer.fieldnames})
    with OUT_DIRECTION_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["model", "month", "direction", "trades", "wins", "losses", "net_usd", "win_rate_pct", "profit_factor"])
        writer.writeheader()
        for row in direction_csv_rows:
            writer.writerow({k: row.get(k) for k in writer.fieldnames})
    lines = [
        "# Auditor?a de estabilidad del modelo h?brido C ? 2026-11-29", "",
        "## Alcance", "",
        "Auditor?a reproducible de los ledgers congelados de `C_migration_context` y `C_rejection_context` en las 132 sesiones de la muestra com?n. No cambia par?metros ni genera nuevas se?ales.", "",
        "Supuestos heredados: 1 MNQ, $2/punto, comisi?n $1.50 round-trip, 0.25 puntos de deslizamiento por lado, stop 20 puntos, objetivo 30 puntos y stop-first si ambos niveles aparecen en la misma vela.", "",
        "## Resumen por variante", "",
        "| Variante | Trades | Win rate | PF | Neto | BE win rate | Neto/trade |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, model in report["models"].items():
        m = model["metrics"]
        lines.append(f"| {name} | {m['trades']} | {m['win_rate_pct']}% | {m['profit_factor']} | ${m['net_usd']:.2f} | {m['breakeven_win_rate_pct']}% | ${m['mean_trade_usd']:.2f} |")
    lines += ["", "## Distribuci?n mensual", "", "| Variante | Mes | Trades | W | L | Neto |", "|---|---|---:|---:|---:|---:|"]
    for name, model in report["models"].items():
        for row in model["monthly"]:
            lines.append(f"| {name} | {row['month']} | {row['trades']} | {row['wins']} | {row['losses']} | ${row['net_usd']:.2f} |")
    lines += ["", "## Prueba de exclusi?n de un mes", "", "El c?lculo resta cada mes al total completo para medir cu?nto depende el agregado de ese mes. No es un backtest fuera de muestra.", ""]
    for name, model in report["models"].items():
        lines.append(f"### {name}")
        for row in model["leave_one_month_out"]:
            lines.append(f"- Excluyendo {row['excluded_month']}: ${row['remaining_net_usd']:.2f}")
        lines.append("")
    lines += ["## Costes adicionales hipot?ticos", "", "| Variante | Coste extra/trade | Neto recalculado | PF |", "|---|---:|---:|---:|"]
    for name, model in report["models"].items():
        for row in model["additional_cost_sensitivity"]:
            lines.append(f"| {name} | ${row['additional_cost_per_trade_usd']:.3f} | ${row['net_usd']:.2f} | {row['profit_factor']} |")
    lines += ["", "## Diagn?stico y l?mites", ""]
    for limitation in report["limitations"]:
        lines.append(f"- {limitation}")
    lines += ["", "### Sensibilidad direccional del C rechazo", ""]
    short_loo = report["models"]["C_rejection_context"]["direction_leave_one_month_out"]["short"]
    for row in short_loo:
        lines.append(f"- Excluyendo {row['excluded_month']} de los shorts: ${row['remaining_net_usd']:.2f}")
    short_concentration = report["models"]["C_rejection_context"]["direction_month_concentration"]["short"]
    top_two_months = ", ".join(row["month"] for row in short_concentration["top_two_positive_months"])
    lines.append(f"- Excluyendo juntos los dos meses short m?s rentables ({top_two_months}): ${short_concentration['net_excluding_top_two_positive_months_usd']:.2f} en shorts.")
    lines += ["", "No se modifican reglas ni se promueve ninguna variante a dinero real. El siguiente paso es terminar la validaci?n independiente de A y B, definir el router de r?gimen con reglas pre-registradas y comparar C2/C3 con C1 congelado en un tramo cronol?gico intacto.", ""]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")


def main():
    data = json.loads(SOURCE.read_text(encoding="utf-8-sig"))
    report, rows, direction_rows = build_report(data)
    errors = {name: model["source_monthly_reconciliation_errors"] for name, model in report["models"].items() if model["source_monthly_reconciliation_errors"]}
    if errors:
        raise SystemExit(f"MONTHLY RECONCILIATION FAILED: {errors}")
    write_outputs(report, rows, direction_rows)
    for name, model in report["models"].items():
        print(name, json.dumps({"metrics": model["metrics"], "sessions": model["sessions"], "months_with_profit": model["months_with_profit"], "months_with_loss": model["months_with_loss"], "top_two_positive_months_share_pct": model["top_two_positive_months_share_pct"], "leave_one_month_out": model["leave_one_month_out"], "cost_sensitivity": model["additional_cost_sensitivity"]}, ensure_ascii=False))
    print("OUTPUTS", OUT_JSON, OUT_CSV, OUT_DIRECTION_CSV, OUT_MD)

if __name__ == "__main__":
    main()
