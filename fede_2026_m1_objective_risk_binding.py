"""Bind declared point objectives to an exact M1 review; no order authorization."""
from datetime import datetime
from fractions import Fraction
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import observer_m1_review,review_observer_m1_risk,reconcile_observer_m1_position
from fede_day17_19_execution_review import ticks
from fede_2026_position_management_review import utc
from fede_2026_opportunity_ledger_review import ident
from fede_2026_m1_objective_ladder import compare_declared_final,TRIGGERS

FIELDS={"record_id","observer_payload_sha256","risk_plan_sha256","history_sha256",
        "trigger","final_level_id","intermediate_level_id","contextual_dol_level_id","known_at","evidence_ref"}

def review_objective_risk(*,output,prefix_rows,record_id,context_packet,plan,selection,htf_history=None):
    base=review_observer_m1_risk(output=output,prefix_rows=prefix_rows,record_id=record_id,
        context_packet=context_packet,plan=plan)
    r=base["declared_risk_review"];p=r["risk_plan"];cut=utc(context_packet["context"]["as_of"])
    if not isinstance(selection,dict) or not FIELDS<=set(selection)<=FIELDS|{"final_target_offset_ticks","stop_reference","contextual_dol_reference_id","period_dol","liquidity_poi_selection"}:
        raise ValueError("Exact objective declaration required")
    independent_dol="contextual_dol_reference_id" in selection
    if independent_dol and (selection["contextual_dol_level_id"] is not None or not isinstance(selection["contextual_dol_reference_id"],str)):
        raise ValueError("Declare exactly one contextual DOL reference")
    period_dol="period_dol" in selection
    if period_dol and (independent_dol or selection["contextual_dol_level_id"] is not None):
        raise ValueError("Declare exactly one contextual DOL reference")
    offset_declared="final_target_offset_ticks" in selection
    offset=selection.get("final_target_offset_ticks",0)
    if type(offset) is not int:raise ValueError("Integer directional target offset required")
    expected=dict(record_id=record_id,observer_payload_sha256=output["payload_sha256"],
        risk_plan_sha256=r["risk_plan_sha256"],
        history_sha256=htf_history["payload_sha256"] if htf_history is not None else None)
    if any(selection[k]!=v for k,v in expected.items()):raise ValueError("Objective declaration identity mismatch")
    known=utc(selection["known_at"])
    if known!=cut or utc(plan["known_at"])!=cut:raise ValueError("Declaration and risk plan must share decision cutoff")
    trigger=selection["trigger"]
    if trigger not in TRIGGERS:raise ValueError("Unknown trigger hypothesis")
    rows=observer_m1_review(output,prefix_rows=prefix_rows,htf_history=htf_history)
    row=next(x for x in rows if x["record_id"]==record_id)
    ladder=row["objective_ladders"][trigger]
    if ladder is None or utc(datetime.fromisoformat(ladder["cut"]))!=cut:
        raise ValueError("Trigger is not current candidate cutoff")
    # The last normalized half-minute close equals the completed minute close.
    close=prefix_rows[-1]["close_ticks"];side=p["side"]
    byid={x["level_id"]:x for x in ladder["levels"]}
    roles={}
    for role in ("final","intermediate","contextual_dol"):
        key=selection[role+"_level_id"]
        if key is None and role!="final":roles[role]=None;continue
        if not isinstance(key,str) or key not in byid:raise ValueError("Objective absent from bound ladder")
        l=byid[key];px=close+side*l["distance_ticks"]
        roles[role]=dict(level_id=key,price_ticks=px,origin_distance_ticks=l["distance_ticks"],
            planned_entry_distance_ticks=side*(px-p["entry_ticks"]),
            any_threshold_unobserved=l["any_threshold_unobserved"],
            all_threshold_unobserved=l["all_threshold_unobserved"],
            reference_count=len(l["references"]))
    fin=roles["final"];mid=roles["intermediate"]
    if fin["planned_entry_distance_ticks"]<=0:raise ValueError("Final reference not favorable to declared entry")
    target_ticks=fin["price_ticks"]+side*offset
    reward=side*(target_ticks-p["entry_ticks"])
    if target_ticks<=0 or reward<=0:raise ValueError("Final TP not favorable to declared entry")
    if mid is not None and not 0<mid["planned_entry_distance_ticks"]<reward:
        raise ValueError("Intermediate not between declared entry and final")
    stop_distance=side*(p["entry_ticks"]-p["initial_stop_ticks"])
    declared=dict(**expected,trigger=trigger,known_at=known.isoformat(),evidence_ref=ident(selection["evidence_ref"]),
        roles=roles,ladder_sha256=digest(ladder))
    if "liquidity_poi_selection" in selection:
        from fede_structure_liquidity_poi_tool import from_observer as structural,compare_at
        from fede_2026_model_review_contract import bound_minute_prefix
        chosen=selection["liquidity_poi_selection"]
        if not isinstance(chosen,dict) or set(chosen)!={"liquidity_id","poi_id","selection_at","review_sha256","evidence_ref"}:
            raise ValueError("Exact liquidity/POI selection declaration required")
        if not isinstance(chosen["selection_at"],str):
            raise ValueError("Explicit ISO liquidity/POI selection cutoff required")
        inv=structural(output=output,prefix_rows=prefix_rows,record_id=record_id)
        ob=next(o for o in output["payload"]["observations"] if o["cadence"]==60
                and any(c["record_id"]==record_id for c in o["candidate_geometry"]))
        minute=bound_minute_prefix(output["payload"],prefix_rows,ob["completed_bars"])
        bars=[dict(timestamp=b.start,open=b.open,high=b.high,low=b.low,close=b.close) for b in minute]
        comparison=compare_at(output=inv,bars=bars,liquidity_id=chosen["liquidity_id"],
            poi_id=chosen["poi_id"],selection_at=datetime.fromisoformat(chosen["selection_at"]))
        if comparison["review_sha256"]!=chosen["review_sha256"]:
            raise ValueError("Liquidity/POI review binding mismatch")
        declared["liquidity_poi_selection"]=dict(scope="observer_completed_prefix_only",
            evidence_ref=ident(chosen["evidence_ref"]),review=comparison,
            source_selection_confirmed=False,source_stop_or_target_rule_confirmed=False)
    if "stop_reference" in selection:
        from fede_2026_m1_stop_geometry import from_observer,bind_stop
        stop=selection["stop_reference"]
        if not isinstance(stop,dict) or set(stop) not in ({"reference_id","buffer_ticks"},{"reference_id","buffer_ticks","scope"}):
            raise ValueError("Exact stop reference declaration required")
        scope=stop.get("scope","observer_prefix")
        if scope not in ("observer_prefix","bound_current_session"):
            raise ValueError("Unknown stop reference scope")
        if scope=="bound_current_session" and htf_history is None:
            raise ValueError("Expanded stop requires bound history")
        inv=from_observer(output=output,prefix_rows=prefix_rows,record_id=record_id,
            htf_history=htf_history if scope=="bound_current_session" else None)
        declared["structural_stop"]=bind_stop(inv,reference_id=stop["reference_id"],buffer_ticks=stop["buffer_ticks"],
            entry_ticks=p["entry_ticks"],stop_ticks=p["initial_stop_ticks"])
        if "scope" in stop:
            declared["structural_stop"]["scope"]=scope
            if scope=="bound_current_session":
                declared["structural_stop"]["history_sha256"]=inv["history_sha256"]
    if independent_dol:
        from fede_2026_m1_contextual_dol import from_observer as dol_inventory,bind as bind_dol
        inv=dol_inventory(output=output,prefix_rows=prefix_rows,record_id=record_id,
            htf_history=htf_history,trigger=trigger)
        declared["independent_contextual_dol"]=bind_dol(inv,selection["contextual_dol_reference_id"],
            final_reference_ticks=fin["price_ticks"],tp_ticks=target_ticks)
    if period_dol:
        from fede_2026_m1_period_liquidity import from_observer as period_inventory,bind_period
        inv=period_inventory(output=output,prefix_rows=prefix_rows,record_id=record_id,
            htf_history=htf_history,include_reach=True)
        declared["period_contextual_dol"]=bind_period(inv,selection["period_dol"],local_direction=side,
            final_reference_ticks=fin["price_ticks"],tp_ticks=target_ticks)
    geometry=compare_declared_final(ladder,fin["level_id"])
    if offset_declared:
        declared["final_tp"]=dict(reference_level_id=fin["level_id"],reference_price_ticks=fin["price_ticks"],
            directional_offset_ticks=offset,price_ticks=target_ticks,planned_entry_distance_ticks=reward,
            relative_to_reference="before" if offset<0 else "beyond" if offset>0 else "at",
            source_offset_rule_confirmed=False)
        # Do not reuse the reference-relative intermediate list as TP-relative.
        geometry["inventoried_levels_between_planned_entry_and_tp"]=[l["level_id"] for l in ladder["levels"]
            if 0<side*(close+side*l["distance_ticks"]-p["entry_ticks"])<reward]
        geometry["declared_tp_path_certified"]=False
    return dict(**base,objective_declaration=declared,objective_declaration_sha256=digest(declared),
        objective_geometry=geometry,
        planned_gross_reward_risk_exact=str(Fraction(reward,stop_distance)),
        gross_ratio_excludes_costs=True,contextual_dol_same_direction_point_only=not (independent_dol or period_dol),
        source_target_rule_confirmed=False,source_break_even_rule_confirmed=False,
        objective_evidence_authenticated=False,break_even_authorized=False)

