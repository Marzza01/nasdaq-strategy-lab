"""Offline V1 bracket scenario: declared economics, no live execution or source promotion."""
from datetime import datetime
from fractions import Fraction
from fede_2026_bound_context_review import digest,context_identity
from fede_m1_offline_policy import evaluate,POLICY_SHA256,POLICY
from fede_2026_model_review_contract import observer_m1_review,review_observer_m1_risk
from fede_2026_m1_stop_geometry import from_observer,bind_stop
from fede_b2026_bracket_replay import Bracket,replay_bracket,ticks
from fede_2026_source_schedule import review_source_schedule,NY
from fede_2026_risk_position_review import money,count

SPEC=dict(version="M1_BRACKET_BASELINE_V1",eligibility_policy_sha256=POLICY_SHA256,
    stop="current_strict_close_bar_adverse_extreme",buffer_ticks=1,
    entry="next_bar_open_with_adverse_slippage_only_if_receipt_at_cut",
    quantity="floor_at_decision_close_never_resize_using_future_open",
    reject_open="invalid_bracket_or_initial_risk_over_budget",
    target="V1_selected_local_level_no_offset",management="fixed_bracket_no_be_no_partials",
    exit="existing_conservative_minute_replay",source_rule_confirmed=False)
SPEC_SHA256=digest(SPEC)
BE_SPEC=dict(version="M1_BRACKET_BE_V1",baseline_sha256=SPEC_SHA256,
    intermediate="nearest_confirmed_local_pivot_strictly_between_decision_close_and_final_including_previously_reached",
    activation="first_observed_touch_surviving_bar_then_next_bar",stop="actual_entry_price",
    invalid_after_open="retain_fixed_bracket",no_intermediate="retain_fixed_bracket",
    net_zero_guaranteed=False,source_rule_confirmed=False)
BE_SPEC_SHA256=digest(BE_SPEC)
PARTIAL_SPEC=dict(version="M1_BRACKET_PARTIAL_BE_V1",be_spec_sha256=BE_SPEC_SHA256,
    quantity="floor_half_initial_contracts",one_contract="auto_be_only",
    exit="intermediate_threshold_minus_adverse_slippage",same_bar_stop="stop_first",
    remaining_stop="entry_price_next_bar",source_rule_confirmed=False)
PARTIAL_SPEC_SHA256=digest(PARTIAL_SPEC)
from fede_m1_offline_policy_v2 import evaluate as evaluate_v2,POLICY_SHA256 as V2_POLICY_SHA256
V1_MODES={"fixed":SPEC_SHA256,"auto_be":BE_SPEC_SHA256,"partial_be":PARTIAL_SPEC_SHA256}
V2_SPECS={k:dict(version="M1_V2_"+k.upper(),eligibility_policy_sha256=V2_POLICY_SHA256,
    inherited_v1_bracket_sha256=v,source_rule_confirmed=False) for k,v in V1_MODES.items()}
V2_MODES={k:digest(v) for k,v in V2_SPECS.items()}

def intermediate_level(ladder,final):
    return min((l for l in ladder["levels"] if 0<l["distance_ticks"]<final["distance_ticks"]
        and any(r["scope"]=="observer_prefix" for r in l["references"])),
        key=lambda l:(l["distance_ticks"],l["level_id"]),default=None)
FLAGS=dict(source_fidelity_certified=False,execution_authorized=False,trade_signal=False,
    backtest_trade=False,live_order=False)

def economics(equity_usd,risk_percent,commission_round_trip_usd,slippage_ticks_per_side):
    eq=money(equity_usd,"equity");pct=money(risk_percent,"risk percent")
    fee=money(commission_round_trip_usd,"commission")
    slip=count(slippage_ticks_per_side,"slippage")
    if eq<=0 or not Fraction(1,2)<=pct<=Fraction(7,10):raise ValueError("Positive equity and 0.5-0.7 percent required")
    # Existing replay rounds USD to cents; require exactly representable cent fees.
    if (fee*100).denominator!=1:raise ValueError("Commission must be whole cents")
    return eq,pct,fee,slip

