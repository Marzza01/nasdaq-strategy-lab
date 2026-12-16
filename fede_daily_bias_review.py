"""Manual, source-traceable Daily Bias review for Fede's 2026 strategy.

OHLC-derived candle descriptors are context only. This module never infers a
Daily Bias label, creates a signal, or promotes a review to a backtest trade.
"""
from __future__ import annotations

import json
from math import isfinite
from pathlib import Path
from typing import Any, Mapping

import pandas as pd

ROOT = Path(__file__).resolve().parent
DERIVED = ROOT / "data" / "derived" / "fede_full_session"
REPORTS = ROOT / "reports"

WINDOWS = ("asia_0800_0930", "ny_am_0930_1100")
TIMEFRAMES = (15, 60, 240)

ANNOTATION_FIELDS = (
    "weekly_context_annotation",
    "daily_structure_annotation",
    "h4_structure_annotation",
    "h1_structure_annotation",
    "htf_clarity_annotation",
    "liquidity_side_annotation",
    "liquidity_level_annotation",
    "poi_type_annotation",
    "poi_reaction_annotation",
    "order_flow_annotation",
    "daily_bias_annotation",
    "bias_rationale",
    "source_timestamp",
    "reviewer_confidence",
    "review_status",
)

REQUIRED_REVIEW_FIELDS = tuple(
    field for field in ANNOTATION_FIELDS if field != "review_status"
)

ENUMS = {
    "weekly_context_annotation": {"bullish", "bearish", "neutral", "unclear", "unavailable"},
    "daily_structure_annotation": {"bullish", "bearish", "ranging", "unclear"},
    "h4_structure_annotation": {"bullish", "bearish", "ranging", "unclear"},
    "h1_structure_annotation": {"bullish", "bearish", "ranging", "unclear"},
    "htf_clarity_annotation": {"clear", "mixed", "unclear"},
    "liquidity_side_annotation": {"buy_side", "sell_side", "both", "none", "unclear"},
    "poi_type_annotation": {"FVG", "IFVG", "order_block", "breaker", "other", "none", "unclear"},
    "poi_reaction_annotation": {"bullish", "bearish", "neutral", "unclear"},
    "order_flow_annotation": {"bullish", "bearish", "neutral", "unclear"},
    "daily_bias_annotation": {"bullish", "bearish", "neutral", "unclear"},
    "reviewer_confidence": {"high", "medium", "low", "unclear"},
}

SOURCE_RULES = {
    "daily_bias": "Manual review only; not derived from candle direction or PDCC alone.",
    "timeframe_order": "Weekly context, then daily, 4H and 1H; descend only when higher-timeframe structure is clear.",
    "evidence": "Structure, relevant liquidity, FVG/order block, reaction and order flow must be documented.",
    "weekly_conflict": "Weekly is context; the primary rulebook gives greater weight to daily and 4H when they disagree.",
    "pdcc": "Previous Day Candle Close is context, not a standalone Daily Bias formula.",
    "primary_sources": [
        {
            "lesson": "Daily Bias — Day 22",
            "url": "https://www.youtube.com/watch?v=pF3-VLd0Tgg",
            "timestamps": "01:00-10:00 HTF; 10:00-16:00 PDH/PDL/PDCC; 19:00-25:00 execution; 28:00-32:00 structure/continuation",
        },
        {
            "lesson": "When NOT to trade — Day 37",
            "url": "https://www.youtube.com/watch?v=nc1xNRpbQqk",
            "timestamps": "00:00-02:00 five questions; 04:00-16:00 HTF pillars and split bias; 26:00-30:00 no-trade",
        },
        {
            "lesson": "Top-down analysis — Day 47",
            "url": "https://www.youtube.com/watch?v=IBQs-wdBQ6g",
            "timestamps": "00:00-14:00 HTF context and execution; 20:00-28:00 avoid forcing confirmations",
        },
        {
            "lesson": "Definitive strategy 2026",
            "url": "https://www.youtube.com/watch?v=IzV6U0RjU7k",
            "timestamps": "07:32-08:45 session windows; 09:56-13:08 three models and HTF context",
        },
    ],
}


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    try:
        if pd.isna(value):
            return True
    except (TypeError, ValueError):
        pass
    return isinstance(value, str) and not value.strip()


