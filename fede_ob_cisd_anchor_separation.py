"""Keep Fede's historical OB zone and CISD reference-anchor rules distinct."""
from __future__ import annotations
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
OB_SOURCE = ROOT / "reports" / "fede_order_block_primary_review_2026-12-04.json"
CISD_SOURCE = ROOT / "reports" / "fede_cisd_primary_source_review_2026-12-04.json"
LIFECYCLE = ROOT / "reports" / "fede_b2026_ob_breaker_lifecycle_2026-12-03.json"
OUT = ROOT / "reports" / "fede_ob_cisd_anchor_separation_2026-12-04.json"


def build_report() -> dict:
    ob = json.loads(OB_SOURCE.read_text(encoding="utf-8"))
    cisd = json.loads(CISD_SOURCE.read_text(encoding="utf-8"))
    lifecycle = json.loads(LIFECYCLE.read_text(encoding="utf-8"))

    ob_boundary = ob["zone_boundary_variants"]
    cisd_rule = cisd["primary_definition"]
    reconciliation = cisd["anchor_reconciliation"]
    if reconciliation["status"] != "unresolved":
        raise ValueError("CISD anchor must remain unresolved until source chart/audio adjudication")
    if lifecycle["source_ob_adjudications"] or lifecycle["source_cisd_anchor_adjudications"]:
        raise ValueError("source adjudication counters unexpectedly nonzero")
    if lifecycle["trade_signals"] or lifecycle["backtest_trades"] or lifecycle["live_orders"]:
        raise ValueError("OB/CISD lifecycle inventory unexpectedly generated trades")

    return {
        "status": "ob_zone_and_cisd_reference_separated_anchor_unresolved",
        "source_identity": {
            "order_block_day18": {
                "video_id": ob["sources"][0]["video_id"],
                "caption_track": ob["sources"][0]["caption_track"],
                "sha256": ob["sources"][0]["sha256"],
            },
            "cisd_day34": {
                "video_id": cisd["sources"][0]["video_id"],
                "caption_track": cisd["sources"][0]["caption_track"],
                "sha256": cisd["sources"][0]["sha256"],
            },
            "live_backtest_2025": {
                "video_id": cisd["sources"][1]["video_id"],
                "caption_track": cisd["sources"][1]["caption_track"],
                "sha256": cisd["sources"][1]["sha256"],
            },
        },
        "ob_zone": {
            "historical_identification": ob["basic_identification"]["rule"],
            "boundary_variants": ob_boundary["early_lesson"],
            "stated_practice_in_day18": ob_boundary["stated_current_practice_in_lesson"],
            "refinement": ob_boundary["refinement"],
            "definitive_2026_status": ob_boundary["definitive_2026_status"],
            "decisional_vs_extreme": ob["block_types"],
            "high_quality_criteria": ob["high_quality_criteria"],
            "zone_geometry_candidates": ["last_full", "last_body", "series_full"],
            "zone_geometry_is_not_cisd_anchor": True,
        },
        "cisd_reference": {
            "meaning": cisd_rule["meaning"],
            "order_block_relationship": cisd_rule["order_block_relationship"],
            "body_close_requirement": cisd_rule["close_requirement"],
            "alternate_description": cisd_rule["alternate_description"],
            "cisd_vs_choch": cisd_rule["cisd_vs_choch"],
            "source_timestamps": cisd["evidence"][0]["timestamps"],
            "live_backtest_timestamps": cisd["evidence"][1]["timestamps"],
            "candidate_anchor_variants": reconciliation["variants"],
            "anchor_reconciliation_status": reconciliation["status"],
            "anchor_reconciliation_note": reconciliation["note"],
        },
        "candidate_mapping": {
            "open_of_ob_candle": {
                "engineering_candidate": "last_opposite_open",
                "status": "candidate_only_not_source_adjudicated",
            },
            "close_of_last_opposing_candle": {
                "engineering_candidate": "last_opposite_close",
                "status": "candidate_only_not_source_adjudicated",
            },
            "first_opposing_candle_open": {
                "engineering_candidate": "first_opposite_open",
                "status": "not_selected_as_canonical_by_primary_source",
            },
            "next_completed_candle_open": {
                "engineering_candidate": "next_completed_candle_open",
                "status": "engineering_sensitivity_only",
            },
            "multi_candle_opposing_series": {
                "engineering_candidate": "series_boundary_not_uniquely_defined",
                "status": "unresolved",
            },
        },
        "engineering_inventory": {
            "zone_geometry_rows": lifecycle["zone_geometry_rows"],
            "primary_zone_geometry_rows": lifecycle["primary_zone_geometry_rows"],
            "anchor_variant_rows": lifecycle["anchor_variant_rows"],
            "primary_anchor_variant_rows": lifecycle["primary_anchor_variant_rows"],
            "source_ob_adjudications": lifecycle["source_ob_adjudications"],
            "source_cisd_anchor_adjudications": lifecycle["source_cisd_anchor_adjudications"],
            "source_breaker_adjudications": lifecycle["source_breaker_adjudications"],
        },
        "separation_gate": {
            "cisd_reference_is_not_ob_zone_boundary": True,
            "cisd_body_close_rule_is_not_zone_mitigation_rule": True,
            "ob_zone_body_only_preference_is_not_canonical_2026_rule": True,
            "canonical_ob_zone_boundary_confirmed": False,
            "canonical_cisd_anchor_confirmed": False,
            "breaker_lifecycle_inferred_from_ob_or_cisd": False,
        },
        "implementation_gates": {
            "ob_detector_enabled": False,
            "cisd_detector_enabled": False,
            "breaker_detector_enabled": False,
            "trade_signals": 0,
            "backtest_trades": 0,
            "live_orders": 0,
        },
        "interpretation_limits": [
            "Day18's body-only marking preference concerns the OB zone in that historical lesson; it is not a definitive 2026 boundary.",
            "Day34's OB-open and last-opposing-close descriptions concern the CISD reference anchor; the primary source does not reconcile them.",
            "A CISD close beyond its reference is not equivalent to an OB zone being mitigated or invalidated.",
            "The 2025 live backtest's opposing-candle-series wording does not select a unique anchor.",
            "Do not infer Breaker formation or lifecycle from OB/CISD geometric overlap.",
            "No canonical candle, zone, anchor, OB, CISD or Breaker is selected from the six-event engineering inventory.",
        ],
    }


def main() -> None:
    report = build_report()
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "zone_geometry_rows": report["engineering_inventory"]["zone_geometry_rows"],
        "anchor_variant_rows": report["engineering_inventory"]["anchor_variant_rows"],
        "ob_boundary": report["ob_zone"]["definitive_2026_status"],
        "cisd_anchor": report["cisd_reference"]["anchor_reconciliation_status"],
        "source_adjudications": report["engineering_inventory"]["source_ob_adjudications"] + report["engineering_inventory"]["source_cisd_anchor_adjudications"],
        "detectors": report["implementation_gates"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
