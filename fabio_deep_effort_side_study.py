"""One-day descriptive Deep Effort effort/result sensitivity study.

Uses completed 40-tick high-low span bars constructed from prints, not the
proprietary DeepCharts 40 Range chart or Deep-M Effort indicator.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import json

import pandas as pd

from fabio_deep_effort_vsa import classify_effort_result, classify_aggressor_reward

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "reports" / "fabio_range40_effort_review_2026-12-03.json"
REPORT = ROOT / "reports" / "fabio_deep_effort_side_study_2026-12-04.json"
EVENTS = ROOT / "reports" / "fabio_deep_effort_side_events_2026-12-04.csv"
SENSITIVITY = ROOT / "reports" / "fabio_deep_effort_side_sensitivity_2026-12-04.csv"
TICK_SIZE = 0.25
REFERENCE_LOOKBACK = 20

VSA_CONFIGS = (
    {"name": "conservative", "high_effort_ratio": 2.0, "low_effort_ratio": 0.50,
     "weak_result_ticks": 1, "strong_result_ticks": 16},
    {"name": "central", "high_effort_ratio": 1.5, "low_effort_ratio": 0.65,
     "weak_result_ticks": 2, "strong_result_ticks": 8},
    {"name": "permissive", "high_effort_ratio": 1.25, "low_effort_ratio": 0.80,
     "weak_result_ticks": 4, "strong_result_ticks": 8},
)

SIDE_CONFIGS = tuple(
    {
        "name": f"balance_{low:.2f}_{high:.2f}_dominance_{dominance:.2f}_result_{result}",
        "balanced_effort_low": low,
        "balanced_effort_high": high,
        "dominant_effort_ratio": dominance,
        "min_result_ticks": result,
    }
    for low, high in ((0.80, 1.25), (0.90, 1.10))
    for dominance in (1.50, 2.00)
    for result in (2, 4, 8)
)


def build_study(rows: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    if not rows:
        raise ValueError("non-empty 40-tick span rows required")
    frame = pd.DataFrame(rows)
    required = {"start_et", "last_print_et", "complete", "open", "close",
                "volume", "bid", "ask", "delta"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"missing fields: {sorted(missing)}")
    if not pd.api.types.is_bool_dtype(frame.complete):
        raise ValueError("complete must be boolean")
    all_rows = frame.copy()
    frame = frame.loc[frame.complete].copy().reset_index(drop=True)
    if frame.empty:
        raise ValueError("at least one completed bar required")

    frame["last_print_utc"] = pd.to_datetime(frame.last_print_et, utc=True, errors="raise", format="mixed")
    if frame.last_print_utc.isna().any() or frame.last_print_utc.duplicated().any():
        raise ValueError("completed bar last-print timestamps must be valid and unique")
    if not frame.last_print_utc.is_monotonic_increasing:
        raise ValueError("completed bars must be in chronological order")

    for column in ("open", "close", "volume", "bid", "ask", "delta"):
        frame[column] = pd.to_numeric(frame[column], errors="raise")
    if frame[["open", "close", "volume", "bid", "ask", "delta"]].isna().any().any():
        raise ValueError("numeric bar values cannot be null")
    if (frame[["volume", "bid", "ask"]] < 0).any().any():
        raise ValueError("volume and side executions must be non-negative")
    if not (frame.bid + frame.ask == frame.volume).all():
        raise ValueError("bid/ask executions must conserve total volume")
    if not (frame[["volume", "bid", "ask", "delta"]].apply(
        lambda col: col.eq(col.round()).all()
    )).all():
        raise ValueError("volume, bid, ask and delta must be integer quantities")

    frame["price_change_ticks"] = (frame.close - frame.open) / TICK_SIZE
    frame["reference_volume_prior_20_median"] = (
        frame.volume.shift(1).rolling(REFERENCE_LOOKBACK, min_periods=REFERENCE_LOOKBACK).median()
    )

    event_rows = []
    vsa_observations = {c["name"]: [] for c in VSA_CONFIGS}
    side_observations = {c["name"]: [] for c in SIDE_CONFIGS}

    for row in frame.itertuples(index=False):
        base = {
            "start_et": row.start_et,
            "last_print_et": row.last_print_et,
            "open": float(row.open), "close": float(row.close),
            "price_change_ticks": float(row.price_change_ticks),
            "volume": int(row.volume), "bid": int(row.bid), "ask": int(row.ask),
            "delta": int(row.delta),
            "reference_volume_prior_20_median": (
                float(row.reference_volume_prior_20_median)
                if pd.notna(row.reference_volume_prior_20_median) else None
            ),
            "vsa_warmup": pd.isna(row.reference_volume_prior_20_median),
            "vsa_central_observation": "warmup",
            "vsa_central_interpretation": "insufficient_prior_volume_reference",
            "side_baseline_observation": None,
            "side_baseline_interpretation": None,
            "side_baseline_rewarded_side": None,
            "side_baseline_unrewarded_side_candidate": None,
            "passive_absorption_proven": False,
            "order_granularity_available": False,
            "trade_signal": False,
        }
        if pd.notna(row.reference_volume_prior_20_median):
            for config in VSA_CONFIGS:
                result = classify_effort_result(
                    row.volume, row.reference_volume_prior_20_median,
                    row.price_change_ticks,
                    high_effort_ratio=config["high_effort_ratio"],
                    low_effort_ratio=config["low_effort_ratio"],
                    weak_result_ticks=config["weak_result_ticks"],
                    strong_result_ticks=config["strong_result_ticks"],
                )
                vsa_observations[config["name"]].append(result["observation"])
                if config["name"] == "central":
                    base["vsa_central_observation"] = result["observation"]
                    base["vsa_central_interpretation"] = result["interpretation"]

        for config in SIDE_CONFIGS:
            result = classify_aggressor_reward(
                row.bid, row.ask, row.price_change_ticks,
                balanced_effort_low=config["balanced_effort_low"],
                balanced_effort_high=config["balanced_effort_high"],
                dominant_effort_ratio=config["dominant_effort_ratio"],
                min_result_ticks=config["min_result_ticks"],
            )
            side_observations[config["name"]].append(result["observation"])
            if config["name"] == "balance_0.80_1.25_dominance_1.50_result_4":
                base["side_baseline_observation"] = result["observation"]
                base["side_baseline_interpretation"] = result["interpretation"]
                base["side_baseline_rewarded_side"] = result["rewarded_side"]
                base["side_baseline_unrewarded_side_candidate"] = result["unrewarded_side_candidate"]
        event_rows.append(base)

    events = pd.DataFrame(event_rows)
    sensitivity_rows = []
    for config in VSA_CONFIGS:
        counts = Counter(vsa_observations[config["name"]])
        for observation in ("high_effort_weak_result", "low_effort_strong_result", "unclassified_effort_result"):
            sensitivity_rows.append({
                "family": "total_volume_vs_price_result",
                "configuration": config["name"],
                "observation": observation,
                "count": int(counts.get(observation, 0)),
                "evaluated_bars": int(sum(counts.values())),
                "thresholds": json.dumps(config, sort_keys=True),
                "threshold_origin": "caller_supplied_research_parameters_not_Fabio_rules",
            })
    for config in SIDE_CONFIGS:
        counts = Counter(side_observations[config["name"]])
        for observation in (
            "balanced_effort_result_asymmetry", "dominant_aggression_rewarded",
            "dominant_aggression_not_rewarded", "dominant_aggression_weak_result",
            "balanced_effort_weak_result", "mixed_effort_directional_result",
            "unclassified_side_effort_result",
        ):
            sensitivity_rows.append({
                "family": "bid_ask_effort_vs_price_result",
                "configuration": config["name"],
                "observation": observation,
                "count": int(counts.get(observation, 0)),
                "evaluated_bars": int(len(frame)),
                "thresholds": json.dumps(config, sort_keys=True),
                "threshold_origin": "caller_supplied_research_parameters_not_Fabio_rules",
            })
    sensitivity = pd.DataFrame(sensitivity_rows)

    vsa_central = Counter(events.loc[~events.vsa_warmup, "vsa_central_observation"])
    side_baseline = Counter(events.side_baseline_observation)
    summary = {
        "status": "one_session_descriptive_effort_result_sensitivity_not_backtest",
        "instrument": "NQZ6",
        "session_date": "2026-11-09",
        "source_rows": int(len(all_rows)),
        "completed_bars": int(len(frame)),
        "incomplete_tail_bars_excluded": int((~all_rows.complete).sum()),
        "reference_volume": "median total volume of the prior 20 completed bars; current bar excluded",
        "vsa_evaluable_bars": int((~events.vsa_warmup).sum()),
        "vsa_warmup_bars": int(events.vsa_warmup.sum()),
        "central_vsa_observation_counts": dict(vsa_central),
        "baseline_side_observation_counts": dict(side_baseline),
        "vsa_sensitivity_configurations": int(len(VSA_CONFIGS)),
        "side_effort_sensitivity_configurations": int(len(SIDE_CONFIGS)),
        "passive_absorption_proven": 0,
        "exhaustion_proven": 0,
        "trade_signals": 0,
        "backtest_trades": 0,
        "live_orders": 0,
        "limitations": [
            "Only one NQZ6 session is available; no multi-session validation.",
            "40-tick high-low span bars are reconstructed from prints and are not the vendor's proprietary DeepCharts 40 Range bars.",
            "The source's proprietary Deep Effort uses order granularity; this study has executed bid/ask aggregates only.",
            "Executed-side asymmetry cannot identify passive resting orders, queue changes or iceberg replenishment.",
            "All total-effort, balance, dominance and price-result thresholds are caller-supplied sensitivity parameters, not Fabio rules.",
            "No POI labels, profile/IVB daily bias labels or original chart-by-chart manual adjudications are available in this sample.",
            "No future returns, executable fills, stops, targets, P&L or expectancy are calculated.",
        ],
        "outputs": [
            str(EVENTS.relative_to(ROOT)),
            str(SENSITIVITY.relative_to(ROOT)),
        ],
    }
    report = {
        "status": summary["status"],
        "source_video": {
            "title": "My Signature Orderflow Model",
            "author": "Fabervaale ENG",
            "published": "2026-02-21",
            "url": "https://www.youtube.com/watch?v=Khgj5q1-ln8",
            "transcript_url": "https://aivideotranscript.com/video/my-signature-orderflow-model-Khgj5q1-ln8",
            "transcript_status": "YouTube auto-generated English captions; original audio/chart not manually verified",
        },
        "method": "Causal, per-completed-bar VSA and bid/ask reward diagnostics; prior-20 median excludes current bar.",
        "summary": summary,
        "vsa_configurations": list(VSA_CONFIGS),
        "side_configurations": list(SIDE_CONFIGS),
    }
    return events, sensitivity, report


def main():
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    events, sensitivity, report = build_study(source["rows"])
    events.to_csv(EVENTS, index=False)
    sensitivity.to_csv(SENSITIVITY, index=False)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
