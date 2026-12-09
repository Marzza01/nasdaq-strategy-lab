"""Hypothetical MNQ cost arithmetic; no stop selection or amendment."""
from fractions import Fraction
from fede_b2026_execution_spec import exact_number, price_ticks

def compare_break_even_costs(*, actual_entry_fill, side, round_trip_commission_usd,
                             exit_slippage_ticks, contracts):
    """Use an already supplied entry fill, not a pre-slippage reference.
    Report nominal exit-at-entry stop vs minimum favorable tick offset for
    zero-or-positive modeled net, under fixed fees/slippage. No gaps modeled.
    The returned price is arithmetic only, not a source-approved stop.
    """
    if type(side) is not int or side not in (-1,1):
        raise ValueError("side must be -1 or 1")
    if type(contracts) is not int or contracts<1:
        raise ValueError("contracts must be positive integer")
    if type(exit_slippage_ticks) is not int or exit_slippage_ticks<0:
        raise ValueError("exit_slippage_ticks must be nonnegative integer")
    _, entry_ticks=price_ticks(actual_entry_fill,"actual_entry_fill")
    fee=exact_number(round_trip_commission_usd,"round_trip_commission_usd")
    if fee<0:
        raise ValueError("commission cannot be negative")
    tick_value=Fraction(1,2)
    cost=fee+exit_slippage_ticks*tick_value
    offset=-(-cost//tick_value)
    nominal_fill_ticks=entry_ticks-side*exit_slippage_ticks
    theoretical_stop_ticks=entry_ticks+side*offset
    if min(nominal_fill_ticks,theoretical_stop_ticks)<=0:
        raise ValueError("nonpositive hypothetical price")
    return {
        "nominal_entry_stop_net_usd":float(-cost*contracts),
        "minimum_favorable_offset_ticks":offset,
        "theoretical_cost_covering_reference":theoretical_stop_ticks/4,
        "theoretical_net_usd":float((offset*tick_value-cost)*contracts),
        "reference_is_calculation_only":True,
        "source_stop_destination_confirmed":False,
        "stop_amendment_authorized":False,
        "execution_authorized":False,
    }
