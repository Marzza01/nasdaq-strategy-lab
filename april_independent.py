"""Five-session external OHLCV sample for B-proxy diagnostics only."""
import csv
import hashlib
import io
import json
import pathlib
import zipfile
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pyarrow.parquet as pq
import backtest as engine
import mnq_multiday as multi

ROOT = pathlib.Path(__file__).resolve().parent
NY = ZoneInfo("America/New_York")
SAMPLE = ROOT / "data" / "marketparquet" / "sample.zip"
MODEL_KEYS = ("baseline_ifvg_invalidation", "sweep_inversion_retest")


def localize_marketparquet_timestamp(timestamp):
    """MarketParquet timestamps are naive US/Eastern bar opens."""
    if timestamp.tzinfo is not None:
        raise ValueError("expected naive US/Eastern timestamp from MarketParquet")
    return timestamp.replace(tzinfo=NY).astimezone(timezone.utc)


def load_sessions(path=SAMPLE):
    sessions = {}
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    with zipfile.ZipFile(path) as archive:
        readme = archive.read("README.txt").decode("utf-8", errors="replace")
        if "timestamp (US/Eastern bar open)" not in readme:
            raise ValueError("sample README does not declare US/Eastern bar-open timestamps")
        if "futures continuous and ratio-adjusted" not in readme:
            raise ValueError("sample README does not declare continuous ratio-adjusted futures")
        for filename in sorted(archive.namelist()):
            if not (filename.startswith("by_date/futures_1min/") and filename.endswith(".parquet")):
                continue
            table = pq.read_table(io.BytesIO(archive.read(filename)))
            for row in table.to_pylist():
                if row["symbol"] != "MNQ":
                    continue
                local = row["timestamp"]
                if local.tzinfo is not None:
                    raise ValueError("unexpected timezone-aware source timestamp")
                minute = local.hour * 60 + local.minute
                if not 570 <= minute < 690:
                    continue
                o, h, l, c, volume = (float(row[k]) for k in ("open", "high", "low", "close", "volume"))
                if not (l <= min(o, c) <= max(o, c) <= h) or volume < 0:
                    raise ValueError(f"invalid OHLCV row in {filename}")
                day = local.date().isoformat()
                sessions.setdefault(day, []).append({
                    "t": localize_marketparquet_timestamp(local),
                    "o": o, "h": h, "l": l, "c": c,
                    "v": volume, "d": 0, "pv": c * volume,
                })
    for day, bars in sessions.items():
        bars.sort(key=lambda bar: bar["t"])
        if len(bars) != 120:
            raise ValueError(f"{day}: expected 120 MNQ RTH bars, got {len(bars)}")
        for previous, current in zip(bars, bars[1:]):
            if (current["t"] - previous["t"]).total_seconds() != 60:
                raise ValueError(f"{day}: missing or duplicated one-minute bar")
        first = bars[0]["t"].astimezone(NY)
        last = bars[-1]["t"].astimezone(NY)
        if (first.hour, first.minute) != (9, 30) or (last.hour, last.minute) != (11, 29):
            raise ValueError(f"{day}: unexpected local session boundaries")
    if sorted(sessions) != [f"2026-04-{day:02d}" for day in range(6, 11)]:
        raise ValueError(f"unexpected sample dates: {sorted(sessions)}")
    return dict(sorted(sessions.items())), digest


def run_models(sessions, cost=1.50, slippage=0.25, verify_causality=True):
    previous = (engine.POINT, engine.COST, engine.SLIP)
    engine.POINT, engine.COST, engine.SLIP = 2.0, float(cost), float(slippage)
    results = {name: [] for name in MODEL_KEYS}
    try:
        for day, bars in sorted(sessions.items()):
            baseline = engine.signals(bars)
            refined = multi.refined(bars)
            if any(row[0] != 0 for row in baseline):
                raise AssertionError("OHLCV-only sample unexpectedly generated order-flow A signals")
            if verify_causality:
                for end in range(1, len(bars) + 1):
                    if engine.signals(bars[:end]) != baseline[:end]:
                        raise AssertionError(f"baseline lookahead detected: {day}, prefix {end}")
                    if multi.refined(bars[:end]) != refined[:end]:
                        raise AssertionError(f"refined lookahead detected: {day}, prefix {end}")
            for name, signals in zip(MODEL_KEYS, (baseline, refined), strict=True):
                result = engine.simulate(bars, signals, 1)
                result["date"] = day
                previous_exit = None
                for trade in result["ledger"]:
                    signal_time = datetime.fromisoformat(trade["signal"])
                    entry_time = datetime.fromisoformat(trade["entry"])
                    exit_time = datetime.fromisoformat(trade["exit"])
                    if not signal_time < entry_time <= exit_time:
                        raise AssertionError(f"invalid trade chronology in {day}: {trade}")
                    if (entry_time - signal_time).total_seconds() != 60:
                        raise AssertionError(f"entry is not next bar open in {day}: {trade}")
                    if previous_exit is not None and signal_time <= previous_exit:
                        raise AssertionError(f"overlapping positions in {day}: {trade}")
                    previous_exit = exit_time
                results[name].append(result)
    finally:
        engine.POINT, engine.COST, engine.SLIP = previous
    return results


