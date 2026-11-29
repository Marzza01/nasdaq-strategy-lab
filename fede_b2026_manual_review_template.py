"""Build a blank, source-traceable manual adjudication template for priority B-2026 charts."""
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
FIELDS = [
    "daily_bias", "day_conditions_good", "htf_clarity", "external_liquidity_side",
    "external_liquidity_level", "internal_or_external", "poi_type", "poi_reaction_confirmed",
    "opportunity_model", "single_clear_fvg_on_path", "ifvg_body_close_confirmed",
    "ifvg_timeframe_minutes_verified", "clear_liquidity_target", "target_type_verified",
    "entry_trigger", "entry_timestamp_verified", "stop_reference", "break_even_rule",
    "take_profit_rule", "no_trade_reason", "source_video_timestamp", "reviewer_confidence",
    "reviewer_notes", "review_status"
]


def build_template(index):
    required = {"event_id", "chart_path", "status"}
    if not required.issubset(index.columns):
        raise ValueError(f"chart index missing: {sorted(required - set(index.columns))}")
    if index.event_id.duplicated().any():
        raise ValueError("priority chart event_id values must be unique")
    frame = index.copy()
    for field in FIELDS:
        frame[field] = ""
    frame["rulebook_version"] = "Fede 2026-08-27 primary; 2025 bootcamp secondary"
    frame["evidence_quality"] = "automatic subtitles; verify cited video segment before final label"
    return frame[["event_id", "chart_path", "status", "bar_count", "manual_review_required",
                  "rulebook_version", "evidence_quality", *FIELDS]]


def main():
    v2_index = REPORTS / "fede_b2026_priority_chart_index_v2.csv"
    if v2_index.is_file():
        index = pd.read_csv(v2_index)
        path = REPORTS / "fede_b2026_manual_adjudication_template_7_v2.csv"
    else:
        index = pd.read_csv(REPORTS / "fede_b2026_priority_chart_index.csv")
        path = REPORTS / "fede_b2026_manual_adjudication_template_7.csv"
    result = build_template(index)
    result.to_csv(path, index=False)
    print(f"rows={len(result)} fields={len(result.columns)} output={path.relative_to(ROOT)}")
    print("all_manual_fields_blank=" + str(bool((result[FIELDS] == "").all().all())))

if __name__ == "__main__":
    main()