def _complete_flag(value: Any) -> bool:
    """Only explicit true values certify complete source context."""
    return not _is_missing(value) and str(value).strip().lower() in {"true", "1", "1.0"}


def _valid_ohlc(values) -> bool:
    try:
        o, h, l, c = map(float, values)
    except (ValueError, TypeError):
        return False
    return all(isfinite(x) for x in (o,h,l,c)) and l <= min(o,c) <= max(o,c) <= h


def _direction(open_value: Any, close_value: Any) -> str:
    if _is_missing(open_value) or _is_missing(close_value):
        return "unavailable"
    try:
        opening, closing = float(open_value), float(close_value)
    except (TypeError, ValueError):
        return "unavailable"
    if not (isfinite(opening) and isfinite(closing)):
        return "unavailable"
    if closing > opening:
        return "bullish"
    if closing < opening:
        return "bearish"
    return "flat"


def _close_position(low_value: Any, high_value: Any, close_value: Any) -> float | None:
    if any(_is_missing(value) for value in (low_value, high_value, close_value)):
        return None
    try:
        low, high, close = float(low_value), float(high_value), float(close_value)
    except (TypeError, ValueError):
        return None
    if not all(isfinite(x) for x in (low,high,close)):
        return None
    if high <= low or close < low or close > high:
        return None
    return (close - low) / (high - low)


def _parse_aware(values: pd.Series, field: str, allow_missing: bool) -> pd.Series:
    parsed = []
    for value in values:
        if _is_missing(value):
            if allow_missing:
                parsed.append(pd.NaT)
                continue
            raise ValueError(f"{field} cannot be missing")
        stamp = pd.Timestamp(value)
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError(f"{field} must contain timezone-aware timestamps")
        parsed.append(stamp.tz_convert("UTC"))
    return pd.Series(parsed, index=values.index, dtype="datetime64[ns, UTC]")


