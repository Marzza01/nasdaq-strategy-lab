"""Frozen matched five/ten-day V2 comparison, exposed historical archive only."""
from datetime import date
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from fede_m1_offline_cohort import ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,replay,ResearchBudget,FLAGS,calendar
from fede_m1_offline_cohort_journal import PUBLIC as PRIOR,SPEC as PARENT,reconcile
from fede_m1_offline_htf_diagnostic import PUBLIC as DIAG,SPEC as DIAG_SPEC
from fede_m1_offline_cohort_extension import aggregate
from fede_m1_offline_journal import Journal,MODES
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_lookback_section326_2026-12-11.json"
SPEC=dict(PARENT,version="M1_EXPOSED_LOOKBACK_326",parent_sha256=digest(PARENT),
    selection="first_two_eligible_windows_after_2026-10-07_by_utc_start",start_exclusive="2026-10-07",
    window_limit=2,lookbacks=[5,10],diagnostic_sha256=digest(DIAG_SPEC))
SPEC.pop("nominal_prior_weekdays")

def select(rows,*,spec=SPEC):
    seen=set();eligible=[]
    explicit=spec.get("window_keys")
    if explicit is not None:
        if not isinstance(explicit,list) or len(explicit)!=spec["window_limit"] or any(not isinstance(k,list) or len(k)!=2 or any(not isinstance(v,str) for v in k) for k in explicit):
            raise ValueError("Invalid frozen window keys")
        keys=[tuple(k) for k in explicit]
        if len(set(keys))!=len(keys):raise ValueError("Duplicate frozen window key")
        wanted=set(keys)
        for i,r in enumerate(rows):
            key=(r["day"],r["session"])
            if key in seen:raise ValueError("Duplicate archive window")
            seen.add(key)
            if key in wanted:
                if not calendar(date.fromisoformat(r["day"]),r["session"],spec["contract"])["calendar_permits_observation"]:
                    raise ValueError("Calendar-ineligible frozen window")
                eligible.append((i,r))
        eligible.sort(key=lambda x:x[1]["start"])
        if [(r["day"],r["session"]) for _,r in eligible]!=keys:
            raise ValueError("Frozen window missing or not chronological")
        return eligible
    for i,r in enumerate(rows):
        key=(r["day"],r["session"])
        if key in seen:raise ValueError("Duplicate archive window")
        seen.add(key)
        if r["day"]>spec["start_exclusive"] and calendar(date.fromisoformat(r["day"]),r["session"],spec["contract"])["calendar_permits_observation"]:
            eligible.append((i,r))
    eligible.sort(key=lambda x:x[1]["start"])
    if len(eligible)<spec["window_limit"]:raise ValueError("Insufficient archive windows")
    return eligible[:spec["window_limit"]]

def match(a,b):
    if any(a[k]!=b[k] for k in ("day","session")):raise ValueError("Window identity mismatch")
    if any(w["status"]!="complete" for w in (a,b)):return False
    if any(a[k]!=b[k] for k in ("bars","common")):raise ValueError("Geometry mismatch")
    if [r["cut"] for r in a["review_hashes"]]!=[r["cut"] for r in b["review_hashes"]]:raise ValueError("Cut mismatch")
    if a["history_sha256"]==b["history_sha256"] or a["history_minutes"]>=b["history_minutes"]:raise ValueError("Distinct expanded history required")
    return True

def check_history_bindings(windows,snap):
    expected={r["cut"]:w["history_sha256"] for w in windows if w["status"]=="complete" for r in w["review_hashes"]}
    if len(expected)!=snap["count"] or any(expected.get(r["cut"])!=r["history_sha256"] for r in snap["rows"]):
        raise ValueError("History binding mismatch")

def compare_decisions(before,after,cuts,*,include_result_hashes=False):
    """Match candidate IDs only within the same observer payload and cutoff."""
    left={r["cut"]:r for r in before if r["cut"] in cuts}
    right={r["cut"]:r for r in after if r["cut"] in cuts}
    if len(left)!=len(cuts) or len(right)!=len(cuts):raise ValueError("Missing matched cut")
    transitions=Counter();removed=Counter();added=Counter();details=[];blocked=[]
    for cut in sorted(cuts):
        a,b=left[cut],right[cut]
        if a["observer_payload_sha256"]!=b["observer_payload_sha256"]:raise ValueError("Observer mismatch")
        x,y=a["results"]["fixed"],b["results"]["fixed"]
        if "eligibility" not in x or "eligibility" not in y:
            blocked.append(dict(cut=cut,before=x["status"],after=y["status"]))
            continue
        xs={c["record_id"]:c for c in x["eligibility"]["results"]}
        ys={c["record_id"]:c for c in y["eligibility"]["results"]}
        if len(xs)!=len(x["eligibility"]["results"]) or len(ys)!=len(y["eligibility"]["results"]) or set(xs)!=set(ys):
            raise ValueError("Candidate identity mismatch")
        for rid in sorted(xs):
            u,v=xs[rid],ys[rid]
            gone=sorted(set(u["exclusions"])-set(v["exclusions"]))
            new=sorted(set(v["exclusions"])-set(u["exclusions"]))
            removed.update(gone);added.update(new)
            transitions["eligible" if u["scenario_eligible"] else "excluded", "eligible" if v["scenario_eligible"] else "excluded"]+=1
            details.append(dict(cut=cut,record_id=rid,before_eligible=u["scenario_eligible"],after_eligible=v["scenario_eligible"],
                removed_exclusions=gone,added_exclusions=new,before_htf=u["htf_states"],after_htf=v["htf_states"]))
            if include_result_hashes:
                details[-1].update(before_result_sha256=digest(u),after_result_sha256=digest(v),
                    before_exclusions=u["exclusions"],after_exclusions=v["exclusions"])
    return dict(matched_candidates=len(details),transitions={"_to_".join(k):v for k,v in transitions.items()},
        removed_exclusions=dict(removed),added_exclusions=dict(added),unpaired_budget_cuts=blocked,records=details)

