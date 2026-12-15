"""One complete review export, using existing projections and verified histories."""
from fede_august_session_review422 import MODELS,find,FLAGS
from fede_august_precedence_clocks470 import project as precedence
from fede_august_session_m1_diagnostic505 import project as m1
from fede_august_session_m2_diagnostic504 import project as m2
from fede_august_session_m3_diagnostic507 import project as m3
from fede_2026_opportunity_ledger_review import clock
from fede_local_journal_store import digest,encode

def project(base,inputs,stores,selected,rows,position_lifecycle=None,scenario_adjudications=None):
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
    if scenario_adjudications is not None:
        out["format"]="fede_august_complete_review_with_scenario_precedence/v1"
        if position_lifecycle is not None:
            out["format"]="fede_august_complete_review_with_position_lifecycle_and_scenario_precedence/v1"
        scenario=project_scenario_precedence(base,inputs,scenario_adjudications)
        if position_lifecycle is not None:
            scenario=apply_position_budget_guard(base,scenario,out["position_lifecycle"])
        out["scenario_precedence"]=scenario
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



def decode_scenario_adjudications(raw):
    """Decode explicit human adjudications for the source-ordered M1/M2/M3 gate."""
    from copy import deepcopy
    from datetime import date,datetime
    from fede_2026_scenario_precedence import OPPORTUNITY_STATES
    if not isinstance(raw,dict) or set(raw)!={"opportunities","trade_already_taken","day_conditions_good","binding"}:
        raise ValueError("Exact scenario adjudications block required")
    q=deepcopy(raw)
    if not isinstance(q["opportunities"],dict) or set(q["opportunities"])!=set(MODELS):
        raise ValueError("Explicit M1/M2/M3 opportunity adjudications required")
    def dt(v):
        return datetime.fromisoformat(v) if isinstance(v,str) else v
    def evidence_ref(v):
        if not isinstance(v,str) or not v.strip():raise ValueError("Non-empty evidence reference required")
    for model,item in q["opportunities"].items():
        if not isinstance(item,dict) or set(item)!={"state","known_at","evidence_ref"}:
            raise ValueError("Exact per-model adjudication required")
        if type(item["state"]) is not str or item["state"] not in OPPORTUNITY_STATES:
            raise ValueError("Invalid manual opportunity state")
        item["known_at"]=dt(item["known_at"]);evidence_ref(item["evidence_ref"])
    for name in ("trade_already_taken","day_conditions_good"):
        item=q[name]
        if not isinstance(item,dict) or set(item)!={"value","known_at","evidence_ref"}:
            raise ValueError("Exact session claim required")
        if item["value"] is not None and type(item["value"]) is not bool:
            raise ValueError("Session claim must be true, false or null")
        item["known_at"]=dt(item["known_at"]);evidence_ref(item["evidence_ref"])
    binding=q["binding"]
    expected={"parent_session_sha256","budget_sha256","day","session","as_of","instrument","feed_id","known_at","evidence_ref"}
    if not isinstance(binding,dict) or set(binding)!=expected:
        raise ValueError("Exact scenario adjudication binding required")
    binding["day"]=date.fromisoformat(binding["day"]) if isinstance(binding["day"],str) else binding["day"]
    binding["as_of"]=dt(binding["as_of"]);binding["known_at"]=dt(binding["known_at"])
    for k in ("parent_session_sha256","budget_sha256","session","instrument","feed_id","evidence_ref"):
        evidence_ref(binding[k])
    return q