def _plan_and_replay(*,cut,side,close_ticks,stop_ticks,target_ticks,terms,bars,auto_be_ticks=None,partial_be=False):
    if type(partial_be) is not bool:raise ValueError("Explicit partial mode required")
    if auto_be_ticks is not None and (type(auto_be_ticks) is not int or auto_be_ticks<=0 or not 0<side*(auto_be_ticks-close_ticks)<side*(target_ticks-close_ticks)):
        raise ValueError("Invalid declared intermediate level")
    eq,pct,fee,slip=terms;budget=eq*pct/100
    if type(side) is not int or side not in (-1,1) or any(type(x) is not int or x<=0 for x in (close_ticks,stop_ticks,target_ticks)):
        raise ValueError("Invalid tick geometry")
    if side*(close_ticks-stop_ticks)<=0 or side*(target_ticks-close_ticks)<=0:
        return dict(status="invalid_decision_bracket",**FLAGS)
    unit=Fraction(side*(close_ticks-stop_ticks)+2*slip,2)+fee
    n=budget//unit
    plan=dict(decision_close_ticks=close_ticks,stop_ticks=stop_ticks,target_ticks=target_ticks,
        side=side,contracts=n,equity_usd_exact=str(eq),risk_percent_exact=str(pct),
        commission_round_trip_usd_exact=str(fee),slippage_ticks_per_side=slip,
        budget_usd_exact=str(budget),planned_risk_per_contract_usd_exact=str(unit),
        planned_total_risk_usd_exact=str(n*unit),minimum_source_rr=None)
    out=dict(plan=plan,plan_sha256=digest(plan),**FLAGS)
    if n<1:return dict(out,status="insufficient_risk_budget")
    # Opening veto uses only the next opening price, not subsequent OHLC.
    if not bars or bars[0].start!=cut:raise ValueError("Missing next opening")
    opening=ticks(bars[0].open);entry=opening+side*slip
    if entry<=0 or any(side*(x-stop_ticks)<=0 or side*(target_ticks-x)<=0 for x in (opening,entry)):
        return dict(out,status="not_filled_invalid_bracket_at_open")
    opening_risk=(Fraction(side*(entry-stop_ticks)+slip,2)+fee)*n
    out["opening_implied_risk_usd_exact"]=str(opening_risk)
    if opening_risk>budget:return dict(out,status="opening_risk_exceeds_budget")
    # Replay validates contiguous bars through the source-window end.
    auto=auto_be_ticks is not None and side*(auto_be_ticks-entry)>0
    if auto_be_ticks is not None:
        out["automatic_be_review"]=dict(intermediate_ticks=auto_be_ticks,
            status="enabled" if auto else "not_between_actual_entry_and_target",source_rule_confirmed=False)
    partial_n=n//2 if partial_be and auto else 0
    if partial_be:
        out["partial_review"]=dict(planned_contracts=partial_n,
            status="enabled" if partial_n else "single_contract_auto_be_only" if auto else "no_valid_intermediate",
            source_rule_confirmed=False)
    result=replay_bracket(Bracket(cut,side,stop_ticks/4,target_ticks/4,slip,float(fee),contracts=n),
        bars,clock_policy="source_2026_research",**({"auto_be_price":auto_be_ticks/4} if auto else {}),
        **({"partial_contracts":partial_n} if partial_n else {}))
    if result["status"]!="simulated_bracket_scenario_only" or ticks(result["entry_price"])!=entry:
        raise ValueError("Replay entry mismatch")
    # No resizing with the realized opening price; gap losses can exceed planned risk.
    return dict(out,status="offline_bracket_scenario",scenario=result,
        initial_risk_not_maximum_loss=True)

