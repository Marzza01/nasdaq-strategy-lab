"""Descriptive NQ volatility-regime context for the 132-session OHLCV sample.

This is not a Fabio IVB reproduction, not a full-session volatility test, and
never changes strategy signals or enables a regime filter. The source data covers
only 09:30-11:30 ET 1-minute OHLCV bars.
"""
from __future__ import annotations

import json
import math
import random
import statistics
from pathlib import Path
from typing import Any

import pandas as pd

from fede_smt_full_sample import load_rth

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fabio_regime_context_132_2026-12-01.json"
EXPECTED_BARS = 120
BOOTSTRAP_RUNS = 5000
BOOTSTRAP_SEED = 20261201


def build_session_metrics(frame: pd.DataFrame, expected_bars: int = EXPECTED_BARS) -> pd.DataFrame:
    required = {"timestamp", "session", "open", "high", "low", "close", "volume"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"missing OHLCV columns: {sorted(missing)}")
    if expected_bars < 1:
        raise ValueError("expected_bars must be positive")

    x = frame.copy()
    x["timestamp"] = pd.to_datetime(x["timestamp"], utc=True, errors="raise")
    x = x.sort_values(["session", "timestamp"])
    rows: list[dict[str, Any]] = []
    for session_date, group in x.groupby("session", sort=True):
        if len(group) != expected_bars:
            raise ValueError(f"{session_date}: expected {expected_bars} bars, got {len(group)}")
        if group["timestamp"].duplicated().any():
            raise ValueError(f"{session_date}: duplicate timestamps")
        o = group["open"].astype(float).tolist()
        h = group["high"].astype(float).tolist()
        l = group["low"].astype(float).tolist()
        c = group["close"].astype(float).tolist()
        v = group["volume"].astype(float).tolist()
        if any(value <= 0 for value in c) or o[0] <= 0:
            raise ValueError(f"{session_date}: non-positive prices")
        if any(high < low for high, low in zip(h, l)):
            raise ValueError(f"{session_date}: high below low")
        session_high = max(h)
        session_low = min(l)
        session_range = session_high - session_low
        log_returns = [math.log(c[i] / c[i - 1]) for i in range(1, len(c))]
        realized_volatility_pct = math.sqrt(sum(value * value for value in log_returns)) * 100
        opening_bars = min(30, max(1, expected_bars // 4))
        first_30_high = max(h[:opening_bars])
        first_30_low = min(l[:opening_bars])
        first_30_range = first_30_high - first_30_low
        later_90_high = max(h[opening_bars:])
        later_90_low = min(l[opening_bars:])
        later_90_range = later_90_high - later_90_low
        rows.append({
            "session_date": str(session_date),
            "bars": len(group),
            "open": o[0],
            "high": session_high,
            "low": session_low,
            "close": c[-1],
            "range_points": session_range,
            "range_pct_of_open": session_range / o[0] * 100,
            "net_return_pct": (c[-1] / o[0] - 1) * 100,
            "realized_volatility_pct": realized_volatility_pct,
            "directional_efficiency": abs(c[-1] - o[0]) / session_range if session_range else 0.0,
            "close_location_in_range": (c[-1] - session_low) / session_range if session_range else 0.5,
            "opening_30m_range_points": first_30_range,
            "later_90m_range_points": later_90_range,
            "volume": sum(v),
        })
    if not rows:
        raise ValueError("no sessions in input")
    return pd.DataFrame(rows).sort_values("session_date").reset_index(drop=True)


def _median_summary(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "median": None, "mean": None}
    return {
        "count": len(values),
        "median": statistics.median(values),
        "mean": statistics.mean(values),
    }


def _bootstrap_median_ratio(
    earlier: list[float],
    later: list[float],
    *,
    runs: int = BOOTSTRAP_RUNS,
    seed: int = BOOTSTRAP_SEED,
) -> dict[str, Any]:
    if not earlier or not later or statistics.median(earlier) == 0:
        return {"runs": 0, "median_ratio": None, "ci95": None, "seed": seed}
    rng = random.Random(seed)
    point = statistics.median(later) / statistics.median(earlier)
    ratios = []
    for _ in range(runs):
        a = statistics.median(rng.choices(earlier, k=len(earlier)))
        b = statistics.median(rng.choices(later, k=len(later)))
        if a:
            ratios.append(b / a)
    ratios.sort()
    if not ratios:
        return {"runs": runs, "median_ratio": point, "ci95": None, "seed": seed}
    low = ratios[int(0.025 * (len(ratios) - 1))]
    high = ratios[int(0.975 * (len(ratios) - 1))]
    return {
        "runs": len(ratios),
        "median_ratio_later_over_earlier": point,
        "bootstrap_ci95": [low, high],
        "seed": seed,
        "interpretation": "descriptive interval for this sample only; not a future-performance probability",
    }


def compare_periods(
    metrics: pd.DataFrame,
    later_period_start: str,
    *,
    bootstrap_runs: int = BOOTSTRAP_RUNS,
    seed: int = BOOTSTRAP_SEED,
) -> dict[str, Any]:
    required = {
        "session_date", "range_points", "range_pct_of_open",
        "realized_volatility_pct", "directional_efficiency",
        "opening_30m_range_points", "later_90m_range_points",
    }
    if not required.issubset(metrics.columns):
        raise ValueError(f"missing session metrics: {sorted(required - set(metrics.columns))}")
    cutoff = pd.Timestamp(later_period_start).date().isoformat()
    earlier = metrics.loc[metrics["session_date"] < cutoff]
    later = metrics.loc[metrics["session_date"] >= cutoff]
    if earlier.empty or later.empty:
        raise ValueError("both earlier and later periods need at least one session")

    fields = (
        "range_points", "range_pct_of_open", "realized_volatility_pct",
        "directional_efficiency", "opening_30m_range_points", "later_90m_range_points",
    )
    summaries: dict[str, Any] = {}
    for field in fields:
        a = earlier[field].astype(float).tolist()
        b = later[field].astype(float).tolist()
        summaries[field] = {
            "earlier": _median_summary(a),
            "later": _median_summary(b),
            "later_over_earlier": _bootstrap_median_ratio(
                a, b, runs=bootstrap_runs, seed=seed
            ),
        }

    return {
        "later_period_start": cutoff,
        "earlier_period": {
            "first_session": str(earlier["session_date"].iloc[0]),
            "last_session": str(earlier["session_date"].iloc[-1]),
            "sessions": int(len(earlier)),
        },
        "later_period": {
            "first_session": str(later["session_date"].iloc[0]),
            "last_session": str(later["session_date"].iloc[-1]),
            "sessions": int(len(later)),
        },
        "metrics": summaries,
        "no_strategy_filter_applied": True,
        "no_trade_signals_generated": True,
        "no_pnl_generated": True,
    }


def build_report(frame: pd.DataFrame, *, later_months: int = 4) -> dict[str, Any]:
    if later_months < 1:
        raise ValueError("later_months must be positive")
    metrics = build_session_metrics(frame)
    last_date = pd.Timestamp(metrics["session_date"].iloc[-1])
    cutoff = (last_date - pd.DateOffset(months=later_months)).date().isoformat()
    comparison = compare_periods(metrics, cutoff)
    return {
        "status": "descriptive_ohlcv_regime_context_not_fabio_strategy_test",
        "source": "MultiAlphas public NQ 1-minute OHLCV sample",
        "source_url": "https://multialphas.com/en/tools/free-futures-data/",
        "date_range": [str(metrics["session_date"].iloc[0]), str(metrics["session_date"].iloc[-1])],
        "sessions": int(len(metrics)),
        "session_scope": "09:30-11:30 America/New_York only; first two hours, not full RTH",
        "full_session_coverage": False,
        "bars_per_session": EXPECTED_BARS,
        "comparison_design": f"earlier sessions before the final {later_months} calendar months vs sessions inside that final period",
        "metric_definitions": {
            "range_pct_of_open": "(session high - session low) / first bar open * 100",
            "realized_volatility_pct": "square root of summed squared one-minute close-to-close log returns * 100; unannualized per session",
            "directional_efficiency": "absolute close-open change divided by session high-low range",
            "opening_30m_range_points": "high-low range in first 30 one-minute bars",
            "later_90m_range_points": "high-low range in the remaining 90 one-minute bars",
        },
        "comparison": comparison,
        "session_metrics": metrics.to_dict(orient="records"),
        "source_context": {
            "video": "https://www.youtube.com/watch?v=6YL1feeJf80",
            "transcript": "https://prepublish.ai/youtube-transcript/6YL1feeJf80",
            "claim_under_review": "Fabio's public masterclass describes weaker volatility/initial-balance breakout performance in 2026 amid lower volatility and more rotational Nasdaq sessions.",
            "caption_caution": "Auto-generated transcript alternates IBB/IVB in one segment; official WCE course outline labels IVB. Abbreviation should be checked against the video audio.",
        },
        "limitations": [
            "The sample contains only 09:30-11:30 ET, so it cannot confirm a full-session rotation or full-day volatility claim.",
            "This is OHLCV, not trade-level volume-at-price, bid/ask delta, footprint, BBO, MBO or proprietary NASDAQ Effort.",
            "The earlier-vs-later split is descriptive and selected after observing the sample; it is not an untouched hypothesis test.",
            "Fabio's masterclass does not define the volatility statistic behind the phrase 'half the volatility'; this report uses its own unannualized first-two-hour realized-volatility metric, not his calculation.",
            "No IVB rules are implemented or backtested by this report.",
            "No regime filter, trade signal, strategy selection, P&L or live authorization is produced.",
        ],
        "no_strategy_filter_applied": True,
        "no_trade_signals_generated": True,
        "no_pnl_generated": True,
        "live_authorized": False,
        "historical_pnl_authorized": False,
    }


def main() -> None:
    frames = load_rth()
    nq = frames["NQ"]
    report = build_report(nq, later_months=4)
    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "date_range": report["date_range"],
        "sessions": report["sessions"],
        "earlier_period": report["comparison"]["earlier_period"],
        "later_period": report["comparison"]["later_period"],
        "range_ratio": report["comparison"]["metrics"]["range_pct_of_open"]["later_over_earlier"],
        "realized_volatility_ratio": report["comparison"]["metrics"]["realized_volatility_pct"]["later_over_earlier"],
        "report": str(REPORT.relative_to(ROOT)),
        "no_strategy_filter_applied": True,
    }, indent=2))


if __name__ == "__main__":
    main()
