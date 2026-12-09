"""Inventory impact of the source-corrected evening Asia clock; no row relabeling."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from fede_2026_source_schedule import SOURCE_WINDOWS, SOURCE_VIDEO_ID, SOURCE_FRAME_OFFSET_SECONDS

ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/"reports/fede_definitive_2026_primary_visual_evidence_2026-12-05/manifest.json"
OUTPUT=ROOT/"reports/fede_2026_session_migration_audit_2026-12-08.json"
TABLES=(
 ("reports/fede_b2026_execution_template_423.csv","window"),
 ("reports/fede_b2026_priority_chronology_audit_2026-11-30.csv","candidate_window"),
 ("reports/fede_daily_bias_review_264.csv","window"),
)
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def build():
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest["source_video"]["video_id"]!=SOURCE_VIDEO_ID:
        raise ValueError("Wrong source video")
    evidence=[]
    for offset in (467,SOURCE_FRAME_OFFSET_SECONDS):
        frame=next(f for f in manifest["frame_extraction"]["frames"] if f["offset_seconds"]==offset)
        path=MANIFEST.parent/frame["file"]
        if digest(path)!=frame["sha256"]:
            raise ValueError("Source frame hash mismatch")
        evidence.append({"offset_seconds":offset,"path":path.relative_to(ROOT).as_posix(),"sha256":frame["sha256"],
                         "visual_observation":"20:00-21:30 being written" if offset==467 else "20:00-21:30 (ASIA); 09:30-11:00 (NY AM)"})
    tables=[]
    for name,field in TABLES:
        path=ROOT/name
        with path.open(encoding="utf-8-sig",newline="") as f:
            counts=Counter(r[field] for r in csv.DictReader(f))
        if set(counts)!={"asia_0800_0930","ny_am_0930_1100"}:
            raise ValueError("Unexpected legacy window labels")
        tables.append({"path":name,"sha256":digest(path),"rows":sum(counts.values()),
                       "legacy_am_asia_rows":counts["asia_0800_0930"],"ny_am_rows":counts["ny_am_0930_1100"]})
    return {"source_video_id":SOURCE_VIDEO_ID,"source_timezone":"America/New_York",
            "source_windows":{k:[t.isoformat(timespec="minutes") for t in v] for k,v in SOURCE_WINDOWS.items()},
            "frame_evidence":evidence,"tables":tables,"counts_must_not_be_added_across_tables":True,
            "legacy_am_asia_valid_for_source":False,"legacy_rows_relabelled":False,
            "evening_data_coverage_verified":False,"evening_pipeline_migrated":False,
            "historical_daily_bias_promoted_to_2026":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    r=build()
    OUTPUT.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r["tables"],indent=2))