def run(*,output,prefix_rows,htf_history,bars,equity_usd,risk_percent,commission_round_trip_usd,slippage_ticks_per_side,management="fixed",policy_version="v1"):
    if management not in V1_MODES:raise ValueError("Unknown management hypothesis")
    if policy_version not in ("v1","v2"):raise ValueError("Unknown eligibility hypothesis")
    spec_hash=(V1_MODES if policy_version=="v1" else V2_MODES)[management]
    terms=economics(equity_usd,risk_percent,commission_round_trip_usd,slippage_ticks_per_side)
    choice=(evaluate if policy_version=="v1" else evaluate_v2)(output=output,prefix_rows=prefix_rows,htf_history=htf_history)
    if policy_version=="v2" and choice["policy_sha256"]!=V2_POLICY_SHA256:raise ValueError("V2 policy identity mismatch")
    base=dict(spec_sha256=spec_hash,eligibility=choice,**FLAGS)
    eligible=[r for r in choice["results"] if r["scenario_eligible"]]
    if not eligible:return dict(base,status="no_eligible_scenario")
    if len(eligible)!=1:raise ValueError("Expected one candidate")
    r=eligible[0];cut=datetime.fromisoformat(r["cut"])
    p=output["payload"]
    if datetime.fromisoformat(p["received_at"])!=cut:return dict(base,status="receipt_not_at_cut")
    rows=observer_m1_review(output,prefix_rows=prefix_rows,htf_history=htf_history)
    row=next(x for x in rows if x["record_id"]==r["record_id"])
    ladder=row["objective_ladders"][POLICY["trigger"]];side=ladder["side"]
    final=next(x for x in ladder["levels"] if x["level_id"]==r["final_level_id"])
    close=prefix_rows[-1]["close_ticks"]
    inv=from_observer(output=output,prefix_rows=prefix_rows,record_id=r["record_id"],htf_history=htf_history)
    ref=next(x for x in inv["references"] if x["kind"]=="first_strict_close_observed_at_bar_extreme")
    stop=ref["price_ticks"]-side*SPEC["buffer_ticks"];target=close+side*final["distance_ticks"]
    # Reject an unusable structural bracket before passing it to the binding helper.
    if stop<=0 or side*(close-stop)<=0:return dict(base,status="invalid_structural_stop")
    binding=bind_stop(inv,reference_id=ref["reference_id"],buffer_ticks=SPEC["buffer_ticks"],entry_ticks=close,stop_ticks=stop)
    mid=intermediate_level(ladder,final) if management!="fixed" else None
    result=_plan_and_replay(cut=cut,side=side,close_ticks=close,stop_ticks=stop,target_ticks=target,terms=terms,bars=bars,
        auto_be_ticks=close+side*mid["distance_ticks"] if mid is not None else None,partial_be=management=="partial_be")
    if management!="fixed":
        result["intermediate_level_id"]=mid["level_id"] if mid is not None else None
        if mid is None:result["automatic_be_review"]=dict(status="no_intermediate_level",source_rule_confirmed=False)
    if "plan" in result and result["plan"]["contracts"]>0:
        eq,pct,fee,slip=terms
        schedule=review_source_schedule(cut)
        session="NY_AM" if schedule["source_window"]=="ny_am_0930_1100" else "ASIA_PM"
        ctx=dict(account_scope="offline_hypothesis",instrument="MNQ",feed_id=prefix_rows[0]["feed_id"],
            day=cut.astimezone(NY).date(),session=session,as_of=cut,model="M1",opportunity_id=r["record_id"],trigger_seconds=60)
        _,h=context_identity(ctx)
        packet=dict(context=ctx,ledger_inputs=dict(day=ctx["day"],session=session,as_of=cut,events=[],coverage=[]))
        # Exact half of whole-cent round-trip fee, represented in thousandths.
        half_mills=int(fee*500)
        half_fee=f"{half_mills//1000}.{half_mills%1000:03d}"
        plan=dict(context_sha256=h,known_at=cut,equity_usd=equity_usd,risk_percent=risk_percent,side=side,
            entry_reference=close/4,initial_stop=stop/4,contracts=result["plan"]["contracts"],
            entry_fee_per_contract=half_fee,exit_fee_per_contract=half_fee,
            entry_slippage_ticks=slip,exit_slippage_ticks=slip,evidence_ref="offline_hypothesis:"+spec_hash)
        review=review_observer_m1_risk(output=output,prefix_rows=prefix_rows,record_id=r["record_id"],
            context_packet=packet,plan=plan)["declared_risk_review"]
        if not review["planned_risk_within_cap"] or review["planned_total_risk_usd_exact"]!=result["plan"]["planned_total_risk_usd_exact"]:
            raise ValueError("Risk arithmetic differs from existing review")
        result["declared_risk_review"]=review
    return dict(base,**{k:v for k,v in result.items() if k not in FLAGS},structural_stop=binding,
        target_level_id=final["level_id"],record_id=r["record_id"])