def flatten_trades(rows):
    return [trade for row in rows for trade in row["ledger"]]


def trade_metrics(trades):
    nets = [float(trade["net"]) for trade in trades]
    gross_profit = sum(value for value in nets if value > 0)
    gross_loss = -sum(value for value in nets if value < 0)
    equity = peak = drawdown = 0.0
    loss_streak = max_loss_streak = 0
    for value in nets:
        equity += value
        peak = max(peak, equity)
        drawdown = max(drawdown, peak - equity)
        loss_streak = loss_streak + 1 if value < 0 else 0
        max_loss_streak = max(max_loss_streak, loss_streak)
    count = len(trades)
    long_trades = [trade for trade in trades if int(trade["side"]) == 1]
    short_trades = [trade for trade in trades if int(trade["side"]) == -1]
    return {
        "trades": count,
        "wins": sum(value > 0 for value in nets),
        "losses": sum(value < 0 for value in nets),
        "win_rate": round(sum(value > 0 for value in nets) / count, 4) if count else None,
        "profit_factor": round(gross_profit / gross_loss, 4) if gross_loss else None,
        "net_usd": round(sum(nets), 2),
        "expectancy_usd_per_trade": round(sum(nets) / count, 2) if count else None,
        "max_drawdown_closed_usd": round(drawdown, 2),
        "max_consecutive_losses": max_loss_streak,
        "long_trades": len(long_trades),
        "long_net_usd": round(sum(float(t["net"]) for t in long_trades), 2),
        "short_trades": len(short_trades),
        "short_net_usd": round(sum(float(t["net"]) for t in short_trades), 2),
        "exit_reasons": {
            reason: sum(trade["reason"] == reason for trade in trades)
            for reason in sorted({trade["reason"] for trade in trades})
        },
    }


def build_daily_rows(results):
    output = []
    for model, rows in results.items():
        for row in rows:
            metrics = trade_metrics(row["ledger"])
            output.append({"model": model, "date": row["date"], **metrics})
    return output


def build_sensitivity(sessions):
    output = []
    for extra_cost in (0.0, 0.5, 1.0, 2.0, 3.0, 5.0):
        results = run_models(sessions, cost=1.50 + extra_cost, verify_causality=False)
        for model, rows in results.items():
            metrics = trade_metrics(flatten_trades(rows))
            output.append({
                "model": model, "stress_type": "extra_round_trip_cost_usd",
                "stress_value": extra_cost, **metrics,
            })
    for slippage in (0.25, 0.50, 0.75, 1.00, 1.50):
        results = run_models(sessions, cost=1.50, slippage=slippage, verify_causality=False)
        for model, rows in results.items():
            metrics = trade_metrics(flatten_trades(rows))
            output.append({
                "model": model, "stress_type": "slippage_points_per_side",
                "stress_value": slippage, **metrics,
            })
    return output


