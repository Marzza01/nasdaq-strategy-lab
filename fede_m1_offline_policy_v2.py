"""Separate offline M1 eligibility hypothesis; V1 remains unchanged.

Source: IzV6U0RjU7k 09:32-10:43, 13:28-13:53, 19:11-19:46.
No exact personal decision, source label, order or real-time signal inferred.
"""
from datetime import datetime,time
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import observer_m1_review
from fede_2026_source_schedule import NY,review_source_schedule
from fede_m1_offline_policy import POLICY as V1,POLICY_SHA256 as V1_SHA256

POLICY=dict(V1,version="M1_HYPOTHESIS_V2",parent_sha256=V1_SHA256,
    sequence="weak_bar_order",path_requirement="candidate_included_no_remaining_opposing_strict_close_gaps",
    htf_alignment="15m_directional_alignment_all_three_sufficient_higher_conflicts_reported",
    same_bar_order="possible_not_proven",source_rule_confirmed=False)
POLICY_SHA256=digest(POLICY)

def _evaluate(row):
    cut=datetime.fromisoformat(row["decision_cut"]);local=cut.astimezone(NY)
    reasons=[];chosen=None;target=None;path_state="not_evaluated"
    schedule=review_source_schedule(cut)
    start=time(9,30) if schedule["source_window"]=="ny_am_0930_1100" else time(20)
    minutes=local.hour*60+local.minute-(start.hour*60+start.minute)
    if schedule["phase"]!="operating_window" or not 0<=minutes<POLICY["opening_window_minutes"]:
        reasons.append("outside_hypothesis_opening_window")
    trigger=POLICY["trigger"];chrono=row["ifvg_chronology"]
    current=chrono[trigger] is not None and datetime.fromisoformat(chrono[trigger])==cut
    if not current:reasons.append("no_current_strict_close")
    ladder=row["objective_ladders"][trigger];side=ladder["side"] if ladder is not None else None
    ctx=row.get("expanded_opening_context")
    if ctx is None:reasons.append("bound_opening_context_missing")
    elif current:
        pairs=[p for p in ctx["opening_sequence"]["pairs"] if p["triggers"]["first_strict_close"]["weak_bar_order"]]
        if not pairs:reasons.append("opening_sequence_missing")
        else:
            approach=ctx["approach_path"];eligible=[]
            for p in pairs:
                links=[r for r in approach["reference_links"] if r["reference_index"]==p["reference_index"] and r["pivot_width"]==p["pivot_width"]]
                if len(links)!=1:raise ValueError("Opening pair path reference mismatch")
                v=approach["scopes"][links[0]["anchors"][POLICY["path_anchor"]]]["variants"][POLICY["path_variant"]]
                if v["candidate_included"] and v["first_strict_close_now"]>=1 and v["without_strict_close"]==0:
                    eligible.append(p)
            path_state="passes" if eligible else "fails"
            if not eligible:reasons.append("opposing_approach_gap_unresolved")
            else:chosen=sorted(eligible,key=lambda p:(-datetime.fromisoformat(p["penetration_bar"]).timestamp(),-p["poi_timeframe_minutes"],digest(p)))[0]
    variants=(row.get("htf_context") or {}).get("variants",{})
    states=[variants.get(f"{tf}m_w1_session18_within",{}).get("state") for tf in (15,60,240)]
    aligned="higher_highs_lows" if side==1 else "lower_highs_lows"
    opposite="lower_highs_lows" if side==1 else "higher_highs_lows"
    if side not in (-1,1) or not all(s in ("higher_highs_lows","lower_highs_lows","mixed_or_equal") for s in states):
        reasons.append("htf_context_insufficient")
    elif states[0]!=aligned:reasons.append("15m_direction_not_aligned")
    if current and ladder is not None and datetime.fromisoformat(ladder["cut"])==cut:
        levels=[l for l in ladder["levels"] if any(r["scope"]=="observer_prefix" and r["first_directional_threshold_at"] is None for r in l["references"])]
        if levels:target=min(levels,key=lambda l:(l["distance_ticks"],l["level_id"]))
    if target is None:reasons.append("unreached_local_target_missing")
    return dict(record_id=row["record_id"],observer_payload_sha256=row["observer_payload_sha256"],cut=row["decision_cut"],
        policy_sha256=POLICY_SHA256,scenario_eligible=not reasons,exclusions=reasons,htf_states=states,
        higher_tf_conflicts=[tf for tf,s in zip((60,240),states[1:]) if side in (-1,1) and s==opposite],
        approach_status=path_state,opening_pair_sha256=digest(chosen) if chosen else None,
        same_bar_order_not_proven=bool(chosen and not chosen["triggers"]["first_strict_close"]["all_completed_before_trigger_bar"]),
        final_level_id=target["level_id"] if target else None,source_conditions=dict(row["source_conditions"]),
        source_model=None,source_rule_confirmed=False,execution_authorized=False,trade_signal=False,backtest_trade=False)

def evaluate(*,output,prefix_rows,htf_history):
    if output["payload"]["input_kind"] not in ("offline_replay","synthetic_test"):
        raise ValueError("Historical or synthetic inputs only")
    rows=observer_m1_review(output,prefix_rows=prefix_rows,htf_history=htf_history)
    results=[_evaluate(r) for r in rows]
    if any(any(v!="unresolved" for v in r["source_conditions"].values()) for r in results):
        raise ValueError("Unexpected source promotion")
    accepted=[r for r in results if r["scenario_eligible"]]
    if accepted:
        winner=min(accepted,key=lambda r:r["record_id"])
        for r in accepted:
            if r is not winner:
                r["scenario_eligible"]=False;r["exclusions"].append("same_cut_candidate_tie_break")
    return dict(policy_sha256=POLICY_SHA256,results=results,source_fidelity_certified=False,
        execution_authorized=False,trade_signal=False,backtest_trade=False)