def reconcile_objective_position(*,output,prefix_rows,record_id,context_packet,plan,selection,
        objective_binding_sha256,position,position_binding,position_scope,post_ledger_inputs,htf_history=None):
    pre=review_objective_risk(output=output,prefix_rows=prefix_rows,record_id=record_id,
        context_packet=context_packet,plan=plan,selection=selection,htf_history=htf_history)
    if pre["objective_declaration_sha256"]!=objective_binding_sha256:raise ValueError("Position objective binding mismatch")
    roles=pre["objective_declaration"]["roles"];mp=position["plan"]
    mid=None if mp["intermediate"] is None else ticks(mp["intermediate"])
    expected_mid=None if roles["intermediate"] is None else roles["intermediate"]["price_ticks"]
    tp=pre["objective_declaration"].get("final_tp")
    expected_final=roles["final"]["price_ticks"] if tp is None else tp["price_ticks"]
    if ticks(mp["final_target"])!=expected_final or mid!=expected_mid:
        raise ValueError("Position objectives differ from declaration")
    if not utc(selection["known_at"])<=utc(mp["known_at"])<=utc(position["order"]["requested_at"]):
        raise ValueError("Management plan unavailable by order request")
    result=reconcile_observer_m1_position(output=output,prefix_rows=prefix_rows,record_id=record_id,
        context_packet=context_packet,plan=plan,position=position,position_binding=position_binding,
        position_scope=position_scope,post_ledger_inputs=post_ledger_inputs)
    return dict(**result,objective_risk_review=pre,objective_declaration_sha256=objective_binding_sha256,
        objective_evidence_authenticated=False,break_even_authorized=False)
