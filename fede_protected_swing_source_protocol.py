"""Source-separated protocol for Fede protected swings and SMT lifecycle."""
from __future__ import annotations
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "reports" / "fede_protected_high_low_primary_review_2026-12-04.json"
WORKSHEET = ROOT / "reports" / "fede_b2026_protected_swing_review_2026-12-03.csv"
OUT = ROOT / "reports" / "fede_protected_swing_source_protocol_2026-12-04.json"

DECISION_FIELDS = (
    "htf_direction_evidence", "external_liquidity_swing",
    "nq_es_smt_at_external_swing", "smt_aligned_with_htf_direction",
    "structure_break_and_poi_fvg_reaction", "protected_high_low_and_stop_reference",
    "liquidity_objective_and_smt_expiry", "exclude_other_mentor_failed_bos_rule",
)
REVIEW_FIELDS = ("source_frame_reference", "source_audio_timestamp", "reviewer_rationale")


def build_protocol() -> dict:
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    sheet = pd.read_csv(WORKSHEET, keep_default_na=False)
    if len(sheet) != 6 or sheet.event_id.astype(str).duplicated().any():
        raise ValueError("protected-swing worksheet must contain six unique primary events")
    required = {"event_id", "direction", "decision_et", "source_rule_reference", "review_status", *DECISION_FIELDS, *REVIEW_FIELDS}
    if not required.issubset(sheet.columns):
        raise ValueError("protected-swing worksheet is missing required adjudication fields")
    blank_fields = list(DECISION_FIELDS + REVIEW_FIELDS)
    populated = int(sheet[blank_fields].astype(str).apply(lambda col: col.str.strip().ne("")).sum().sum())
    if populated:
        raise ValueError("manual protected-swing adjudication fields must remain blank until source review")
    if not sheet.review_status.eq("pending").all():
        raise ValueError("all six protected-swing rows must remain pending")
    if not sheet.source_rule_reference.astype(str).str.strip().ne("").all():
        raise ValueError("each event must retain source rule references")

    high, low = source["protected_high"], source["protected_low"]
    expiry = source["smt_boundary"].get("day26_expiry")
    if not expiry or not expiry.get("timestamps"):
        raise ValueError("Day 26 source-backed SMT expiry evidence is missing")
    if not source.get("protected_swing_lifecycle", {}).get("smt_expiry_is_separate", False):
        raise ValueError("SMT expiry must remain separate from protected-swing lifecycle")

    return {
        "status": "source_separated_manual_protected_swing_review_pending",
        "sources": [
            {"role": x["role"], "video_id": x["video_id"], "caption_track": x["caption_track"], "sha256": x["sha256"]}
            for x in source["sources"]
        ],
        "protected_high": {
            "version": "Bootcamp Day 26 historical example",
            "condition": high["condition"], "result": high["result"],
            "timestamps": high["timestamps"], "rule_scope": high["scope"],
            "symmetric_rule_confirmed": False,
        },
        "protected_low": {
            "version": "2025 four-step checklist historical example",
            "positive_sequence": low["positive_example"]["sequence"],
            "positive_timestamps": low["positive_example"]["timestamps"],
            "negative_example": low["negative_example"]["finding"],
            "negative_timestamps": low["negative_example"]["timestamps"],
            "rule_scope": low["scope"], "symmetric_rule_confirmed": False,
        },
        "smt_confluence": {
            "definition": source["smt_boundary"]["2024_definition"],
            "day26_context": source["smt_boundary"]["day26"],
            "expiry_timestamps": expiry["timestamps"],
            "expiry_rule": expiry["source_rule"],
            "after_objective": expiry["after_objective"],
            "does_not_define_protected_swing_expiry": True,
        },
        "protected_swing_lifecycle": {
            "status": "unresolved",
            "high": source["protected_swing_lifecycle"]["protected_high"],
            "low": source["protected_swing_lifecycle"]["protected_low"],
            "open_questions": source["unresolved"],
        },
        "manual_review": {
            "event_rows": int(len(sheet)),
            "decision_fields_per_event": len(DECISION_FIELDS),
            "reviewer_evidence_fields_per_event": len(REVIEW_FIELDS),
            "populated_manual_fields": populated,
            "pending_rows": int(sheet.review_status.eq("pending").sum()),
            "manual_adjudication_required": True,
        },
        "implementation_gates": {
            "protected_swing_detector_enabled": False,
            "smt_as_standalone_entry_enabled": False,
            "failed_bos_other_mentor_rule_enabled": False,
            "trade_signals": 0, "backtest_trades": 0, "live_orders": 0,
        },
        "interpretation_limits": [
            "The Day 26 Protected High and 2025 Protected Low are separate historical examples, not symmetric rules.",
            "The Day 26 objective-based expiry applies to SMT confluence, not to the Protected High/Low swing lifecycle.",
            "The objective level for each event and the corresponding protected swing require manual chart/audio adjudication.",
            "The other mentor's failed-BOS method is explicitly not attributed to Fede.",
            "Historical 2024/2025 evidence is not assumed to be definitive 2026 behavior.",
            "No protected-swing selection, structure label, trade signal, backtest trade, P&L or live order is generated.",
        ],
    }


def main() -> None:
    report = build_protocol()
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "event_rows": report["manual_review"]["event_rows"],
        "decision_fields_per_event": report["manual_review"]["decision_fields_per_event"],
        "populated_manual_fields": report["manual_review"]["populated_manual_fields"],
        "pending_rows": report["manual_review"]["pending_rows"],
        "smt_expiry": report["smt_confluence"]["expiry_timestamps"],
        "protected_swing_lifecycle": report["protected_swing_lifecycle"]["status"],
        "automation": report["implementation_gates"]["protected_swing_detector_enabled"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