def write_csv(path, rows):
    if not rows:
        raise ValueError(f"no rows for {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _write_markdown(path, digest, campaign, daily, sensitivity):
    lines = [
        "# April external sample audit - 2026-11-29", "",
        "Five-session diagnostic only. Both tested variants are B-style OHLCV proxies, not Fede's full strategy. Fabio A is not evaluated.", "",
        f"Source SHA-256: {digest}. Dates: 2026-04-06 to 2026-04-10. MNQ continuous ratio-adjusted series, 120 one-minute bars per day, 09:30-11:29 US/Eastern.",
        "", "## Campaign metrics", "",
        "| Model | Trades | Win rate | PF | Net | Expectancy/trade | Closed DD | Max loss streak | Long net | Short net |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for model, metrics in campaign.items():
        lines.append(
            f"| {model} | {metrics['trades']} | {metrics['win_rate']:.2%} | {metrics['profit_factor']} | "
            f"USD {metrics['net_usd']:.2f} | USD {metrics['expectancy_usd_per_trade']:.2f} | "
            f"USD {metrics['max_drawdown_closed_usd']:.2f} | {metrics['max_consecutive_losses']} | "
            f"USD {metrics['long_net_usd']:.2f} | USD {metrics['short_net_usd']:.2f} |"
        )
    lines += ["", "## Daily net", "", "| Model | Date | Trades | Wins | Net | Closed DD |", "|---|---|---:|---:|---:|---:|"]
    for row in daily:
        lines.append(
            f"| {row['model']} | {row['date']} | {row['trades']} | {row['wins']} | "
            f"USD {row['net_usd']:.2f} | USD {row['max_drawdown_closed_usd']:.2f} |"
        )
    lines += ["", "## Cost stress", "", "| Model | Extra cost/trade | Trades | Net | PF |", "|---|---:|---:|---:|---:|"]
    for row in sensitivity:
        if row["stress_type"] == "extra_round_trip_cost_usd":
            lines.append(
                f"| {row['model']} | USD {row['stress_value']:.2f} | {row['trades']} | "
                f"USD {row['net_usd']:.2f} | {row['profit_factor']} |"
            )
    lines += ["", "## Slippage stress", "", "| Model | Slippage points/side | Trades | Net | PF |",
              "|---|---:|---:|---:|---:|"]
    for row in sensitivity:
        if row["stress_type"] == "slippage_points_per_side":
            lines.append(
                f"| {row['model']} | {row['stress_value']:.2f} | {row['trades']} | "
                f"USD {row['net_usd']:.2f} | {row['profit_factor']} |"
            )
    development = json.loads((ROOT / "reports" / "amt_ohlcv_multiday_132.json").read_text(encoding="utf-8"))
    same_proxy = development["summary"]["B_refined_baseline"]
    april_proxy = campaign["sweep_inversion_retest"]
    lines += [
        "", "## Same sweep/inversion proxy across the two datasets", "",
        "| Dataset | Sessions | Trades | PF | Net |",
        "|---|---:|---:|---:|---:|",
        f"| MarketParquet April 6-10 | 5 | {april_proxy['trades']} | {april_proxy['profit_factor']} | USD {april_proxy['net_usd']:.2f} |",
        f"| MultiAlphas May 26-Nov 25 | {development['sessions']} | {same_proxy['trades']} | {same_proxy['profit_factor']} | USD {same_proxy['net_usd']:.2f} |",
        "",
        "The sweep/inversion variant calls the same mnq_multiday.refined function and uses the same backtest simulator and fee/slippage/stop/target assumptions in both runs. The April sample is only five sessions, predates the later development window, and comes from a different continuous futures archive. This disagreement is a warning about sample size, regime and source comparability; it is not evidence of a robust edge or a valid forward holdout.",
        "", "## Execution and causality checks", "",
              "- All five sessions contain 120 contiguous MNQ one-minute bars, from 09:30 through 11:29 ET.",
              "- Source timestamps are documented as naive US/Eastern bar opens; conversion uses the America/New_York timezone database, not a hard-coded UTC offset.",
              "- Every prefix of every session was replayed for both variants; earlier signals remained unchanged when later bars were appended.",
              "- Every simulated entry occurs at the next bar open; trade ledgers are chronological and positions do not overlap.",
              "- The OHLCV source has no aggressor-side delta. The Fabio/order-flow component is zero and is excluded from this check.",
              "", "## Interpretation limits", ""]
    lines.extend(f"- {item}" for item in [
        "Five sessions are too few for a statistical conclusion or robust holdout.",
        "Both evaluated models are B-style OHLCV proxies, not Fede's complete 2026 strategy.",
        "No Fabio A model is evaluated because OHLCV contains no aggressor-side delta; the A signal component is zero.",
        "Continuous ratio-adjusted futures prices are not verified dated-contract fills.",
        "OHLC bars cannot resolve intrabar path, queue priority, bid/ask spread or latency.",
        "The sample has already been inspected, predates the May-November development period, and must not be treated as a future untouched holdout.",
    ])
    lines += ["", "The April sample is now considered consumed for research and must not be reused as an untouched holdout. A larger, dated-contract sample and a separately reserved chronological holdout are still required.", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    sessions, digest = load_sessions()
    results = run_models(sessions)
    campaign = {model: trade_metrics(flatten_trades(rows)) for model, rows in results.items()}
    daily = build_daily_rows(results)
    sensitivity = build_sensitivity(sessions)
    development = json.loads((ROOT / "reports" / "amt_ohlcv_multiday_132.json").read_text(encoding="utf-8"))
    same_proxy = development["summary"]["B_refined_baseline"]
    april_refined = campaign["sweep_inversion_retest"]
    report = {
        "status": "five_session_external_ohlcv_diagnostic_not_validated",
        "source": "MarketParquet fixed sample",
        "source_sha256": digest,
        "dates": list(sessions),
        "timezone": "US/Eastern source timestamps, converted with ZoneInfo",
        "bars_per_session": 120,
        "session_local": "09:30-11:29 ET bar opens",
        "contracts": "MNQ continuous ratio-adjusted series; dated contract not identified",
        "assumptions": {"point_value_usd": 2.0, "round_trip_cost_usd": 1.50,
                        "slippage_points_per_side": 0.25, "stop_points": 20, "target_points": 30},
        "order_flow_a_component": "not_evaluated; d=0 in OHLCV sample",
        "model_definitions": {
            "baseline_ifvg_invalidation": "backtest.signals(bars)[1]; three-bar gap invalidation proxy without sweep, POI or Daily Bias.",
            "sweep_inversion_retest": "mnq_multiday.refined(bars)[1]; same function and execution assumptions as B_refined_baseline in the 132-session report.",
        },
        "cross_sample_comparison_same_refined_proxy": {
            "april_2026_04_06_to_10": {
                "sessions": 5, "trades": april_refined["trades"],
                "profit_factor": april_refined["profit_factor"], "net_usd": april_refined["net_usd"],
            },
            "development_2026_05_26_to_11_25": {
                "sessions": development["sessions"], "trades": same_proxy["trades"],
                "profit_factor": same_proxy["profit_factor"], "net_usd": same_proxy["net_usd"],
            },
            "interpretation": "The same sweep/inversion code was positive in five earlier sessions and negative across the later 132-session development sample. The five-session week is too small, chronologically earlier, and sourced from a different continuous futures archive; this is a regime/data-source discrepancy, not out-of-sample validation.",
        },
        "models": campaign,
        "daily": daily,
        "sensitivity": sensitivity,
        "limitations": [
            "Five sessions are too few for a statistical conclusion or robust holdout.",
            "Both evaluated models are B-style OHLCV proxies, not Fede's complete 2026 strategy.",
            "No Fabio A model is evaluated because OHLCV contains no aggressor-side delta; the A signal component is zero.",
            "Continuous ratio-adjusted futures prices are not verified dated-contract fills.",
            "OHLC bars cannot resolve intrabar path, queue priority, bid/ask spread or latency.",
            "The sample has already been inspected, predates the May-November development period, and must not be treated as a future untouched holdout.",
        ],
    }
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    (reports / "april_independent_audit.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    legacy_rows = {
        "baseline": results["baseline_ifvg_invalidation"],
        "sweep_inversion_retest": results["sweep_inversion_retest"],
    }
    legacy_summary = {}
    for name, rows in legacy_rows.items():
        metrics = trade_metrics(flatten_trades(rows))
        legacy_summary[name] = {
            "sessions": len(rows),
            "trades": metrics["trades"],
            "wins": metrics["wins"],
            "net_usd": metrics["net_usd"],
            "drawdown_closed_usd": metrics["max_drawdown_closed_usd"],
        }
    legacy_report = {
        "status": "independent_ohlcv_exploratory_ratio_adjusted",
        "source": "MarketParquet public sample",
        "source_sha256": digest,
        "sessions": len(sessions),
        "summary": legacy_summary,
        "details": legacy_rows,
    }
    (reports / "april_independent.json").write_text(
        json.dumps(legacy_report, indent=2), encoding="utf-8"
    )
    write_csv(reports / "april_independent_daily_metrics.csv", daily)
    write_csv(reports / "april_independent_sensitivity.csv", sensitivity)
    _write_markdown(ROOT / "APRIL_B_PROXY_EXTERNAL_AUDIT_2026-11-29.md",
                    digest, campaign, daily, sensitivity)
    print(json.dumps(report, indent=2))
    print("DAILY_ROWS", len(daily), "SENSITIVITY_ROWS", len(sensitivity))


if __name__ == "__main__":
    main()
