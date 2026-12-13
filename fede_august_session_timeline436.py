"""Retrospective chronological August session review over one declared ledger.
All decisions remain independent, exact-cut, read-only dossier reviews.
"""
from copy import deepcopy
from datetime import datetime,date
from pathlib import Path
from fede_august_session_review422 import run_request,MODELS,FLAGS
from fede_2026_opportunity_ledger_review import clock,bounds
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new

MAX_SNAPSHOTS=32

def review_timeline(request,*,base_dir=None):
    if not isinstance(request,dict) or set(request)!={"ledger","snapshots"}:
        raise ValueError("Exact timeline request required")
    ledger=request["ledger"]
    if not isinstance(ledger,dict) or "as_of" in ledger or not {"day","session","events","coverage"}<=set(ledger)<={
        "day","session","events","coverage","day_suitability","budget_plan","execution_reports","prior_execution_coverage"}:
        raise ValueError("One shared ledger without cutoff required")
    snapshots=request["snapshots"]
    if not isinstance(snapshots,list) or not 1<=len(snapshots)<=MAX_SNAPSHOTS:raise ValueError("Bounded snapshot list required")
    start,end=bounds(date.fromisoformat(ledger["day"]),ledger["session"])
    last=None;frames=[];prev=None;identities=set()
    for s in snapshots:
        if not isinstance(s,dict) or set(s)!={"cut","dossiers"} or set(s["dossiers"])!=set(MODELS):
            raise ValueError("Explicit snapshot and three model slots required")
        cut=clock(datetime.fromisoformat(s["cut"]))
        if not start<=cut<=end or (last is not None and cut<=last):
            raise ValueError("Strictly chronological session cutoffs required")
        last=cut
    # Validate all cutoffs before opening any store.
    for s in snapshots:
        cut=clock(datetime.fromisoformat(s["cut"]))
        q=deepcopy(ledger);q["as_of"]=cut.isoformat()
        r=run_request(dict(ledger=q,dossiers=s["dossiers"]),base_dir=base_dir)
        if any(r[k] is not False for k in FLAGS) or r["selected_model"] is not None:
            raise ValueError("Unexpected execution or model selection")
        if r["cut"]!=cut.isoformat() or r["ny_civil_date"]!=ledger["day"] or r["session"]!=ledger["session"]:
            raise ValueError("Snapshot identity mismatch")
        b=r["budget_review"]
        for c in r["cases"].values():
            if c is not None and c["instrument"] is not None and c["feed_id"] is not None:
                identities.add((c["instrument"],c["feed_id"]))
        # Never allow later assertions to fill the historical snapshot.
        # Only the actual visible ledger projection is hashed, not the full future history.
        frame=dict(cut=r["cut"],previous_snapshot_sha256=prev,session_review_sha256=r["review_sha256"],
            visible_budget_sha256=digest(b),model_states=b["ledger"]["model_states"],
            applicable_budget_status=b["applicable_budget_status"],available_models=r["available_models"],
            selected_dossier_hashes={m:None if c is None else c["row_hash"] for m,c in r["cases"].items()},
            blockers=r["blockers"],comparison_ready=r["comparison_ready"],review=r)
        prev=digest(frame);frames.append(dict(frame,snapshot_sha256=prev))
    blockers=[]
    if len(identities)>1:blockers.append("cross_snapshot_market_identity_conflict")
    # A timeline is a review of declared history, not an automatic backtest or an inferred trade series.
    out=dict(format="fede_august_session_timeline/v1",day=ledger["day"],session=ledger["session"],
       snapshots=frames,head_sha256=prev,reviewed_cutoffs=len(frames),
       market_identities=[dict(instrument=i,feed_id=f) for i,f in sorted(identities)],
       timeline_blockers=blockers,cutoffs_with_blockers=sum(bool(f["blockers"]) for f in frames),
       reviewed_cutoffs_without_blockers=sum(not f["blockers"] for f in frames),
       declared_ledger_only=True,independent_store_snapshots=True,atomic_cross_store_snapshot=False,
       coverage_inferred_from_missing_dossiers=False,source_model_certified=False,
       selected_model=None,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(out,timeline_sha256=digest(out))

def main():
    import argparse
    from fede_october_dossier413 import read_json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--request",required=True);p.add_argument("--output",required=True)
    a=p.parse_args();src=Path(a.request).resolve()
    r=review_timeline(read_json(src),base_dir=src.parent)
    write_new(a.output,canonical(r).encode("utf-8"))
    print(r["timeline_sha256"],r["reviewed_cutoffs"],flush=True)
if __name__=="__main__":main()
