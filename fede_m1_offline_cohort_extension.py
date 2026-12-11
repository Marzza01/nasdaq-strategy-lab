"""Frozen chronological V2 extension, full selected windows, not a holdout."""
from collections import Counter,defaultdict
from datetime import date
from hashlib import sha256
import json
from fede_m1_offline_cohort import (ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,replay,
    summary,ResearchBudget,FLAGS,calendar)
from fede_m1_offline_cohort_v2 import SPEC as PARENT
from fede_m1_opening_diagnostic import PUBLIC as DIAG
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_cohort_extension_section321_2026-12-11.json"
SPEC=dict(PARENT,version="M1_EXPOSED_COHORT_EXTENSION_321",parent_sha256=digest(PARENT),
    selection="next_two_paired_calendar_eligible_civil_dates_after_2026-09-29",
    start_exclusive="2026-09-29",paired_dates=2)

def select(rows):
    grouped=defaultdict(list)
    seen=set()
    for i,r in enumerate(rows):
        key=(r["day"],r["session"])
        if key in seen:raise ValueError("Duplicate manifest window")
        seen.add(key)
        if r["day"]>SPEC["start_exclusive"]:grouped[r["day"]].append((i,r))
    chosen=[]
    for d,items in sorted(grouped.items()):
        if len(items)!=2 or {r["session"] for _,r in items}!={"NY_AM","ASIA_PM"}:continue
        if not all(calendar(date.fromisoformat(d),r["session"],SPEC["contract"])["calendar_permits_observation"] for _,r in items):continue
        chosen.extend(sorted(items,key=lambda x:x[1]["start"]))
        if len(chosen)==2*SPEC["paired_dates"]:break
    if len(chosen)!=2*SPEC["paired_dates"]:raise ValueError("Insufficient predeclared windows")
    return chosen

def aggregate(rows):
    complete=[w for w in rows if w["status"]=="complete"]
    common=Counter();exclusions=Counter()
    for w in complete:
        common.update(w["common"]);exclusions.update(w["fixed_exclusions"])
    return dict(complete_windows=len(complete),missing_windows=len(rows)-len(complete),
        processed_bars=sum(w["bars"] for w in complete),common=dict(common),
        overlapping_candidate_exclusions=dict(exclusions),
        statuses={k:dict(sum((Counter(w["counts"][k]) for w in complete),Counter())) for k in SPEC["modes"]},
        summaries={k:summary([f["net_usd"] for w in complete for f in w["fills"][k]]) for k in SPEC["modes"]})

def build():
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));cov=COVERAGE.read_bytes();c=json.loads(cov)
    d=json.loads(DIAG.read_text(encoding="utf-8"));baseline=sha256(DATA.read_bytes()).hexdigest()
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=c["baseline_sha256"]:
        raise ValueError("Archive integrity mismatch")
    if (d["manifest_sha256"],d["baseline_sha256"])!=(m["manifest_sha256"],baseline):raise ValueError("Prior archive mismatch")
    selected=select(m["rows"]);prior={(w["day"],w["session"]) for w in d["windows"]}
    if any((w["day"],w["session"]) in prior for _,w in selected):raise ValueError("Repeated window")
    print("FROZEN "+str([(w["day"],w["session"]) for _,w in selected]),flush=True)
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"))
    budgets={k:ResearchBudget(SPEC["budget_mode"]) for k in SPEC["modes"]};rows=[]
    for i,meta in selected:
        w=replay(restore(private[i],meta),raw,budgets,policy_version="v2")
        rows.append(w);print("WINDOW "+w["day"]+" "+w["session"]+" "+w["status"]+" "+str(w.get("counts")),flush=True)
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Archive changed")
    return dict(spec=SPEC,spec_sha256=digest(SPEC),manifest_sha256=m["manifest_sha256"],baseline_sha256=baseline,
        selected_windows=len(selected),windows=rows,**aggregate(rows),independent_evaluation=False,
        contract_authenticated=False,receipt_clock_simulated=True,live_feed_connected=False,demo_connected=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:r[k] for k in ("spec_sha256","complete_windows","missing_windows","processed_bars","common","overlapping_candidate_exclusions","statuses","summaries")},indent=2),flush=True)
