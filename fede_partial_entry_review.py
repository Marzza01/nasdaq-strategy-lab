"""Supplied partial fills for one MNQ order; FIFO accounting, not a source policy."""
from fractions import Fraction
from fede_day17_19_execution_review import fill,ticks,fee,quantity
from fede_2026_opportunity_ledger_review import clock,ident
from fede_b2026_execution_spec import exact_number
from fede_2026_bound_context_review import digest

def review(*,as_of,side,order,events,risk):
    cut=clock(as_of)
    if type(side) is not int or side not in (-1,1):raise ValueError("Invalid side")
    if set(order)!={"type","requested_at","limit_price","contracts","evidence_ref"}:raise ValueError("Order shape")
    req=clock(order["requested_at"]);ident(order["evidence_ref"])
    n=quantity(order["contracts"])
    if req>cut:raise ValueError("Future order")
    if order["type"]=="market" and order["limit_price"] is None:limit=None
    elif order["type"]=="limit" and order["limit_price"] is not None:limit=ticks(order["limit_price"])
    else:raise ValueError("Order type or limit")
    if set(risk)!={"initial_stop","budget_usd","estimated_exit_fee_per_contract","estimated_exit_slippage_ticks","known_at","evidence_ref"}:raise ValueError("Risk shape")
    known=clock(risk["known_at"]);ident(risk["evidence_ref"])
    if known>req:raise ValueError("Risk plan after order request")
    stop=ticks(risk["initial_stop"]);cap=exact_number(risk["budget_usd"],"declared budget")
    ef=fee(risk["estimated_exit_fee_per_contract"]);slip=risk["estimated_exit_slippage_ticks"]
    if cap<=0 or type(slip) is not int or slip<0:raise ValueError("Risk budget or slippage")
    if not isinstance(events,list):raise ValueError("Event list required")
    lots=[];seen=set();previous=req;entered=closed=0;gross=paid=allocated=exitfees=Fraction(0)
    cumulative=peak=Fraction(0);rows=[];flat_after_entry=False
    def exposure():
        return sum((Fraction(side*(l["ticks"]-stop)+slip,2)*l["remaining"]+ef*l["remaining"]+l["fee_per_contract"]*l["remaining"] for l in lots),Fraction(0))
    for event in events:
        if set(event)!={"fill_id","kind","fill"}:raise ValueError("Event shape")
        fid=ident(event["fill_id"])
        if fid in seen:raise ValueError("Duplicate fill ID")
        seen.add(fid)
        at,k,px,num,commission=fill(event["fill"],cut);at,k=clock(at),clock(k)
        if at<=previous:raise ValueError("Ambiguous or reversed fill chronology")
        previous=at;kind=event["kind"];paid+=commission
        if kind=="entry":
            if flat_after_entry or entered+num>n:raise ValueError("Reentry or excess entry quantity")
            if limit is not None and side*(px-limit)>0:raise ValueError("Limit violation")
            distance=side*(px-stop)
            if distance<=0:raise ValueError("Initial stop not adverse to supplied entry")
            entered+=num;lots.append(dict(fill_id=fid,ticks=px,remaining=num,fee_per_contract=commission/num))
            cumulative+=Fraction(distance+slip,2)*num+ef*num+commission
        elif kind=="exit":
            if num>entered-closed:raise ValueError("Excess exit quantity")
            remaining=num
            for lot in lots:
                take=min(remaining,lot["remaining"])
                gross+=Fraction(side*(px-lot["ticks"])*take,2)
                allocated+=lot["fee_per_contract"]*take
                lot["remaining"]-=take;remaining-=take
                if not remaining:break
            closed+=num;exitfees+=commission
            if entered==closed:flat_after_entry=True
        else:raise ValueError("Unknown event kind")
        open_risk=exposure();peak=max(peak,open_risk)
        rows.append(dict(fill_id=fid,kind=kind,at=at.isoformat(),known_at=k.isoformat(),evidence_ref=ident(event["fill"]["evidence_ref"]),
            price_ticks=px,contracts=num,commission_usd_exact=str(commission),entered=entered,closed=closed,remaining=entered-closed,
            open_initial_stop_cost_scenario_usd_exact=str(open_risk),cumulative_entry_risk_usd_exact=str(cumulative),
            closed_net_usd_exact=str(gross-allocated-exitfees)))
    remain=entered-closed
    unallocated=sum((l["fee_per_contract"]*l["remaining"] for l in lots),Fraction(0))
    assert paid==allocated+exitfees+unallocated
    result=dict(as_of=cut.isoformat(),instrument="MNQ",side=side,order_contracts=n,entry_contracts=entered,
        unfilled_order_quantity=n-entered,order_remainder_status="unresolved" if entered<n else "fully_filled_supplied",
        closed_contracts=closed,remaining_contracts=remain,closed_gross_usd_exact=str(gross),
        paid_fees_usd_exact=str(paid),closed_allocated_fees_usd_exact=str(allocated+exitfees),
        unallocated_entry_fees_usd_exact=str(unallocated),closed_net_usd_exact=str(gross-allocated-exitfees),
        risk_budget_usd_exact=str(cap),initial_stop_ticks=stop,
        cumulative_entry_risk_usd_exact=str(cumulative),peak_open_initial_stop_cost_scenario_usd_exact=str(peak),
        open_initial_stop_cost_scenario_usd_exact=str(exposure()),
        cumulative_entry_risk_within_declared_budget=cumulative<=cap,peak_open_risk_within_declared_budget=peak<=cap,
        entry_slot_consumed_from_supplied_fill=entered>0,slot_released_by_exit=False,
        accounting="FIFO_engineering_convention",risk_is_fixed_initial_stop_scenario_not_actual_maximum=True,
        realized_profits_not_credited_to_risk_budget=True,order_cancellation_inferred=False,
        source_partial_entry_policy_confirmed=False,broker_fills_authenticated=False,
        unrealized_pnl_computed=False,execution_authorized=False,backtest_trades=0,events=rows)
    return dict(payload=result,payload_sha256=digest(result))
