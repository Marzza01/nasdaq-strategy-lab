"""Source-scoped Daily FVG candidate inventory for the six B-2026 events.

The detector applies a transparent three-completed-session-bar geometry screen.
It does not adjudicate relevance, mitigation, validity, external/internal range,
or a trading signal.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "derived" / "fede_full_session"
REPORTS = ROOT / "reports"
EVENT_SOURCE = REPORTS / "fede_b2026_structure_poi_case_summary_2026-12-03.csv"
OUTPUT_CANDIDATES = REPORTS / "fede_b2026_daily_fvg_candidates_2026-12-03.csv"
OUTPUT_CONTEXT = REPORTS / "fede_b2026_daily_fvg_event_context_2026-12-03.csv"
OUTPUT_EVENT_SUMMARY = REPORTS / "fede_b2026_daily_fvg_event_summary_2026-12-03.csv"
OUTPUT_JSON = REPORTS / "fede_b2026_daily_fvg_inventory_2026-12-03.json"
OUTPUT_MD = ROOT / "FEDE_B2026_DAILY_FVG_INVENTORY_2026-12-03.md"

SYMBOL_SOURCES = {
    "MNQ": "MNQ_1380m.parquet",
    "NQ": "NQ_1380m.parquet",
    "ES": "ES_1380m.parquet",
}
SYMBOL_ROLES = {
    "MNQ": "event_contract_reference",
    "NQ": "cross_market_reference",
    "ES": "cross_market_reference",
}
SOURCE_RULE_REFERENCE = "Day 32 00:00:30-00:01:11: Daily internal liquidity described as a three-candle FVG"
MANUAL_FIELDS = (
    "manual_relevance_adjudication",
    "manual_selected_internal_liquidity_ref",
    "source_frame_reference",
    "source_audio_timestamp",
    "reviewer_rationale",
)


def detect_daily_fvgs(frame: pd.DataFrame, symbol: str, source_path: str) -> pd.DataFrame:
    """Detect bullish/bearish three-session-bar FVG geometry; no lifecycle labels."""
    required = {"trading_date", "timestamp", "bucket_end", "open", "high", "low", "close", "complete", "timeframe_minutes"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"{symbol}: daily bars missing columns {sorted(missing)}")
    bars = frame.sort_values("trading_date").reset_index(drop=True).copy()
    if bars.trading_date.astype(str).duplicated().any():
        raise ValueError(f"{symbol}: duplicate daily trading dates")
    if not bars.timeframe_minutes.astype(int).eq(1380).all():
        raise ValueError(f"{symbol}: expected 1380-minute futures-session bars")
    if "bar_count" in bars and "expected_bar_count" in bars:
        expected_complete = bars.bar_count.astype(int).eq(bars.expected_bar_count.astype(int))
        if not bars.complete.astype(bool).eq(expected_complete).all():
            raise ValueError(f"{symbol}: complete flag disagrees with observed/expected bar counts")

    rows = []
    for i in range(2, len(bars)):
        triple = bars.iloc[i - 2:i + 1]
        # A shortened early-close session is valid when complete=True and
        # bar_count==expected_bar_count. A genuinely incomplete session breaks
        # the three-consecutive-session pattern; never bridge across it.
        if not triple.complete.astype(bool).all():
            continue
        first = bars.iloc[i - 2]
        third = bars.iloc[i]
        first_high = float(first.high)
        first_low = float(first.low)
        third_high = float(third.high)
        third_low = float(third.low)
        direction = None
        lower = upper = None
        if third_low > first_high:
            direction = "bullish"
            lower, upper = first_high, third_low
        elif third_high < first_low:
            direction = "bearish"
            lower, upper = third_high, first_low
        if direction is None:
            continue
        if not upper > lower:
            raise ValueError(f"{symbol}: non-positive FVG width at {third.trading_date}")
        formed_at = str(third.bucket_end)
        candidate_id = f"{symbol}|{third.trading_date}|{direction}|{lower:.2f}|{upper:.2f}"
        rows.append({
            "daily_fvg_id": candidate_id,
            "symbol": symbol,
            "symbol_role": SYMBOL_ROLES[symbol],
            "direction": direction,
            "lower": lower,
            "upper": upper,
            "width_points": upper - lower,
            "first_bar_trading_date": str(first.trading_date),
            "middle_bar_trading_date": str(bars.iloc[i - 1].trading_date),
            "third_bar_trading_date": str(third.trading_date),
            "first_bar_high": first_high,
            "first_bar_low": first_low,
            "third_bar_high": third_high,
            "third_bar_low": third_low,
            "formed_at_et": formed_at,
            "source_timeframe_minutes": 1380,
            "session_specification": "nominal 1380m futures session; complete against expected count; early closes may be 1140m",
            "source_ohlc_file": source_path,
            "sample_history_start": str(bars.trading_date.min()),
            "sample_history_end": str(bars.trading_date.max()),
            "candidate_classification": "Daily_internal_liquidity_candidate_per_Day32_three_candle_definition",
            "source_rule_reference": SOURCE_RULE_REFERENCE,
            "manual_relevance_adjudication": "",
            "review_status": "pending_original_chart_review",
        })
    result = pd.DataFrame(rows)
    if not result.empty and result.daily_fvg_id.duplicated().any():
        raise ValueError(f"{symbol}: duplicate Daily FVG candidate IDs")
    return result


def build_daily_fvg_inventory():
    candidates = []
    bars_by_symbol = {}
    for symbol, filename in SYMBOL_SOURCES.items():
        path = DATA / filename
        if not path.is_file():
            raise FileNotFoundError(f"missing Daily OHLC source: {path}")
        bars = pd.read_parquet(path)
        bars_by_symbol[symbol] = bars.sort_values("trading_date").reset_index(drop=True)
        candidates.append(detect_daily_fvgs(bars, symbol, str(path.relative_to(ROOT))))
    inventory = pd.concat(candidates, ignore_index=True)
    if inventory.empty or inventory.daily_fvg_id.duplicated().any():
        raise ValueError("Daily FVG inventory is empty or contains duplicate IDs")
    history_start = min(str(b.trading_date.min()) for b in bars_by_symbol.values())
    history_end = max(str(b.trading_date.max()) for b in bars_by_symbol.values())
    session_coverage = {
        symbol: {
            "daily_rows": int(len(bars)),
            "complete_sessions": int(bars.complete.astype(bool).sum()),
            "incomplete_sessions": int((~bars.complete.astype(bool)).sum()),
        }
        for symbol, bars in bars_by_symbol.items()
    }

    events = pd.read_csv(EVENT_SOURCE, keep_default_na=False)
    if len(events) != 6 or events.event_id.nunique() != 6:
        raise ValueError("expected six unique primary events")
    inventory["_formed_at_utc"] = pd.to_datetime(inventory.formed_at_et, utc=True)
    context_rows = []
    summary_rows = []
    for event in events.to_dict("records"):
        decision = pd.Timestamp(event["decision_et"])
        decision_utc = decision.tz_convert("UTC")
        daily_counts = {}
        latest_completed = {}
        bars_available = {}
        for symbol, bars in bars_by_symbol.items():
            bar_ends = pd.to_datetime(bars.bucket_end, utc=True)
            available = bars.loc[bar_ends.le(decision_utc) & bars.complete.astype(bool)]
            bars_available[symbol] = int(len(available))
            latest_completed[symbol] = str(available.iloc[-1].bucket_end) if len(available) else ""
        eligible = inventory.loc[inventory._formed_at_utc.le(decision_utc)].copy()
        for symbol in SYMBOL_SOURCES:
            symbol_rows = eligible.loc[eligible.symbol.eq(symbol)].copy()
            daily_counts[symbol] = int(len(symbol_rows))
            for row in symbol_rows.drop(columns="_formed_at_utc").to_dict("records"):
                context_rows.append({
                    "event_id": str(event["event_id"]),
                    "trading_date": str(event["trading_date"]),
                    "decision_et": str(event["decision_et"]),
                    "event_direction": str(event["direction"]),
                    **row,
                    "formed_before_event_decision": True,
                    "manual_selected_for_event": "",
                    "source_frame_reference": "",
                    "source_audio_timestamp": "",
                    "reviewer_rationale": "",
                    "review_status": "pending_original_chart_review",
                })
        summary_rows.append({
            "event_id": str(event["event_id"]),
            "trading_date": str(event["trading_date"]),
            "decision_et": str(event["decision_et"]),
            "daily_bars_available_before_decision_mnq": bars_available["MNQ"],
            "daily_bars_available_before_decision_nq": bars_available["NQ"],
            "daily_bars_available_before_decision_es": bars_available["ES"],
            "latest_completed_daily_bar_mnq": latest_completed["MNQ"],
            "candidate_daily_fvg_count_mnq": daily_counts["MNQ"],
            "candidate_daily_fvg_count_nq": daily_counts["NQ"],
            "candidate_daily_fvg_count_es": daily_counts["ES"],
            "sample_history_start": history_start,
            "sample_history_truncated_before_start": True,
            "manual_relevance_selections": 0,
            "review_status": "pending_original_chart_review",
        })
    context = pd.DataFrame(context_rows)
    event_summary = pd.DataFrame(summary_rows)
    if context.empty:
        raise ValueError("no event-context Daily FVG candidates were formed before decisions")
    if not context.formed_before_event_decision.all():
        raise ValueError("future Daily FVG candidate leaked into event context")
    context_manual = ["manual_selected_for_event", "source_frame_reference", "source_audio_timestamp", "reviewer_rationale"]
    if context[context_manual].astype(str).apply(lambda col: col.str.strip().ne("")).any().any():
        raise ValueError("Daily FVG event adjudication fields must remain blank")

    per_symbol = {}
    for symbol in SYMBOL_SOURCES:
        subset = inventory.loc[inventory.symbol.eq(symbol)]
        per_symbol[symbol] = {
            "candidate_count": int(len(subset)),
            "bullish_count": int(subset.direction.eq("bullish").sum()),
            "bearish_count": int(subset.direction.eq("bearish").sum()),
        }
    summary = {
        "status": "daily_fvg_three_candle_candidate_inventory_only",
        "source_rule_reference": SOURCE_RULE_REFERENCE,
        "source_symbols": per_symbol,
        "total_daily_fvg_candidates": int(len(inventory)),
        "event_context_rows": int(len(context)),
        "unique_primary_events": int(events.event_id.nunique()),
        "daily_session_timeframe_minutes": 1380,
        "daily_session_specification": "nominal 18:00-17:00 ET futures session; complete early-close sessions may be 1140 minutes",
        "sample_history_start": history_start,
        "sample_history_end": history_end,
        "sample_history_complete": False,
        "source_session_coverage": session_coverage,
        "event_context_uses_only_fvgs_formed_by_decision": True,
        "manual_relevance_selections": 0,
        "manual_source_chart_adjudications": 0,
        "trade_signals": 0,
        "backtest_trades": 0,
        "live_orders": 0,
        "limitations": [
            "This is a three-completed-session-bar geometric FVG screen, not a source-validated relevance or lifecycle rule.",
            "The nominal 1380-minute session bars run 18:00-17:00 ET; complete early-close sessions may contain 1140 minutes. Chart-platform daily boundaries may differ.",
            "Incomplete source sessions are not used in any three-bar FVG window; the detector does not bridge across an incomplete bar.",
            f"The source history begins {history_start}. Earlier Daily FVGs are unavailable, so the first event's zero MNQ/NQ candidates is not evidence that no older Daily FVG existed.",
            "No fill, mitigation, invalidation, objective, or selection status is inferred.",
            "Exact source chart labels, original audio, and event-specific relevance remain pending.",
        ],
    }
    return inventory, context, event_summary, summary


def write_report():
    inventory, context, event_summary, summary = build_daily_fvg_inventory()
    REPORTS.mkdir(exist_ok=True)
    inventory.to_csv(OUTPUT_CANDIDATES, index=False, lineterminator="\n")
    context.to_csv(OUTPUT_CONTEXT, index=False, lineterminator="\n")
    event_summary.to_csv(OUTPUT_EVENT_SUMMARY, index=False, lineterminator="\n")
    OUTPUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [
        "# Fede B-2026 - Daily FVG candidate inventory",
        "",
        "Date: 2026-12-03",
        "",
        "Day 32 describes Daily internal liquidity as a three-candle FVG. This report creates a transparent geometric candidate inventory from complete nominal 1380-minute futures-session bars (complete early-close sessions may be 1140 minutes); it does not select relevant FVGs or define their lifecycle.",
        "",
        f"- Total candidates: {summary['total_daily_fvg_candidates']}",
        f"- Event-context rows formed by each decision: {summary['event_context_rows']}",
        f"- Source history: {summary['sample_history_start']} to {summary['sample_history_end']} (truncated before start)",
        "- Daily session: nominal 18:00-17:00 ET / 1380m; complete early-close sessions may be 1140m",
        "",
        "| Symbol | Candidates | Bullish | Bearish |",
        "|---|---:|---:|---:|",
    ]
    for symbol, counts in summary["source_symbols"].items():
        lines.append(f"| {symbol} | {counts['candidate_count']} | {counts['bullish_count']} | {counts['bearish_count']} |")
    lines += [
        "",
        "## Source session coverage",
        "",
        "| Symbol | Daily rows | Complete sessions | Incomplete sessions excluded from FVG triples |",
        "|---|---:|---:|---:|",
    ]
    for symbol, coverage in summary["source_session_coverage"].items():
        lines.append(f"| {symbol} | {coverage['daily_rows']} | {coverage['complete_sessions']} | {coverage['incomplete_sessions']} |")
    lines += [
        "",
        "## Event context",
        "",
        "| Date | MNQ Daily FVGs | NQ Daily FVGs | ES Daily FVGs | Pre-decision history truncated |",
        "|---|---:|---:|---:|---|",
    ]
    for row in event_summary.to_dict("records"):
        lines.append(f"| {row['trading_date']} | {row['candidate_daily_fvg_count_mnq']} | {row['candidate_daily_fvg_count_nq']} | {row['candidate_daily_fvg_count_es']} | yes |")
    lines += [
        "",
        "## Interpretation limits",
        "",
        "- A candidate is formed only after the third daily session bar has closed; event context excludes any candidate formed after the event decision.",
        "- The formula is geometric: bullish when third-bar low exceeds first-bar high; bearish when third-bar high is below first-bar low.",
        "- The current sample starts 2026-05-26. June 3 has zero MNQ/NQ candidates inside the available sample, but earlier Daily FVGs may exist outside the sample.",
        "- No candidate is declared active, unfilled, mitigated, invalidated, relevant, target, or selected.",
        "- No source-chart adjudication, trade signal, backtest trade, or live order is produced.",
        "",
        f"- Candidate CSV: {OUTPUT_CANDIDATES.relative_to(ROOT).as_posix()}",
        f"- Event context CSV: {OUTPUT_CONTEXT.relative_to(ROOT).as_posix()}",
        f"- Event summary CSV: {OUTPUT_EVENT_SUMMARY.relative_to(ROOT).as_posix()}",
        f"- Summary JSON: {OUTPUT_JSON.relative_to(ROOT).as_posix()}",
    ]
    OUTPUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return inventory, context, event_summary, summary


if __name__ == "__main__":
    write_report()
