"""Independent target-only audit; no gaps, BE activations or partial fills certified."""
from fractions import Fraction
from fede_m1_offline_cohort import ticks,MIN
from fede_m1_opening_risk_audit import compact

def audit(r,bars,terms):
    """Independently recompute declared risk and first target for a frozen target-only case."""
    a=compact(r);p=r["plan"];side=p["side"];n=p["contracts"]
    fee=Fraction(terms["commission_round_trip_usd"]);slip=terms["slippage_ticks_per_side"]
    cap=Fraction(terms["equity_usd"])*Fraction(terms["risk_percent"])/100
    stop=p["stop_ticks"];target=p["target_ticks"];close=p["decision_close_ticks"]
    unit=Fraction(side*(close-stop)+2*slip,2)+fee
    if side not in (-1,1) or min(side*(close-stop),side*(target-close))<=0:
        raise ValueError("Invalid bracket")
    if (Fraction(p["budget_usd_exact"]),Fraction(p["planned_risk_per_contract_usd_exact"]),n)!=(cap,unit,cap//unit):
        raise ValueError("Independent risk mismatch")
    a.update(direction="long" if side==1 else "short",risk_cap_usd=float(cap),unit_risk_usd=float(unit),
        planned_risk_usd=float(n*unit),minimum_contract_budget_shortfall_usd=float(max(unit-cap,0)),
        structural_reward_risk_ratio=float(Fraction(side*(target-close),side*(close-stop))),
        arithmetic_exact=True)
    if r["status"]!="offline_bracket_scenario":raise ValueError("Unexpected risk-audit scenario")
    s=r["scenario"]
    if s["reason"]!="target" or s["break_even_activated"] or s.get("partial_contracts_filled",0):
        raise ValueError("Expected original unmanaged target path")
    if not bars or n<1:raise ValueError("Missing path or invalid size")
    for k,t in (("equity_usd_exact","equity_usd"),("risk_percent_exact","risk_percent"),("commission_round_trip_usd_exact","commission_round_trip_usd")):
        if Fraction(p[k])!=Fraction(terms[t]):raise ValueError("Terms mismatch")
    if p["slippage_ticks_per_side"]!=slip:raise ValueError("Slippage mismatch")
    opening=ticks(bars[0].open)
    entry=opening+side*slip
    if any(min(side*(x-stop),side*(target-x))<=0 for x in (opening,entry)):raise ValueError("Invalid opening bracket")
    opening_risk=(Fraction(side*(entry-stop)+slip,2)+fee)*n
    if not 0<opening_risk<=cap or Fraction(r["opening_implied_risk_usd_exact"])!=opening_risk or entry!=ticks(s["entry_price"]):
        raise ValueError("Opening risk mismatch")
    if s["entry_bar_start"]!=bars[0].start.isoformat():raise ValueError("Opening time mismatch")
    prior_fav=prior_adv=0;hit=None
    mid=r.get("automatic_be_review",{})
    active_mid=mid.get("intermediate_ticks") if mid.get("status")=="enabled" else None
    partial=r.get("partial_review",{}).get("planned_contracts",0)
    if type(partial) is not int or not 0<=partial<n or (partial and active_mid is None):raise ValueError("Invalid partial plan")
    if active_mid is not None and not 0<side*(active_mid-entry)<side*(target-entry):raise ValueError("Invalid intermediate")
    for i,b in enumerate(bars):
        if b.start!=bars[0].start+i*MIN:raise ValueError("Noncontiguous audit path")
        op,hi,lo=(ticks(getattr(b,k)) for k in ("open","high","low"))
        adverse=lo if side==1 else hi;fav=hi if side==1 else lo
        if not lo<=op<=hi:raise ValueError("Invalid bar geometry")
        if side*(op-stop)<=0 or side*(op-target)>=0:raise ValueError("Gap outside target-only scope")
        if side*(adverse-stop)<=0:raise ValueError("Stop precedes target")
        if side*(fav-target)>=0:
            if partial:raise ValueError("Target with planned partial outside audit scope")
            hit=(b,target,"target",False)
        if hit:break
        if active_mid is not None and side*(fav-active_mid)>=0:raise ValueError("Earlier BE activation omitted")
        prior_fav=max(prior_fav,side*(fav-entry));prior_adv=max(prior_adv,side*(entry-adverse))
    if hit is None:raise ValueError("Target not observed")
    b,raw,reason,ambiguous=hit
    ex=raw-side*slip;gross=Fraction(side*(ex-entry)*n,2);net=gross-fee*n
    if (b.start.isoformat(),(b.start+MIN).isoformat(),reason,ambiguous,ex)!=(s["exit_bar_start"],s["exit_bar_end"],s["reason"],s["ambiguous_stop_target"],ticks(s["exit_price"])):
        raise ValueError("Target path mismatch")
    if (gross,fee*n,net)!=(Fraction(str(s["gross_after_slippage_usd"])),Fraction(str(s["commission_round_trip_usd"])),Fraction(str(s["net_usd"]))):
        raise ValueError("Net arithmetic mismatch")
    raw_gross=Fraction(side*(raw-opening)*n,2)
    slip_cost=Fraction(2*slip*n,2)
    if raw_gross-slip_cost!=gross:raise ValueError("Slippage reconciliation mismatch")
    return dict(a,opening_risk_usd=float(opening_risk),minutes_to_exit_inclusive=i+1,
        plan=p,opening_ticks=opening,entry_ticks=entry,exit_ticks=ex,raw_exit_ticks=raw,
        raw_gross_usd_exact=str(raw_gross),slippage_cost_usd_exact=str(slip_cost),
        structural_rr_exact=str(Fraction(side*(target-close),side*(close-stop))),
        automatic_be_review=r.get("automatic_be_review"),partial_review=r.get("partial_review"),
        entry_bar_start=s["entry_bar_start"],exit_bar_start=s["exit_bar_start"],
        structural_stop=r.get("structural_stop"),target_level_id=r.get("target_level_id"),
        prior_completed_bars_favorable_ticks=prior_fav,prior_completed_bars_adverse_ticks=prior_adv,
        exit_bar_stop_also_touched=False,target_path_verified=True,
        exit_bar_intrabar_order_known=False,actual_execution_verified=False)