def build_daily_bias_review_manifest(
    daily_context: pd.DataFrame, snapshots: pd.DataFrame
) -> pd.DataFrame:
    """Build one blank, causal review row per date/window; never assign a bias."""
    daily_required = {
        "trading_date", "prev_day_open", "prev_day_close_position",
        "prev_day_direction", "prev_week_open", "prev_week_direction",
    }
    snapshot_required = {
        "trading_date", "window", "context_available_at",
        "prev_day_high", "prev_day_low", "prev_day_close", "prev_day_complete",
        "prev_week_high", "prev_week_low", "prev_week_close", "prev_week_complete",
    }
    for tf in TIMEFRAMES:
        snapshot_required.update({
            f"last_{tf}m_bucket_end", f"last_{tf}m_open",
            f"last_{tf}m_high", f"last_{tf}m_low", f"last_{tf}m_close",
        })
    missing_daily = sorted(daily_required - set(daily_context.columns))
    missing_snapshots = sorted(snapshot_required - set(snapshots.columns))
    if missing_daily:
        raise ValueError(f"daily_context missing columns: {missing_daily}")
    if missing_snapshots:
        raise ValueError(f"snapshots missing columns: {missing_snapshots}")

    daily = daily_context[list(daily_required)].copy()
    daily["trading_date"] = daily["trading_date"].astype(str)
    source = snapshots.copy()
    source["trading_date"] = source["trading_date"].astype(str)
    if daily.duplicated(["trading_date"]).any():
        raise ValueError("duplicate daily_context trading_date")
    if source.duplicated(["trading_date", "window"]).any():
        raise ValueError("duplicate trading_date/window snapshot")
    if source["window"].isna().any():
        raise ValueError("strategy window cannot be missing")
    invalid_windows = sorted(set(source["window"].dropna()) - set(WINDOWS))
    if invalid_windows:
        raise ValueError(f"unsupported strategy windows: {invalid_windows}")

    out = source.merge(daily, on="trading_date", how="left", validate="many_to_one")
    if out["prev_day_open"].isna().all() and out["prev_week_open"].isna().all():
        raise ValueError("daily context did not join to any session snapshot")

    cutoff = _parse_aware(out["context_available_at"], "context_available_at", False)
    missing_by_row: list[list[str]] = []
    for tf in TIMEFRAMES:
        field = f"last_{tf}m_bucket_end"
        ends = _parse_aware(out[field], field, True)
        if (ends.notna() & (ends > cutoff)).any():
            raise ValueError(f"future HTF data leakage detected in {field}")

    for _, row in out.iterrows():
        absent = []
        for name in ("prev_day_complete", "prev_week_complete"):
            if not _complete_flag(row[name]):
                absent.append(name)
        for tf in TIMEFRAMES:
            if (_is_missing(row[f"last_{tf}m_bucket_end"]) or
                    not _valid_ohlc([row[f"last_{tf}m_{key}"] for key in ("open","high","low","close")])):
                absent.append(f"last_{tf}m_context")
        for period in ("day", "week"):
            if not _valid_ohlc([row[f"prev_{period}_{key}"] for key in ("open","high","low","close")]):
                absent.append(f"previous_{period}_ohlc_context")
        missing_by_row.append(absent)

    out["prev_day_candle_direction_ohlc_only"] = [
        _direction(o, c) for o, c in zip(out["prev_day_open"], out["prev_day_close"])
    ]
    out["prev_week_candle_direction_ohlc_only"] = [
        _direction(o, c) for o, c in zip(out["prev_week_open"], out["prev_week_close"])
    ]
    out["prev_day_close_position_ohlc_only"] = out["prev_day_close_position"]
    for tf in TIMEFRAMES:
        prefix = f"last_{tf}m"
        out[f"{prefix}_candle_direction_ohlc_only"] = [
            _direction(o, c) for o, c in zip(out[f"{prefix}_open"], out[f"{prefix}_close"])
        ]
        out[f"{prefix}_close_position_ohlc_only"] = [
            _close_position(lo, hi, cl)
            for lo, hi, cl in zip(out[f"{prefix}_low"], out[f"{prefix}_high"], out[f"{prefix}_close"])
        ]

    out["prewindow_context_missing_fields"] = [json.dumps(items) for items in missing_by_row]
    out["prewindow_context_status"] = [
        "incomplete" if items else "complete" for items in missing_by_row
    ]
    for field in ANNOTATION_FIELDS:
        out[field] = ""
    out["bias_label_status"] = "not_classified"
    out["source_rule_note"] = "OHLC descriptors only; Daily Bias requires manual source-based adjudication"
    return out.sort_values(["trading_date", "window"]).reset_index(drop=True)


