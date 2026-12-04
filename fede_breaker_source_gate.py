"""Source gate for Fede's partial Breaker definition; never detects Breakers."""
from __future__ import annotations
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
PRIMARY = ROOT / "reports" / "fede_unicorn_breaker_primary_review_2026-12-04.json"
LIFECYCLE = ROOT / "reports" / "fede_b2026_ob_breaker_lifecycle_2026-12-03.json"
OUT = ROOT / "reports" / "fede_breaker_source_gate_2026-12-04.json"


def build_gate() -> dict:
    source = json.loads(PRIMARY.read_text(encoding="utf-8"))
    lifecycle = json.loads(LIFECYCLE.read_text(encoding="utf-8"))
    if source["status"] != "primary_partial_definition_full_lifecycle_open":
        raise ValueError("primary Breaker source status changed; review before accepting gate")
    if lifecycle["source_breaker_adjudications"] != 0:
        raise ValueError("engineering inventory unexpectedly contains source-labelled Breakers")
    if source["trade_signals"] or source["backtest_trades"] or source["live_orders"]:
        raise ValueError("primary Breaker review unexpectedly generated trades")

    findings = {item["topic"]: item for item in source["primary_findings"]}
    return {
        "status": "primary_partial_breaker_definition_lifecycle_unresolved",
        "source": {
            "video_id": source["source"]["video_id"],
            "upload_date": source["source"]["upload_date"],
            "caption_track": source["source"]["caption_track"],
            "caption_cues": source["source"]["cue_count"],
            "sha256": source["source"]["sha256"],
            "visual_frames_reviewed": source["visual_review"]["frames_reviewed"],
        },
        "primary_supported": {
            "structure_area": findings["Partial Breaker definition"]["finding"],
            "relevance_filter": findings["Breaker relevance"]["finding"],
            "rejection_role": "The prior-structure-break area is expected to act as a rejection zone.",
            "unicorn_sequence": findings["Breaker plus FVG entry sequence"]["finding"],
            "attributes": source["confirmed_breaker_attributes"],
        },
        "cross_source": {
            "day31": source["cross_source_poi_role"]["day31"]["finding"],
            "day38": source["cross_source_poi_role"]["day38"]["finding"],
            "day44": source["cross_source_poi_role"]["day44"]["finding"],
            "distinct_from_order_block": True,
        },
        "secondary_only": {
            "broken_order_block_opposite_side_retest": source["secondary_course_text_boundary"],
            "primary_confirmation": False,
        },
        "unresolved_lifecycle": source["unresolved_breaker_lifecycle"],
        "engineering_inventory": {
            "geometry_rows": lifecycle["zone_geometry_rows"],
            "anchor_variant_rows": lifecycle["anchor_variant_rows"],
            "source_breaker_adjudications": lifecycle["source_breaker_adjudications"],
            "close_then_overlap_geometry_cases": lifecycle["primary_zone_lifecycle_counts"].get("strict_opposite_close_then_later_overlap", 0),
            "geometry_cases_are_breakers": False,
        },
        "implementation_gates": {
            "breaker_detector_enabled": False,
            "ob_detector_enabled": False,
            "cisd_detector_enabled": False,
            "fvg_overlap_alone_qualifies": False,
            "trade_signals": 0,
            "backtest_trades": 0,
            "live_orders": 0,
        },
        "limits": [
            "The 2024 primary source supports a prior-structure-break area and rejection behavior, not a full lifecycle.",
            "Not every FVG-overlapping block is a relevant Breaker.",
            "The secondary broken-OB/opposite-side-retest description is not upgraded to a primary rule.",
            "The qualifying swing, close-versus-wick rule, exact zone, retest, invalidation, mitigation and expiry remain unresolved.",
            "Day31/38 category mentions and Day44 reaction do not close the lifecycle.",
            "The 24 close-then-overlap observations are geometry only, not Breaker labels.",
            "The 2024 Unicorn method is not assumed to be definitive 2026 behavior.",
        ],
    }


def main() -> None:
    report = build_gate()
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "source_video_id": report["source"]["video_id"],
        "primary_supported_attributes": len(report["primary_supported"]["attributes"]),
        "unresolved_lifecycle_items": len(report["unresolved_lifecycle"]),
        "geometry_rows": report["engineering_inventory"]["geometry_rows"],
        "close_then_overlap_geometry_cases": report["engineering_inventory"]["close_then_overlap_geometry_cases"],
        "source_breaker_adjudications": report["engineering_inventory"]["source_breaker_adjudications"],
        "detector_enabled": report["implementation_gates"]["breaker_detector_enabled"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
