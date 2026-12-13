"""One complete review export, using existing projections and verified histories."""
from fede_august_session_review422 import MODELS,find,FLAGS
from fede_august_precedence_clocks470 import project as precedence
from fede_august_session_m1_diagnostic505 import project as m1
from fede_august_session_m2_diagnostic504 import project as m2
from fede_august_session_m3_diagnostic507 import project as m3
from fede_2026_opportunity_ledger_review import clock
from fede_local_journal_store import digest

def project(base,inputs,stores,selected,rows,position_lifecycle=None):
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
    if position_lifecycle is not None:
        out["format"]="fede_august_complete_review_with_position_lifecycle/v1"
        out["position_lifecycle"]=project_position_lifecycle(base,inputs,selected,position_lifecycle)
    return dict(out,review_sha256=digest(out))


def decode_position_lifecycle(raw):
    """Decode an explicitly supplied risk/position/ledger binding from JSON."""
    from copy import deepcopy
    from datetime import date,datetime
    from fede_august_session_review422 import decode_ledger
    if not isinstance(raw,dict) or set(raw)!={"risk_inputs","binding","closure"}:
        raise ValueError("Exact optional position lifecycle block required")
    q=deepcopy(raw)
    ri=q["risk_inputs"]
    if not isinstance(ri,dict) or set(ri)!={"context_packet","plan","position","position_binding"}:
        raise ValueError("Exact risk inputs required")
    def dt(v):
        return datetime.fromisoformat(v) if isinstance(v,str) else v
    cp=ri["context_packet"]
    if not isinstance(cp,dict) or set(cp)!={"context","ledger_inputs","budget_scope","conditions","trigger_coverage"}:
        raise ValueError("Exact bound context packet required")
    cp["ledger_inputs"]=decode_ledger(cp["ledger_inputs"])
    ctx=cp["context"]
    if isinstance(ctx["day"],str):ctx["day"]=date.fromisoformat(ctx["day"])
    ctx["as_of"]=dt(ctx["as_of"])
    if cp["budget_scope"] is not None:cp["budget_scope"]["known_at"]=dt(cp["budget_scope"]["known_at"])
    for v in (cp["conditions"] or {}).values():
        if v is not None:v["available_at"]=dt(v["available_at"])
    if cp["trigger_coverage"] is not None:cp["trigger_coverage"]["available_at"]=dt(cp["trigger_coverage"]["available_at"])
    ri["plan"]["known_at"]=dt(ri["plan"]["known_at"])
    pos=ri["position"]
    pos["as_of"]=dt(pos["as_of"])
    pos["order"]["requested_at"]=dt(pos["order"]["requested_at"])
    pos["entry_fill"]["at"]=dt(pos["entry_fill"]["at"])
    pos["entry_fill"]["known_at"]=dt(pos["entry_fill"]["known_at"])
    pos["plan"]["known_at"]=dt(pos["plan"]["known_at"])
    for v in pos["exit_fills"]:
        v["at"]=dt(v["at"]);v["known_at"]=dt(v["known_at"])
    for v in pos["events"].values():
        v["at"]=dt(v["at"]);v["known_at"]=dt(v["known_at"])
    ri["position_binding"]["known_at"]=dt(ri["position_binding"]["known_at"])
    q["binding"]["known_at"]=dt(q["binding"]["known_at"])
    if q["closure"] is not None:
        q["closure"]["at"]=dt(q["closure"]["at"]);q["closure"]["known_at"]=dt(q["closure"]["known_at"])
    return q


def project_position_lifecycle(base,inputs,selected,block):
    """Bind supplied position risk to exactly one selected M1/M2/M3 dossier."""
    if not isinstance(block,dict) or set(block)!={"risk_inputs","binding","closure"}:
        raise ValueError("Exact position lifecycle block required")
    from fede_2026_position_budget_lifecycle import review as lifecycle_review
    from datetime import datetime
    from fede_2026_position_management_review import utc
    ctx=block["risk_inputs"]["context_packet"]["context"]
    if ctx["day"]!=inputs["day"] or ctx["session"]!=inputs["session"]:
        raise ValueError("Position context and session ledger differ")
    matches=[]
    for model in MODELS:
        c=base["cases"].get(model)
        if selected[model] is not None and c is not None and all((
            c["model"]==ctx["model"],c["opportunity_id"]==ctx["opportunity_id"],
            c["instrument"]==ctx["instrument"],c["feed_id"]==ctx["feed_id"],
            utc(datetime.fromisoformat(c["cut"]))==utc(inputs["as_of"]))):
            matches.append(model)
    if len(matches)!=1:
        raise ValueError("Position lifecycle must match exactly one selected M1/M2/M3 dossier")
    model=matches[0];case=base["cases"][model]
    result=lifecycle_review(risk_inputs=block["risk_inputs"],ledger_inputs=inputs,
        binding=block["binding"],closure=block["closure"])
    if result["later_budget_sha256"]!=digest(base["budget_review"]):
        raise ValueError("Position lifecycle budget differs from session review")
    if result["context_sha256"]!=block["risk_inputs"]["plan"]["context_sha256"]:
        raise ValueError("Position lifecycle context identity mismatch")
    out=dict(format="fede_session_position_lifecycle/v1",model=model,
        opportunity_id=ctx["opportunity_id"],dossier_row_hash=case["row_hash"],
        parent_session_sha256=base["review_sha256"],review=result,
        account_authenticated=False,broker_execution_authenticated=False,
        source_model_certified=False,execution_authorized=False,trade_signal=False,
        backtest_trade=False,live_order=False)
    return dict(out,review_sha256=digest(out))