def validate_daily_bias_review(record: Mapping[str, Any]) -> dict[str, Any]:
    """Conservative annotation-consistency gate; never emits a trade signal."""
    missing = [field for field in REQUIRED_REVIEW_FIELDS if _is_missing(record.get(field))]
    if missing:
        return {
            "status": "needs_manual_evidence",
            "blockers": missing,
            "warnings": [],
            "eligible_for_candidate_review": False,
            "eligible_for_trade_signal": False,
            "backtest_eligible": False,
        }

    if record.get("prewindow_context_status") != "complete":
        return {
            "status": "blocked_prewindow_context_incomplete_or_unverified",
            "blockers": ["prewindow_context_status"],
            "warnings": [],
            "eligible_for_candidate_review": False,
            "eligible_for_trade_signal": False,
            "backtest_eligible": False,
        }

    invalid = {
        field: record[field]
        for field, choices in ENUMS.items()
        if record[field] not in choices
    }
    if invalid:
        return {
            "status": "invalid_annotation",
            "blockers": [f"{field}={value!r}" for field, value in invalid.items()],
            "warnings": [],
            "eligible_for_candidate_review": False,
            "eligible_for_trade_signal": False,
            "backtest_eligible": False,
        }

    bias = record["daily_bias_annotation"]
    if bias in {"neutral", "unclear"}:
        return {
            "status": "no_directional_bias",
            "blockers": ["Daily Bias is neutral/unclear; do not manufacture a direction"],
            "warnings": [],
            "eligible_for_candidate_review": False,
            "eligible_for_trade_signal": False,
            "backtest_eligible": False,
        }

    if record["htf_clarity_annotation"] != "clear":
        return {
            "status": "blocked_higher_timeframe_unclear",
            "blockers": ["4H/1H context is not adjudicated clear"],
            "warnings": [],
            "eligible_for_candidate_review": False,
            "eligible_for_trade_signal": False,
            "backtest_eligible": False,
        }

    directional_fields = (
        "daily_structure_annotation", "h4_structure_annotation", "h1_structure_annotation",
        "poi_reaction_annotation", "order_flow_annotation",
    )
    conflicts = [field for field in directional_fields if record[field] != bias]
    if conflicts:
        return {
            "status": "directional_conflict",
            "blockers": conflicts,
            "warnings": [],
            "eligible_for_candidate_review": False,
            "eligible_for_trade_signal": False,
            "backtest_eligible": False,
        }

    if record["liquidity_side_annotation"] in {"none", "unclear"}:
        return {
            "status": "needs_liquidity_evidence",
            "blockers": ["A relevant liquidity side must be identified"],
            "warnings": [],
            "eligible_for_candidate_review": False,
            "eligible_for_trade_signal": False,
            "backtest_eligible": False,
        }
    if record["poi_type_annotation"] in {"none", "unclear"}:
        return {
            "status": "needs_poi_evidence",
            "blockers": ["A relevant point of interest must be identified"],
            "warnings": [],
            "eligible_for_candidate_review": False,
            "eligible_for_trade_signal": False,
            "backtest_eligible": False,
        }
    if record["reviewer_confidence"] in {"low", "unclear"}:
        return {
            "status": "needs_second_review",
            "blockers": ["Reviewer confidence is low or unclear"],
            "warnings": [],
            "eligible_for_candidate_review": False,
            "eligible_for_trade_signal": False,
            "backtest_eligible": False,
        }

    warnings = []
    weekly = record["weekly_context_annotation"]
    if weekly in {"bullish", "bearish"} and weekly != bias:
        warnings.append(
            "Weekly context conflicts with Daily Bias; document why daily/4H take priority"
        )
    return {
        "status": "ready_for_candidate_review",
        "blockers": [],
        "warnings": warnings,
        "eligible_for_candidate_review": True,
        "eligible_for_trade_signal": False,
        "backtest_eligible": False,
    }


def summarize_daily_bias_manifest(manifest: pd.DataFrame) -> dict[str, Any]:
    if "daily_bias_annotation" not in manifest or "prewindow_context_status" not in manifest:
        raise ValueError("manifest is missing required review columns")
    return {
        "status": "review_template_only_no_bias_or_trade_signals",
        "rows": int(len(manifest)),
        "windows": {str(k): int(v) for k, v in manifest["window"].value_counts().items()},
        "context_complete": int((manifest["prewindow_context_status"] == "complete").sum()),
        "context_incomplete": int((manifest["prewindow_context_status"] == "incomplete").sum()),
        "bias_annotations_completed": int(manifest["daily_bias_annotation"].fillna("").astype(str).str.strip().ne("").sum()),
        "automatic_bias_labels": 0,
        "trade_signals": 0,
        "backtest_trades": 0,
    }


def main() -> None:
    daily = pd.read_parquet(DERIVED / "MNQ_daily_context.parquet")
    snapshots = pd.read_parquet(DERIVED / "MNQ_htf_snapshots.parquet")
    manifest = build_daily_bias_review_manifest(daily, snapshots)
    REPORTS.mkdir(parents=True, exist_ok=True)
    csv_path = REPORTS / "fede_daily_bias_review_264.csv"
    json_path = REPORTS / "fede_daily_bias_review_summary_2026-11-30.json"
    manifest.to_csv(csv_path, index=False)
    report = summarize_daily_bias_manifest(manifest)
    report["source_rules"] = SOURCE_RULES
    report["outputs"] = [str(csv_path.relative_to(ROOT)), str(json_path.relative_to(ROOT))]
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
