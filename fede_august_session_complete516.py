"""One complete review export, using existing projections and verified histories."""
from fede_august_session_review422 import MODELS,find,FLAGS
from fede_august_precedence_clocks470 import project as precedence
from fede_august_session_m1_diagnostic505 import project as m1
from fede_august_session_m2_diagnostic504 import project as m2
from fede_august_session_m3_diagnostic507 import project as m3
from fede_2026_opportunity_ledger_review import clock
from fede_local_journal_store import digest

def project(base,inputs,stores,selected,rows):
    ledger=base["budget_review"]["ledger"]
    cut=clock(inputs["as_of"])
    p=precedence(**inputs)
    if p["current_budget_sha256"]!=digest(base["budget_review"]):
        raise ValueError("Budget identity mismatch")
    models={}
    for model in MODELS:
        h=selected[model];d=None;status="no_dossier"
        if h is not None:
            r=find(rows[model],h);c=base["cases"][model]
            if c["row_hash"]!=h:raise ValueError("Selected row mismatch")
            if model=="M1":
                d=m1(stores[model],r,ledger);status=d["association_status"]
            elif model=="M2":
                status,d=m2(r,c,base,inputs,cut)
            else:
                d=m3(r,ledger);status=d["tape_status"]
        models[model]=dict(status=status,diagnostic=d)
    out=dict(format="fede_august_complete_review/v1",session_review=base,precedence=p,
        diagnostics=models,cut=base["cut"],parent_session_sha256=base["review_sha256"],
        independent_store_snapshots=True,atomic_cross_store_snapshot=False,
        retrospective_associations=True,source_model_certified=False,selected_model=None,
        **dict.fromkeys(FLAGS,False))
    return dict(out,review_sha256=digest(out))
