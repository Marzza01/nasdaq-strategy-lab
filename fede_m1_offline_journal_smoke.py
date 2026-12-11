"""Verify historical decision persistence against section321, in a temporary private DB."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
from fede_m1_offline_cohort_extension import PUBLIC as PRIOR,SPEC
from fede_m1_offline_cohort import ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,replay,ResearchBudget,FLAGS
from fede_m1_offline_journal import Journal,MODES
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_journal_section322_2026-12-11.json"
def build():
    old=json.loads(PRIOR.read_text(encoding="utf-8"));m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    cov=COVERAGE.read_bytes();baseline=sha256(DATA.read_bytes()).hexdigest()
    if old["spec"]!=SPEC or old["spec_sha256"]!=digest(SPEC):raise ValueError("Spec mismatch")
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"]:
        raise ValueError("Archive mismatch")
    if (old["manifest_sha256"],old["baseline_sha256"])!=(m["manifest_sha256"],baseline):raise ValueError("Prior input mismatch")
    config=dict(manifest_sha256=m["manifest_sha256"],baseline_sha256=baseline,economics=SPEC["economics"],budget_mode=SPEC["budget_mode"])
    # The prior known target-exit and subsequent budget blocks exercise recovery.
    expected=next(w for w in old["windows"] if (w["day"],w["session"])==("2026-10-05","ASIA_PM"))
    i,meta=next((i,r) for i,r in enumerate(m["rows"]) if (r["day"],r["session"])==(expected["day"],expected["session"]))
    tape=restore(json.loads(TAPES.read_text(encoding="utf-8"))[i],meta);raw=load(DATA)
    with TemporaryDirectory() as d:
        p=Path(d)/"journal.db";b=Path(d)/"backup.db"
        inserted=[]
        def sink(**kw):
            # Close and reopen for EVERY evaluated cut, including budget blocks.
            with Journal(p,**config) as j:
                if not j.append(**kw):raise ValueError("Unexpected duplicate")
                if j.append(**kw):raise ValueError("Duplicate inserted")
                inserted.append(j.snapshot()["head"])
        budgets={k:ResearchBudget(SPEC["budget_mode"]) for k in MODES}
        actual=replay(tape,raw,budgets,policy_version="v2",decision_sink=sink)
        if actual!=expected:raise ValueError("Historical replay changed")
        with Journal(p,**config) as j:
            snapshot=j.snapshot();j.backup(b)
            restored=j.restored_budgets()
            if any(restored[k].used!=budgets[k].used or restored[k].last_cut!=budgets[k].last_cut for k in MODES):
                raise ValueError("Recovered budget differs")
        with Journal(b,**config) as j:
            if j.snapshot()!=snapshot:raise ValueError("Backup mismatch")
        if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Archive changed")
        return dict(scope="exposed historical offline persistence integration",prior_report_sha256=digest(old),
            config_sha256=digest(config),window=expected["day"]+" "+expected["session"],
            decision_groups=snapshot["count"],mode_results=snapshot["count"]*len(MODES),
            journal_head=snapshot["head"],intermediate_heads=inserted,
            statuses=expected["counts"],prior_window_exact=True,backup_exact=True,
            reconstructed_budget_exact=True,duplicate_retries_idempotent=True,
            temporary_databases_deleted_on_exit=True,independent_evaluation=False,
            no_raw_tape_exported=True,**FLAGS)
if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8");print(json.dumps(r,indent=2),flush=True)