def build(*,spec=SPEC,include_transitions=False):
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));cov=COVERAGE.read_bytes()
    baseline=sha256(DATA.read_bytes()).hexdigest();old=json.loads(PRIOR.read_text(encoding="utf-8"))
    diag=json.loads(DIAG.read_text(encoding="utf-8"))
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"]:
        raise ValueError("Archive mismatch")
    if old["spec"]!=PARENT or old["spec_sha256"]!=digest(PARENT) or (old["manifest_sha256"],old["baseline_sha256"])!=(m["manifest_sha256"],baseline):
        raise ValueError("Parent mismatch")
    if diag["spec"]!=DIAG_SPEC or diag["spec_sha256"]!=digest(DIAG_SPEC) or diag["prior_report_sha256"]!=digest(old):raise ValueError("Diagnostic mismatch")
    selected=select(m["rows"],spec=spec)
    print("FROZEN",[(r["day"],r["session"]) for _,r in selected],flush=True)
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"))
    config=dict(manifest_sha256=m["manifest_sha256"],baseline_sha256=baseline,economics=spec["economics"],budget_mode=spec["budget_mode"])
    rows={};journals={};decision_rows={}
    with TemporaryDirectory() as d:
        for days in spec["lookbacks"]:
            p=Path(d)/f"days{days}.db";backup=Path(d)/f"backup{days}.db"
            budgets={k:ResearchBudget(spec["budget_mode"]) for k in MODES};windows=[]
            for i,r in selected:
                with Journal(p,**config) as j:
                    recovered=j.restored_budgets()
                    if any((recovered[k].used,recovered[k].last_cut)!=(budgets[k].used,budgets[k].last_cut) for k in MODES):raise ValueError("Budget mismatch")
                    budgets=recovered
                    def sink(**kw):
                        if not j.append(**kw):raise ValueError("Duplicate decision")
                    w=replay(restore(private[i],r),raw,budgets,policy_version="v2",decision_sink=sink,nominal_prior_weekdays=days)
                    windows.append(w)
                    snap=j.snapshot();reconcile(windows,snap);check_history_bindings(windows,snap)
                print("WINDOW",days,w["day"],w["session"],w["status"],w.get("counts"),flush=True)
            with Journal(p,**config) as j:
                snap=j.snapshot();j.backup(backup)
            with Journal(backup,**config) as j:
                if j.snapshot()!=snap:raise ValueError("Backup mismatch")
                restored=j.restored_budgets()
                if any((restored[k].used,restored[k].last_cut)!=(budgets[k].used,budgets[k].last_cut) for k in MODES):raise ValueError("Final budget mismatch")
            key=str(days);rows[key]=windows
            if include_transitions:decision_rows[key]=snap["rows"]
            journals[key]=dict(declared_lookback_days=days,groups=snap["count"],mode_results=snap["count"]*len(MODES),head=snap["head"],backup_exact=True,history_hashes_exact=True)
    pairs=[(a,b) for a,b in zip(rows["5"],rows["10"],strict=True) if match(a,b)]
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Archive changed")
    result=dict(spec=spec,spec_sha256=digest(spec),manifest_sha256=m["manifest_sha256"],baseline_sha256=baseline,
        diagnostic_report_sha256=digest(diag),selected_windows=len(selected),matched_complete_windows=len(pairs),
        windows=rows,journals=journals,all_window_metrics={k:aggregate(v) for k,v in rows.items()},
        matched_metrics={k:aggregate([p[i] for p in pairs]) for i,k in enumerate(("5","10"))},
        independent_evaluation=False,contract_authenticated=False,receipt_clock_simulated=True,
        live_feed_connected=False,demo_connected=False,**FLAGS)
    if include_transitions:
        cuts={r["cut"] for a,b in pairs for r in a["review_hashes"]}
        result["candidate_comparison"]=compare_decisions(decision_rows["5"],decision_rows["10"],cuts,
            include_result_hashes=spec.get("include_candidate_result_hashes",False))
    return result

if __name__=="__main__":
    r=build()
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:r[k] for k in ("spec_sha256","selected_windows","matched_complete_windows","journals","matched_metrics")},indent=2),flush=True)