def project_scenario_precedence(base,inputs,block):
    """Apply source-order precedence only to explicitly supplied manual states."""
    from datetime import datetime
    from fede_2026_scenario_precedence import review_2026_session_opportunities
    from fede_2026_source_schedule import review_source_schedule, SESSION_SOURCE_WINDOWS
    if not isinstance(block,dict) or set(block)!={"opportunities","trade_already_taken","day_conditions_good","binding"}:
        raise ValueError("Exact scenario adjudications block required")
    binding=block["binding"]
    if binding["day"]!=inputs["day"] or binding["session"]!=inputs["session"]:
        raise ValueError("Scenario adjudication day/session mismatch")
    if binding["as_of"]!=inputs["as_of"] or binding["known_at"]!=inputs["as_of"]:
        raise ValueError("Scenario adjudication cutoff mismatch")
    schedule=review_source_schedule(inputs["as_of"])
    expected_window=SESSION_SOURCE_WINDOWS.get(inputs["session"])
    if expected_window is None or schedule["ny_calendar_date"]!=inputs["day"].isoformat():
        raise ValueError("Scenario adjudication source calendar mismatch")
    if binding["parent_session_sha256"]!=base["review_sha256"]:
        raise ValueError("Scenario adjudication parent session mismatch")
    if binding["budget_sha256"]!=digest(base["budget_review"]):
        raise ValueError("Scenario adjudication budget identity mismatch")
    cases=[c for c in base["cases"].values() if c is not None]
    if not cases:raise ValueError("Scenario precedence requires at least one selected dossier")
    identities={(c["instrument"],c["feed_id"],clock(datetime.fromisoformat(c["cut"]))) for c in cases}
    if len(identities)!=1 or identities!={(binding["instrument"],binding["feed_id"],clock(binding["as_of"]))}:
        raise ValueError("Scenario adjudication market/cut identity mismatch")
    for model,item in block["opportunities"].items():
        if item["known_at"]>binding["as_of"]:
            raise ValueError(model+" adjudication is future evidence")
        if item["state"]=="available" and base["cases"].get(model) is None:
            raise ValueError(model+" available adjudication requires its selected dossier")
    for name in ("trade_already_taken","day_conditions_good"):
        if block[name]["known_at"]>binding["as_of"]:
            raise ValueError(name+" is future evidence")
    budget=base["budget_review"];trade=block["trade_already_taken"]["value"]
    budget_status=budget["applicable_budget_status"]
    session_taken=budget["session_trade_taken"]
    if budget_status not in ("consumed_reported","not_consumed_reported","unresolved"):
        raise ValueError("Unknown applicable budget status")
    # The manual claim describes this session, not an earlier daily trade.
    if session_taken is True and trade is not True:
        raise ValueError("Trade adjudication conflicts with consumed budget")
    if budget_status=="not_consumed_reported" and trade is not False:
        raise ValueError("Trade adjudication conflicts with unconsumed budget")
    if session_taken is False and trade is not False:
        raise ValueError("Trade adjudication conflicts with current session ledger")
    day=block["day_conditions_good"]["value"]
    ledger_day=budget["ledger"]["day_conditions_good"]
    if ledger_day is not None and day is not ledger_day:
        raise ValueError("Day-conditions adjudication conflicts with session ledger")
    states={m:block["opportunities"][m]["state"] for m in MODELS}
    review=review_2026_session_opportunities(
        m1=states["M1"],m2=states["M2"],m3=states["M3"],
        trade_already_taken=trade,day_conditions_good=day)
    # A resolved, timely applicable budget is a prerequisite even for a
    # manual-review candidate. Preserve the supplied session claim and states.
    budget_block=None
    if budget_status=="consumed_reported" and trade is not True:
        budget_block="applicable_budget_consumed_reported"
    elif (budget_status=="unresolved" or "budget_plan_not_known_at_session_start" in budget["blockers"]) and review["selected_scenario_for_manual_review"] is not None:
        budget_block="applicable_budget_unresolved"
    elif review["selected_scenario_for_manual_review"] is not None and (schedule["phase"]!="operating_window" or schedule["source_window"]!=expected_window):
        budget_block="outside_half_open_operating_window"
    if budget_block is None and base.get("market_consistency",{}).get("blockers") and review["selected_scenario_for_manual_review"] is not None:
        budget_block="market_prefix_consistency_unresolved"
    if budget_block is not None:
        review.update(status=budget_block,selected_scenario_for_manual_review=None,
                      m3_no_entry_fallback_satisfied=False,m3_after_missed_requires_adjudication=False)
    out=dict(format="fede_session_scenario_precedence/v1",review=review,
        opportunity_evidence=encode(block["opportunities"]),
        trade_already_taken_evidence=encode(block["trade_already_taken"]),
        day_conditions_evidence=encode(block["day_conditions_good"]),
        binding=encode(binding),
        budget_crosscheck=dict(applicable_budget_status=budget["applicable_budget_status"],
            ledger_session_trade_taken=budget["session_trade_taken"],
            manual_trade_already_taken=trade,day_conditions_good=day,
            budget_identity_verified=True),
        source_basis="F01-07 scenario precedence refinement; manual transcript-derived adjudication",
        chronology_verified_by_function=False,source_model_certified=False,
        execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(out,scenario_precedence_sha256=digest(out))


def apply_position_budget_guard(base,scenario,position):
    """A supplied entry consumes the slot even if the independent ledger omits it.

    Keep both original claims, their hashes and the mismatch visible. Never
    rewrite ledger history or infer a new actual trade, fill or account count.
    """
    from copy import deepcopy
    r=position["review"]
    case=base["cases"].get(position["model"])
    if (position["review_sha256"]!=digest({k:v for k,v in position.items() if k!="review_sha256"})
            or scenario["scenario_precedence_sha256"]!=digest({k:v for k,v in scenario.items() if k!="scenario_precedence_sha256"})
            or position["parent_session_sha256"]!=base["review_sha256"]
            or scenario["binding"]["parent_session_sha256"]!=base["review_sha256"]
            or r["later_budget_sha256"]!=digest(base["budget_review"])
            or scenario["binding"]["budget_sha256"]!=r["later_budget_sha256"]
            or case is None or case["row_hash"]!=position["dossier_row_hash"]
            or case["opportunity_id"]!=position["opportunity_id"]):
        raise ValueError("Position and scenario budget identity mismatch")
    if (r["entry_reported"] is not True or r["session_slot_consumed_from_supplied_entry"] is not True
            or r["slot_released_by_exit"] is not False or r["reentry_authorized"] is not False):
        raise ValueError("Invalid supplied position budget evidence")
    out=deepcopy(scenario);out.pop("scenario_precedence_sha256")
    q=out["review"]
    conflict=q["trade_already_taken"] is not True or base["budget_review"]["session_trade_taken"] is not True
    out["position_budget_crosscheck"]=dict(position_lifecycle_sha256=position["review_sha256"],
        parent_session_sha256=base["review_sha256"],budget_sha256=r["later_budget_sha256"],
        entry_reported=True,session_slot_consumed_from_supplied_entry=True,slot_released_by_exit=False,
        ledger_execution_linked=r["ledger_execution_linked"],
        ledger_session_trade_taken=base["budget_review"]["session_trade_taken"],
        manual_trade_already_taken=q["trade_already_taken"],claims_conflict_or_unresolved=conflict,
        reported_remaining_contracts=r["reported_remaining_contracts"],
        closure_reason_reported=r["closure_reason_reported"],
        broker_execution_authenticated=False,execution_authorized=False)
    if conflict or q["selected_scenario_for_manual_review"] is not None:
        q["status"]="reported_position_consumes_session_slot"
    q.update(selected_scenario_for_manual_review=None,m3_no_entry_fallback_satisfied=False,
        m3_after_missed_requires_adjudication=False)
    return dict(out,scenario_precedence_sha256=digest(out))
