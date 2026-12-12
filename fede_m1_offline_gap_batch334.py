"""Next earliest gaps; comparable performance only on shared complete windows."""
import json
from fede_m1_offline_gap_batch333 import PUBLIC as PRIOR,FINAL as PRIOR_REGISTRY,SPEC as PARENT,INPUT_REPORTS as OLD_REPORTS,check_gap_selection
from fede_m1_offline_coverage_registry import ROOT,build as registry,key,summary
from fede_m1_offline_registered_batch import build as registered
from fede_m1_offline_bracket import V2_MODES
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_gap_batch_section334_2026-12-11.json"
FINAL=ROOT/"reports/fede_m1_coverage_registry_section334_2026-12-11.json"
MATCHED=ROOT/"reports/fede_m1_matched_summary_section334_2026-12-11.json"
INPUT_REPORTS=OLD_REPORTS+((333,"fede_m1_offline_gap_batch","matched"),)
SPEC=dict(PARENT,version="M1_REGISTERED_GAP_LOOKBACK_334",parent_sha256=digest(PARENT),
    window_keys=[["2026-09-20","ASIA_PM"],["2026-09-21","ASIA_PM"]])

def matched_summary(c):
    """Restrict both histories to the identical complete window universe."""
    def complete(w,tag):return w["evidence"].get(tag,{}).get("status")=="complete"
    windows=[w for w in c["windows"] if complete(w,"v2_5") and complete(w,"v2_10")]
    keys={key(w) for w in windows}
    if len(keys)!=c["v2_matched_complete_windows"]:raise ValueError("Matched coverage mismatch")
    modes={}
    for mode in V2_MODES:
        def fills(days):
            fs=[f for f in c["configurations"][f"v2_{days}_{mode}"]["fills"] if key(f) in keys]
            a={(f["day"],f["session"],f["cut"]):f for f in fs}
            if len(a)!=len(fs):raise ValueError("Duplicate matched fill")
            return a
        a,b=fills(5),fills(10);shared=sorted(a.keys()&b.keys())
        modes[mode]=dict(five_day=summary([a[k]["net_usd"] for k in sorted(a,key=lambda k:k[2])]),
            ten_day=summary([b[k]["net_usd"] for k in sorted(b,key=lambda k:k[2])]),
            shared_positions=len(shared),only_five_day_positions=len(a.keys()-b.keys()),
            only_ten_day_positions=len(b.keys()-a.keys()),
            shared_fill_records_equal=all(a[k]==b[k] for k in shared),
            shared_net_delta_usd=round(sum(b[k]["net_usd"]-a[k]["net_usd"] for k in shared),2))
    return dict(version="M1_MATCHED_SUMMARY_334",registry_sha256=digest(c),matched_windows=len(keys),
        window_keys=[list(key(w)) for w in windows],modes=modes,
        independent_evaluation=False,source_fidelity_certified=False,execution_authorized=False)

def build():
    c=registry(reports=INPUT_REPORTS)
    if c!=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8")):raise ValueError("Prior registry changed")
    chosen=check_gap_selection(c,SPEC)
    r=registered(spec=SPEC,prior_path=PRIOR,prior_spec=PARENT,reports=INPUT_REPORTS)
    if r["prior_registry_sha256"]!=digest(c):raise ValueError("Registry binding mismatch")
    return dict(r,selected_gap_keys=chosen,prior_earlier_unstudied=len(c["unstudied_earlier_windows"]))

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    after=registry(reports=INPUT_REPORTS+((334,"fede_m1_offline_gap_batch","matched"),))
    FINAL.write_text(json.dumps(after,indent=2)+chr(10),encoding="utf-8")
    m=matched_summary(after);MATCHED.write_text(json.dumps(m,indent=2)+chr(10),encoding="utf-8")
    print("SPEC",r["spec_sha256"],flush=True)
    for k,v in r["matched_metrics"].items():print("METRICS",k,json.dumps(v),flush=True)
    print("TRANSITIONS",json.dumps({k:v for k,v in r["candidate_comparison"].items() if k!="records"}),flush=True)
    print("COVERAGE",{k:after[k] for k in ("studied_windows","candidate_observations","v2_five_day_complete_windows","v2_matched_complete_windows","diagnostic_only_windows","unstudied_windows")},flush=True)
    print("GAPS",after["unstudied_earlier_windows"],flush=True)
    print("MATCHED",json.dumps(m["modes"]["fixed"]),flush=True)
    print("RESULTS",{k:{f:v[f] for f in ("decisions","positions","wins","losses","net_usd")} for k,v in after["configurations"].items() if k.endswith("_fixed")},flush=True)
