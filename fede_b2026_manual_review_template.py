"""Build a blank, timestamped manual adjudication template for priority B-2026 charts."""
from pathlib import Path

import pandas as pd

from fede_b2026_review_schema import FIELDS

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
EVENTS = REPORTS / "fede_b2026_event_review_candidates_132.csv"


def build_template(index):
    required = {
        "event_id", "candidate_timestamp", "chart_path", "status",
        "bar_count", "manual_review_required",
    }
    if not required.issubset(index.columns):
        raise ValueError(f"chart index missing: {sorted(required - set(index.columns))}")
    if index.event_id.duplicated().any():
        raise ValueError("priority chart event_id values must be unique")
    frame = index.copy()
    timestamps = pd.to_datetime(frame["candidate_timestamp"], utc=True, errors="coerce")
    if timestamps.isna().any():
        raise ValueError("every priority event requires a valid source IFVG timestamp")
    frame["candidate_timestamp"] = frame["candidate_timestamp"].astype(str)
    for field in FIELDS:
        frame[field] = ""
    frame["rulebook_version"] = "Fede 2026-08-27 primary; 2025 bootcamp secondary"
    frame["evidence_quality"] = "automatic subtitles; verify cited video segment before final label"
    return frame[[
        "event_id", "candidate_timestamp", "chart_path", "status", "bar_count",
        "manual_review_required", "rulebook_version", "evidence_quality", *FIELDS,
    ]]


def main():
    index_path = REPORTS / "fede_b2026_priority_chart_index_v2.csv"
    if not index_path.is_file():
        raise FileNotFoundError("priority chart index v2 is required")
    index = pd.read_csv(index_path, dtype={"event_id": str})
    events = pd.read_csv(EVENTS, dtype={"event_id": str, "ifvg_available_at": str})
    if not {"event_id", "ifvg_available_at"}.issubset(events.columns):
        raise ValueError("event manifest must contain event_id and ifvg_available_at")
    if events["event_id"].duplicated().any():
        raise ValueError("event manifest event_id values must be unique")
    index = index.merge(
        events[["event_id", "ifvg_available_at"]].rename(
            columns={"ifvg_available_at": "candidate_timestamp"}
        ),
        on="event_id", how="left", validate="one_to_one",
    )
    if index["candidate_timestamp"].isna().any():
        missing = index.loc[index["candidate_timestamp"].isna(), "event_id"].tolist()
        raise ValueError(f"priority events missing source IFVG timestamps: {missing}")
    output = REPORTS / "fede_b2026_manual_adjudication_template_7_v3.csv"
    result = build_template(index)
    result.to_csv(output, index=False)
    print(f"rows={len(result)} manual_fields={len(FIELDS)} output={output.relative_to(ROOT)}")
    print("all_manual_fields_blank=" + str(bool((result[FIELDS] == "").all().all())))
    print("candidate_timestamps_verified=" + str(bool(result["candidate_timestamp"].notna().all())))


if __name__ == "__main__":
    main()
