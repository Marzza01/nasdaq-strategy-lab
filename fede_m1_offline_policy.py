"""Versioned retrospective M1 scenario-selection hypothesis, not a source label or signal."""
from datetime import datetime,time
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import observer_m1_review
from fede_2026_source_schedule import NY,review_source_schedule

POLICY=dict(version="M1_HYPOTHESIS_V1",trigger="first_strict_close_observed_at",
    opening_window_minutes=30,sequence="all_completed_before_trigger_bar",
    path_anchor="penetration_start",path_variant="formation_bar",
    path_requirement="unique_opposing_fvg_formed_and_inverted_now",
    htf_anchor="session18",htf_width=1,htf_scope="within",
    htf_alignment="two_of_three_sufficient_15_60_240",
    target="nearest_unreached_local_confirmed_pivot",
    pair_tie_break="latest_penetration_then_higher_poi_tf_then_stable_id",
    same_cut_tie_break="lexicographic_record_id",source_rule_confirmed=False)
POLICY_SHA256=digest(POLICY)

def _evaluate(row):
    """Internal evaluator of a projection reconstructed from its exact bound inputs."""
    cut=datetime.fromisoformat(row["decision_cut"]);local=cut.astimezone(NY)
    reasons=[];chosen=None;target=None
    def check(ok,reason):
        if not ok:reasons.append(reason)
    schedule=review_source_schedule(cut)
    start=time(9,30) if schedule["source_window"]=="ny_am_0930_1100" else time(20)
    minutes=local.hour*60+local.minute-(start.hour*60+start.minute)
    check(schedule["phase"]=="operating_window" and 0<=minutes<POLICY["opening_window_minutes"],"outside_hypothesis_opening_window")
    chrono=row["ifvg_chronology"];trigger=POLICY["trigger"]
    check(chrono[trigger] is not None and datetime.fromisoformat(chrono[trigger])==cut,"no_current_strict_close")
    context=row.get("expanded_opening_context")
    check(context is not None,"bound_opening_context_missing")
    ladder=row["objective_ladders"][trigger]
    side=ladder["side"] if ladder is not None else None
    if context is not None:
        pairs=[p for p in context["opening_sequence"]["pairs"] if p["triggers"]["first_strict_close"][POLICY["sequence"]]]
        check(bool(pairs),"prior_completed_opening_sequence_missing")
        approach=context["approach_path"]
        eligible=[]
        for p in pairs:
            links=[r for r in approach["reference_links"] if r["reference_index"]==p["reference_index"] and r["pivot_width"]==p["pivot_width"]]
            if len(links)!=1:raise ValueError("Opening pair path reference mismatch")
            v=approach["scopes"][links[0]["anchors"][POLICY["path_anchor"]]]["variants"][POLICY["path_variant"]]
            if v["candidate_included"] and v["formed_count"]==v["first_strict_close_now"]==1:
                eligible.append(p)
        check(bool(eligible),"unique_approach_fvg_not_established")
        if eligible:
            chosen=sorted(eligible,key=lambda p:(-datetime.fromisoformat(p["penetration_bar"]).timestamp(),-p["poi_timeframe_minutes"],digest(p)))[0]
    variants=row["htf_context"]["variants"]
    states=[variants.get(f"{tf}m_w1_session18_within",{}).get("state") for tf in (15,60,240)]
    aligned="higher_highs_lows" if side==1 else "lower_highs_lows"
    check(side in (-1,1) and all(s in ("higher_highs_lows","lower_highs_lows","mixed_or_equal") for s in states) and states.count(aligned)>=2,"htf_majority_not_established")
    if ladder is not None and datetime.fromisoformat(ladder["cut"])==cut:
        levels=[l for l in ladder["levels"] if any(r["scope"]=="observer_prefix" and r["first_directional_threshold_at"] is None for r in l["references"])]
        if levels:target=min(levels,key=lambda l:(l["distance_ticks"],l["level_id"]))
    check(target is not None,"unreached_local_target_missing")
    return dict(record_id=row["record_id"],observer_payload_sha256=row["observer_payload_sha256"],cut=row["decision_cut"],
        policy_sha256=POLICY_SHA256,scenario_eligible=not reasons,exclusions=reasons,htf_states=states,
        opening_pair_sha256=digest(chosen) if chosen is not None else None,
        final_level_id=target["level_id"] if target is not None else None,
        source_conditions=dict(row["source_conditions"]),source_model=None,source_rule_confirmed=False,
        execution_authorized=False,trade_signal=False,backtest_trade=False)

def evaluate(*,output,prefix_rows,htf_history):
    if output["payload"]["input_kind"] not in ("offline_replay","synthetic_test"):
        raise ValueError("Historical or synthetic inputs only")
    rows=observer_m1_review(output,prefix_rows=prefix_rows,htf_history=htf_history)
    results=[_evaluate(r) for r in rows]
    if any(any(v!="unresolved" for v in r["source_conditions"].values()) for r in results):
        raise ValueError("Unexpected source promotion")
    # One candidate per cut in this hypothesis; selection does not use future returns.
    accepted=[r for r in results if r["scenario_eligible"]]
    if accepted:
        winner=min(accepted,key=lambda r:r["record_id"])
        for r in accepted:
            if r is not winner:
                r["scenario_eligible"]=False;r["exclusions"].append("same_cut_candidate_tie_break")
    return dict(policy_sha256=POLICY_SHA256,results=results,source_fidelity_certified=False,
        execution_authorized=False,trade_signal=False,backtest_trade=False)
