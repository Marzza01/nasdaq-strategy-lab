"""Human-adjudication workflow for Fabio's multi-day Profile Framing.

The generator copies measured daily profile facts into a review queue. It never
classifies regime, merges profiles, selects LVNs, assigns bias, or emits trades.
Those judgments require a chart review tied to Fabio's source-described concepts.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "reports" / "fabio_profile_framing_daily_profiles_2026-12-01.csv"
OUTPUT = ROOT / "reports" / "fabio_profile_framing_manual_review_2026-12-01.json"

REGIMES = {"pending", "balance", "out_of_balance_up", "out_of_balance_down", "indecision", "insufficient_evidence"}
SHAPES = {"pending", "P", "b", "D", "double_distribution", "other", "unclear"}
MERGE_DECISIONS = {"pending", "merge", "keep_separate", "insufficient_evidence"}
BIAS_LABELS = {"pending", "long_context", "short_context", "two_sided_balance", "neutral", "no_trade"}


def _required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def build_review_packet(profiles: pd.DataFrame, *, source_url: str) -> dict[str, Any]:
    required = {"session_date", "symbol", "contracts", "profile_high", "profile_low", "poc", "val", "vah", "value_area_fraction"}
    missing = required - set(profiles.columns)
    if missing:
        raise ValueError(f"daily profiles missing fields: {sorted(missing)}")
    if profiles.empty:
        raise ValueError("cannot build a review packet without daily profiles")
    if profiles["session_date"].astype(str).duplicated().any():
        raise ValueError("daily profiles must contain one row per unique session date")
    source = _required_text(source_url, "source_url")
    rows: list[dict[str, Any]] = []
    for row in profiles.sort_values("session_date").to_dict(orient="records"):
        date = str(row["session_date"])
        rows.append({
            "session_date": date,
            "symbol": str(row["symbol"]),
            "measured_facts": {
                "contracts": int(row["contracts"]),
                "profile_high": float(row["profile_high"]),
                "profile_low": float(row["profile_low"]),
                "poc": float(row["poc"]),
                "val": float(row["val"]),
                "vah": float(row["vah"]),
                "value_area_fraction": float(row["value_area_fraction"]),
                "profile_available_at_et": row.get("profile_available_at_et"),
            },
            "manual_review": {
                "review_status": "pending",
                "regime": "pending",
                "profile_shape": "pending",
                "acceptance_location": "pending",
                "profile_merge_decision": "pending",
                "merge_group_id": None,
                "repeated_rejection_count": None,
                "poc_migration": "pending",
                "value_area_migration": "pending",
                "failed_auction_or_hook": "pending",
                "lvn_zones": [],
                "rejection_zones": [],
                "bias_context": "pending",
                "chart_evidence": [],
                "reviewer_notes": "",
                "reviewed_at": None,
            },
            "source": {
                "url": source,
                "relevant_video_segments": [
                    {"start": "19:46", "topic": "68% value area and POC"},
                    {"start": "21:28", "topic": "balance and acceptance outside value"},
                    {"start": "22:02", "topic": "LVN and rebalancing"},
                    {"start": "25:18", "topic": "failed auction / hook"},
                    {"start": "26:45", "topic": "P-shape and next-session context"},
                    {"start": "29:30", "topic": "multi-day profile merging and migration"},
                ],
            },
        })
    return {
        "schema_version": "1.0",
        "purpose": "manual source-linked Profile Framing review; not a trading signal",
        "instrument": str(profiles["symbol"].astype(str).unique()[0]) if profiles["symbol"].astype(str).nunique() == 1 else "multiple_contracts_review_separately",
        "profile_count": len(rows),
        "automated_regime_classification": None,
        "automated_bias": None,
        "trade_signal_generated": False,
        "pnl_generated": False,
        "live_authorized": False,
        "review_rules": [
            "Use only completed New York cash-session profiles available before the target session.",
            "Merge profiles only after manually confirming overlapping value on the chart; do not infer a numeric overlap threshold.",
            "Classify balance only when price and volume acceptance support it; an excursion alone is not acceptance.",
            "Classify out-of-balance only with evidence of both price and volume acceptance beyond VAH or VAL.",
            "Mark P/b/D shape, LVNs, rejection zones, hooks and repeated rejections manually; no numeric thresholds are source-specified.",
            "Keep bias context separate from execution confirmation and do not turn this review into an entry/exit rule.",
            "Attach chart evidence and source timestamp for every adjudicated conclusion; otherwise leave it pending.",
        ],
        "sessions": rows,
    }


def validate_review_packet(packet: dict[str, Any]) -> None:
    if packet.get("trade_signal_generated") is not False or packet.get("pnl_generated") is not False or packet.get("live_authorized") is not False:
        raise ValueError("review packet must remain non-trading and non-live")
    if packet.get("automated_regime_classification") is not None or packet.get("automated_bias") is not None:
        raise ValueError("automated regime/bias fields must remain null")
    sessions = packet.get("sessions")
    if not isinstance(sessions, list) or not sessions:
        raise ValueError("sessions must be a non-empty list")
    for session in sessions:
        review = session.get("manual_review", {})
        if review.get("regime") not in REGIMES:
            raise ValueError(f"invalid regime for {session.get('session_date')}")
        if review.get("profile_shape") not in SHAPES:
            raise ValueError(f"invalid profile shape for {session.get('session_date')}")
        if review.get("profile_merge_decision") not in MERGE_DECISIONS:
            raise ValueError(f"invalid merge decision for {session.get('session_date')}")
        if review.get("bias_context") not in BIAS_LABELS:
            raise ValueError(f"invalid bias context for {session.get('session_date')}")
        if review.get("review_status") == "adjudicated":
            if review.get("regime") == "pending" or review.get("profile_shape") == "pending":
                raise ValueError("adjudicated review cannot retain pending regime/shape")
            if not review.get("chart_evidence"):
                raise ValueError("adjudicated review requires chart evidence")
            if not review.get("reviewer_notes", "").strip():
                raise ValueError("adjudicated review requires reviewer notes")


def main() -> None:
    profiles = pd.read_csv(INPUT)
    packet = build_review_packet(profiles, source_url="https://www.youtube.com/watch?v=Pz8f0wWW12M")
    validate_review_packet(packet)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(packet, indent=2), encoding="utf-8")
    print(json.dumps({
        "output": str(OUTPUT.relative_to(ROOT)),
        "profile_count": packet["profile_count"],
        "all_reviews_pending": all(s["manual_review"]["review_status"] == "pending" for s in packet["sessions"]),
        "trade_signal_generated": packet["trade_signal_generated"],
    }, indent=2))


if __name__ == "__main__":
    main()
