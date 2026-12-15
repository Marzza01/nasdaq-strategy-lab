"""Read-only joint objective-path diagnostic; no ranking or source promotion."""
from pathlib import Path
from datetime import datetime
from fede_august_session_review422 import run_request,collect,find,safe,MODELS
from fede_m1_review_workflow import open_pair,read_packet
from fede_m1_evidence_store import restore
from fede_local_journal_ui import strict_json
from fede_local_journal_store import canonical,digest
from fede_local_journal_backup import write_new
from fede_m2_dossier417 import M2Store
from fede_m3_dossier420 import M3Store
from fede_m1_objective_path_attachment import review as m1_review
from fede_m2_objective_path_attachment import review as m2_review
from fede_m3_objective_path_attachment import review as m3_review

def m1_attachment(store,row):
    # The panel selects integrated_review, not a separate objective_risk row.
    # Reproduce its own embedded declaration, never search for a similar plan.
    objective=row["result"]["sections"]["objective_risk"]
    if objective is None:return None
    raw=restore(row["input"]);seq=raw["observer_seq"]
    parent=store.observer.db.execute("SELECT output,row_hash FROM observer_events WHERE seq=?",(seq,)).fetchone()
    if parent is None or parent[1]!=raw["observer_row_hash"]:raise ValueError("M1 observer anchor mismatch")
    result=m1_review(output=strict_json(parent[0]),prefix_rows=store.observer.observer.rows[:seq],
        objective_binding_sha256=objective["objective_declaration_sha256"],
        **{k:raw[k] for k in ("record_id","context_packet","plan","selection","htf_history") if k in raw})
    return result

def derive(manifest,base_dir=None):
    session={k:v for k,v in manifest.items() if k not in {"position_lifecycle","scenario_adjudications"}}
    base=run_request(session,base_dir=base_dir);cut=datetime.fromisoformat(base["cut"])
    def local(v):
        p=Path(v)
        return p if base_dir is None or p.is_absolute() else Path(base_dir)/p
    cases={}
    for model in MODELS:
        slot=session["dossiers"][model]
        if slot is None:
            cases[model]=dict(status="no_dossier",row_hash=None,attachment=None);continue
        h=slot["row_hash"]
        if model=="M1":
            manager=open_pair(local(slot["observer"]),local(slot["evidence"]),read_packet(local(slot["config"])))
        else:manager=(M2Store if model=="M2" else M3Store)(local(slot["database"]))
        with manager as store,store.transaction():
            rows=store._history() if model=="M1" else store._rows()
            row=find(rows,h);case=collect(model,store,h,cut,verified_rows=rows)
            if strict_json(canonical(case))!=base["cases"][model]:raise ValueError("Dossier changed during path review")
            if model=="M1":
                a=m1_attachment(store,row)
            else:
                e=row["result"].get("economic")
                a=None if e is None else (m2_review if model=="M2" else m3_review)(
                    request=row["request"],economic_binding_sha256=e["economic_sha256"],request_sha256=digest(row["request"]))
            if a is not None:
                safe(a)
                if a["attachment_sha256"]!=digest({k:v for k,v in a.items() if k!="attachment_sha256"}):
                    raise ValueError("Path attachment digest mismatch")
                if datetime.fromisoformat(a["cut"])!=cut:raise ValueError("Path cutoff mismatch")
            cases[model]=dict(status="no_objective_declaration" if a is None else "geometry_only",
                row_hash=h,parent_review_sha256=case["review_sha256"],attachment=a,
                manual_blockers=case["manual_blockers"],geometry_blockers=case["geometry_blockers"],
                economic_blockers=case["economic_blockers"])
    if run_request(session,base_dir=base_dir)!=base:raise ValueError("Session changed during path review")
    out=dict(format="fede_august_session_objective_paths/v1",parent_session_sha256=base["review_sha256"],
        cut=base["cut"],session=base["session"],cases=cases,session_blockers=base["blockers"],
        market_consistency=base.get("market_consistency"),budget_status=base["budget_review"]["applicable_budget_status"],
        comparison_ready=False,independent_store_snapshots=True,atomic_cross_store_snapshot=False,
        comparable_path_counts_across_models=False,selected_model=None,source_model_certified=False,
        execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return strict_json(canonical(dict(out,diagnostic_sha256=digest(out))))

def export(manifest,result,dest,base_dir=None):
    if derive(manifest,base_dir)!=result:raise ValueError("Path diagnostic replay mismatch")
    write_new(dest,canonical(result).encode("utf-8"));return result
