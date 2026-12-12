"""Frozen next matched windows; distinguish source review from engineering policy."""
import json
from hashlib import sha256
from datetime import datetime
from fede_m1_offline_lookback_next import PUBLIC as PRIOR,SPEC as PARENT,compare_fills
from fede_m1_offline_lookback_compare import ROOT,MANIFEST,build as compare,select
from fede_2026_model_review_contract import htf_history_plan
from fede_2026_bound_context_review import digest
from fede_m1_offline_policy_v2 import POLICY,POLICY_SHA256

PUBLIC=ROOT/"reports/fede_m1_offline_lookback_section330_2026-12-11.json"
FRAMEWORK=ROOT/"reports/fede_definitive_2026_model_framework_poi_review_2026-12-04.json"
VISUAL=ROOT/"reports/fede_definitive_2026_m1_ifvg_sequence_2026-12-08/manifest.json"
SPEC=dict(PARENT,version="M1_EXPOSED_LOOKBACK_330",parent_sha256=digest(PARENT),
    selection="first_two_eligible_windows_after_2026-10-13_by_utc_start",start_exclusive="2026-10-13")

def source_boundary(framework,visual):
    if framework["source"]["video_id"]!=visual["source_video_id"] or framework["source"]["video_sha256"]!=visual["source_video_sha256"]:
        raise ValueError("Source identity mismatch")
    if framework["poi_priority"]["ranked_hierarchy"]!="not_provided" or visual["rule_confirmed_for_definitive_2026"] or visual["exact_gap_boundaries_verified"] or visual["first_eligible_candle_verified"]:
        raise ValueError("Unexpected evidence revision requires review")
    m1=next(m for m in framework["models"] if m["id"]=="M1")
    return dict(source_id=framework["source"]["video_id"],source_windows=m1["timestamps"],
        documented_sequence=m1["sequence"],poi_example=framework["poi_priority"]["explicit_poi"],
        ranking_status=framework["poi_priority"]["ranked_hierarchy"],
        trend_preference=framework["scenario_cooccurrence"]["m1_m2_trend_direction"],
        trend_span=framework["scenario_cooccurrence"]["trend_span"],
        invalidation_status=visual["invalidation_rule_status"],
        engineering_only=dict(opening_minutes=POLICY["opening_window_minutes"],sequence=POLICY["sequence"],
            htf_alignment=POLICY["htf_alignment"],target=POLICY["target"],pair_tie_break=POLICY["pair_tie_break"]),
        policy_sha256=POLICY_SHA256,review_of_existing_evidence_records_only=True,
        fresh_primary_audio_or_frames_reviewed=False,source_assertions_added=0,source_rule_confirmed=False)

def build():
    old=json.loads(PRIOR.read_text(encoding="utf-8"))
    if old["spec"]!=PARENT or old["spec_sha256"]!=digest(PARENT):raise ValueError("Parent mismatch")
    fw=json.loads(FRAMEWORK.read_text(encoding="utf-8-sig"));vis=json.loads(VISUAL.read_text(encoding="utf-8-sig"))
    evidence=source_boundary(fw,vis)
    evidence["framework_file_sha256"]=sha256(FRAMEWORK.read_bytes()).hexdigest()
    evidence["visual_manifest_file_sha256"]=sha256(VISUAL.read_bytes()).hexdigest()
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"));chosen=select(manifest["rows"],spec=SPEC)
    prior={(w["day"],w["session"]) for w in old["windows"]["5"]}
    if any((r["day"],r["session"]) in prior for _,r in chosen):raise ValueError("Repeated window")
    r=compare(spec=SPEC,include_transitions=True)
    if (r["manifest_sha256"],r["baseline_sha256"])!=(old["manifest_sha256"],old["baseline_sha256"]):raise ValueError("Prior input mismatch")
    plans=[]
    for _,m in chosen:
        for d in SPEC["lookbacks"]:
            p=htf_history_plan(datetime.fromisoformat(m["prefix_start"]),d)
            plans.append(dict(day=m["day"],session=m["session"],lookback=d,planned_prior_sessions=len(p["included_prior_dates"]),
                excluded_calendar_dates=p["excluded_calendar_dates"],roll_boundaries=p["roll_boundaries"]))
    return dict(r,prior_report_sha256=digest(old),source_boundary=evidence,history_plans=plans,
        fill_comparison=[compare_fills(a,b) for a,b in zip(r["windows"]["5"],r["windows"]["10"],strict=True)])

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    for k,v in r["matched_metrics"].items():
        print("METRICS",k,json.dumps(v),flush=True)
    print("TRANSITIONS",json.dumps({k:v for k,v in r["candidate_comparison"].items() if k!="records"}),flush=True)
    print("JOURNALS",json.dumps(r["journals"]),flush=True)
    print("FILLS",json.dumps({d:[dict(day=w["day"],session=w["session"],fills=w.get("fills")) for w in v] for d,v in r["windows"].items()}),flush=True)
    print("SPEC",r["spec_sha256"],flush=True)
