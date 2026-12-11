"""M1 diagnostic abstention review, not a source classifier or execution gate."""
from datetime import datetime
from fractions import Fraction
from fede_2026_bound_context_review import review as bound_review
from fede_2026_model_review_contract import observer_m1_review,review_observer_m1_risk,SHARED,SPECIFIC
from fede_2026_m1_objective_risk_binding import review_objective_risk

def declared_economics(risk,objective):
    """Same declared friction for stop and target scenarios; not actual costs."""
    p=risk["risk_plan"];d=objective["objective_declaration"]
    tp=d.get("final_tp",d["roles"]["final"])
    reward=tp["planned_entry_distance_ticks"]
    if reward<=0:raise ValueError("Nonpositive gross reward")
    cost=Fraction(p["entry_slippage_ticks"]+p["exit_slippage_ticks"],2)+Fraction(p["entry_fee_per_contract"])+Fraction(p["exit_fee_per_contract"])
    net=Fraction(reward,2)-cost
    loss=Fraction(risk["planned_risk_per_contract_usd_exact"])
    return dict(gross_reward_usd_per_contract_exact=str(Fraction(reward,2)),
        declared_friction_usd_per_contract_exact=str(cost),net_reward_usd_per_contract_exact=str(net),
        net_reward_to_planned_risk_exact=str(net/loss),
        positive_net_reward=net>0,minimum_source_rr=None,
        same_exit_friction_for_both_scenarios_assumption=True,actual_costs_authenticated=False)

def review(*,output,prefix_rows,record_id,context_packet=None,plan=None,selection=None,htf_history=None):
    if prefix_rows is None or not prefix_rows:raise ValueError("Bound prefix required")
    if plan is not None and context_packet is None or selection is not None and plan is None:
        raise ValueError("Incomplete declaration inputs")
    matches=[r for r in observer_m1_review(output,prefix_rows=prefix_rows,htf_history=htf_history)
             if r["record_id"]==record_id]
    if len(matches)!=1:raise ValueError("Unknown M1 candidate")
    row=matches[0];cut=datetime.fromisoformat(row["decision_cut"])
    ladders={k:v for k,v in row["objective_ladders"].items() if v is not None and datetime.fromisoformat(v["cut"])==cut}
    geometry=[];missing=[];reported=[];economics=None;budget=None;manual=None;objective=None;risk=None
    expanded=row.get("expanded_opening_context")
    opening_context=expanded if expanded is not None else row
    if not opening_context["opening_liquidity"]["any_opening_penetration"]:geometry.append("opening_penetration_not_observed")
    if not opening_context["opening_poi"]["any_valid_opening_contact"]:geometry.append("valid_opening_poi_contact_not_observed")
    if not any(opening_context["opening_sequence"]["summary"][k.removesuffix("_observed_at")]["all_completed_before_trigger_bar"] for k in ladders):
        geometry.append("prior_completed_joint_sequence_not_observed_at_current_trigger")
    if row["ifvg_chronology"]["first_strict_close_observed_at"] is None:geometry.append("strict_close_not_observed")
    if not any(v["level_count"] for v in ladders.values()):geometry.append("forward_point_reference_not_inventoried")
    if not any(v["all_threshold_unobserved_levels"] for v in ladders.values()):
        geometry.append("all_threshold_unobserved_forward_point_not_inventoried")
    htf=row["htf_context"]
    for tf in (15,60,240):
        states={v["state"] for k,v in htf["variants"].items() if k.startswith(str(tf)+"m_")}
        if not states or "insufficient" in states:geometry.append(f"htf_{tf}m_insufficient_variant")
        if len(states-{"insufficient"})>1:geometry.append(f"htf_{tf}m_variant_disagreement")
        if "mixed_or_equal" in states:geometry.append(f"htf_{tf}m_mixed_or_equal_variant")
    if htf_history is None:missing.append("bound_htf_history_missing")
    if context_packet is None:missing.append("account_and_session_context_missing")
    else:
        from fede_2026_position_management_review import utc
        ctx=context_packet["context"]
        if ctx["opportunity_id"]!=record_id or ctx["model"]!="M1" or ctx["instrument"]!="MNQ" or ctx["trigger_seconds"]!=60 or utc(ctx["as_of"])!=cut or ctx["feed_id"]!=prefix_rows[0]["feed_id"]:
            raise ValueError("Abstention context differs from candidate")
        manual=bound_review(**context_packet)
        budget=manual["budget_review"]["applicable_budget_status"]
        reported.extend(manual["blockers"])
    if plan is None:missing.append("risk_plan_missing")
    elif selection is None:
        risk=review_observer_m1_risk(output=output,prefix_rows=prefix_rows,record_id=record_id,context_packet=context_packet,plan=plan)["declared_risk_review"]
    else:
        objective=review_objective_risk(output=output,prefix_rows=prefix_rows,record_id=record_id,
            context_packet=context_packet,plan=plan,selection=selection,htf_history=htf_history)
        risk=objective["declared_risk_review"]
        economics=declared_economics(risk,objective)
        if not economics["positive_net_reward"]:reported.append("nonpositive_net_reward_under_declared_costs")
        if "structural_stop" not in objective["objective_declaration"]:missing.append("structural_stop_declaration_missing")
    if selection is None:missing.extend(("objective_declaration_missing","structural_stop_declaration_missing"))
    if risk is not None:reported.extend(risk["blockers"])
    source={k:row["source_conditions"][k] for k in SHARED+SPECIFIC["M1"]}
    supplied={k:None if manual is None else manual["condition_evidence"].get(k) for k in source}
    return dict(record_id=record_id,observer_payload_sha256=output["payload_sha256"],cut=row["decision_cut"],
        status="abstain_or_review",observer_blockers=row["blockers"],
        source_condition_states=source,manual_condition_evidence=supplied,
        geometry_diagnostics=geometry,opening_diagnostic_scope="bound_current_session" if expanded is not None else "observer_prefix",
        missing_declarations=missing,reported_review_blockers=list(dict.fromkeys(reported)),
        reported_budget_status=budget,declared_economics=economics,
        objective_declaration_sha256=None if objective is None else objective["objective_declaration_sha256"],
        geometry_absence_not_source_rejection=True,manual_evidence_not_independently_authenticated=True,
        source_path_certified=False,source_stop_rule_confirmed=False,minimum_source_rr=None,
        provider_authenticated=False,account_authenticated=False,execution_authorized=False,trade_signal=False,
        backtest_trade=False,live_order=False)
