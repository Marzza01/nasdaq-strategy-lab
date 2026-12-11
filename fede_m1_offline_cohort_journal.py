"""Chronological exposed V2 archive extension with atomic decision journal.
No live execution, source certification, or untouched holdout.
"""
from datetime import date
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from fede_m1_offline_cohort import ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,replay,ResearchBudget,FLAGS,calendar
from fede_m1_offline_cohort_extension import PUBLIC as PRIOR,SPEC as PARENT,aggregate
from fede_m1_offline_journal import Journal,MODES
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_cohort_journal_section324_2026-12-11.json"
SPEC=dict(PARENT,version="M1_EXPOSED_JOURNALED_EXTENSION_324",parent_sha256=digest(PARENT),
    selection="first_four_calendar_eligible_windows_after_2026-10-05_by_utc_start",
    start_exclusive="2026-10-05",window_limit=4)
SPEC.pop("paired_dates")

def select(rows):
    seen=set();eligible=[]
    for i,r in enumerate(rows):
        key=(r["day"],r["session"])
        if key in seen:raise ValueError("Duplicate archive window")
        seen.add(key)
        if r["day"]>SPEC["start_exclusive"] and calendar(date.fromisoformat(r["day"]),r["session"],SPEC["contract"])["calendar_permits_observation"]:
            eligible.append((i,r))
    eligible.sort(key=lambda x:x[1]["start"])
    if len(eligible)<SPEC["window_limit"]:raise ValueError("Insufficient archive windows")
    return eligible[:SPEC["window_limit"]]

def reconcile(windows,snapshot):
    expected=[]
    for w in windows:
        if w["status"]=="complete":expected.extend(w["review_hashes"])
    actual=[dict(cut=b["cut"],results={k:digest(v) for k,v in b["results"].items()}) for b in snapshot["rows"]]
    if actual!=expected or snapshot["count"]!=len(expected):
        raise ValueError("Journal/report decision mismatch")
    return len(actual)

def build():
    m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    cov=COVERAGE.read_bytes();baseline=sha256(DATA.read_bytes()).hexdigest()
    old=json.loads(PRIOR.read_text(encoding="utf-8"))
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"]:
        raise ValueError("Archive integrity mismatch")
    if old["spec"]!=PARENT or old["spec_sha256"]!=digest(PARENT) or (old["manifest_sha256"],old["baseline_sha256"])!=(m["manifest_sha256"],baseline):
        raise ValueError("Parent report mismatch")
    selected=select(m["rows"]);prior={(w["day"],w["session"]) for w in old["windows"]}
    if any((r["day"],r["session"]) in prior for _,r in selected):raise ValueError("Repeated window")
    print("FROZEN "+str([(r["day"],r["session"]) for _,r in selected]),flush=True)
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"))
    config=dict(manifest_sha256=m["manifest_sha256"],baseline_sha256=baseline,economics=SPEC["economics"],budget_mode=SPEC["budget_mode"])
    budgets={k:ResearchBudget(SPEC["budget_mode"]) for k in MODES};windows=[]
    with TemporaryDirectory() as d:
        p=Path(d)/"decisions.db";backup=Path(d)/"backup.db"
        for i,r in selected:
            with Journal(p,**config) as j:
                recovered=j.restored_budgets()
                if any((recovered[k].used,recovered[k].last_cut)!=(budgets[k].used,budgets[k].last_cut) for k in MODES):
                    raise ValueError("Recovered budget mismatch")
                budgets=recovered
                def sink(**kw):
                    if not j.append(**kw):raise ValueError("Unexpected duplicate decision")
                w=replay(restore(private[i],r),raw,budgets,policy_version="v2",decision_sink=sink)
                windows.append(w)
                reconcile(windows,j.snapshot())
            print("WINDOW "+w["day"]+" "+w["session"]+" "+w["status"]+" "+str(w.get("counts")),flush=True)
        with Journal(p,**config) as j:
            snap=j.snapshot();j.backup(backup)
            restored=j.restored_budgets()
            if any((restored[k].used,restored[k].last_cut)!=(budgets[k].used,budgets[k].last_cut) for k in MODES):
                raise ValueError("Final budget mismatch")
        with Journal(backup,**config) as j:
            if j.snapshot()!=snap:raise ValueError("Backup mismatch")
        count=reconcile(windows,snap)
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Archive changed")
    return dict(spec=SPEC,spec_sha256=digest(SPEC),manifest_sha256=m["manifest_sha256"],baseline_sha256=baseline,
        prior_report_sha256=digest(old),selected_windows=len(selected),windows=windows,**aggregate(windows),
        decision_groups=count,mode_results=count*len(MODES),journal_head=snap["head"],backup_exact=True,
        report_hashes_exact=True,recovered_budgets_exact=True,temporary_databases_deleted_on_exit=True,
        independent_evaluation=False,contract_authenticated=False,receipt_clock_simulated=True,
        live_feed_connected=False,demo_connected=False,**FLAGS)

if __name__=="__main__":
    r=build()
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:r[k] for k in ("spec_sha256","complete_windows","missing_windows","processed_bars","common","overlapping_candidate_exclusions","statuses","summaries","decision_groups","mode_results","journal_head")},indent=2),flush=True)
