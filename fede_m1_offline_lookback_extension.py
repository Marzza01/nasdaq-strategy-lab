"""Next chronological matched V2 lookback batch with candidate-level transitions."""
import json
from fede_m1_offline_lookback_compare import ROOT,MANIFEST,PUBLIC as PRIOR,SPEC as PARENT,build as compare,select
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_lookback_section327_2026-12-11.json"
SPEC=dict(PARENT,version="M1_EXPOSED_LOOKBACK_327",parent_sha256=digest(PARENT),
    selection="first_two_eligible_windows_after_2026-10-08_by_utc_start",start_exclusive="2026-10-08")

def build():
    old=json.loads(PRIOR.read_text(encoding="utf-8"))
    if old["spec"]!=PARENT or old["spec_sha256"]!=digest(PARENT):raise ValueError("Parent mismatch")
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
    prior={(w["day"],w["session"]) for w in old["windows"]["5"]}
    if any((r["day"],r["session"]) in prior for _,r in select(manifest["rows"],spec=SPEC)):raise ValueError("Repeated session")
    r=compare(spec=SPEC,include_transitions=True)
    if (r["manifest_sha256"],r["baseline_sha256"])!=(old["manifest_sha256"],old["baseline_sha256"]):raise ValueError("Prior input mismatch")
    return dict(r,prior_report_sha256=digest(old))

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:r[k] for k in ("spec_sha256","matched_complete_windows","journals","matched_metrics")},indent=2),flush=True)
    print("TRANSITIONS",json.dumps({k:v for k,v in r["candidate_comparison"].items() if k!="records"}),flush=True)
