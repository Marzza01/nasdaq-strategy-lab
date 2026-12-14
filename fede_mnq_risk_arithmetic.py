"""Exact nominal MNQ risk arithmetic shared by manual review tools.

Amounts are declared estimates, not authenticated broker data or orders.
"""
from fractions import Fraction


def planned_risk(*, distance_ticks, equity, risk_percent, entry_fee,
                 exit_fee, entry_slippage_ticks, exit_slippage_ticks):
    """Return exact (budget, stop cost, slippage cost, unit risk, max quantity).

    Monetary inputs must already be parsed as Fractions by the caller.
    """
    if type(distance_ticks) is not int or distance_ticks <= 0:
        raise ValueError("Positive stop distance required")
    if any(type(x) is not Fraction for x in (equity, risk_percent, entry_fee, exit_fee)):
        raise ValueError("Exact monetary inputs required")
    if equity <= 0 or not Fraction(1, 2) <= risk_percent <= Fraction(7, 10):
        raise ValueError("Positive equity and 0.5-0.7 percent required")
    if min(entry_fee, exit_fee) < 0:
        raise ValueError("Negative fee")
    if any(type(x) is not int or x < 0 for x in (entry_slippage_ticks, exit_slippage_ticks)):
        raise ValueError("Nonnegative integer slippage required")
    budget = equity * risk_percent / 100
    stop_cost = Fraction(distance_ticks, 2)
    slippage_cost = Fraction(entry_slippage_ticks + exit_slippage_ticks, 2)
    unit = stop_cost + slippage_cost + entry_fee + exit_fee
    return budget, stop_cost, slippage_cost, unit, budget // unit


def filled_initial_risk(*, distance_ticks, contracts, paid_entry_fee,
                        exit_fee, exit_slippage_ticks):
    """Replace estimated entry costs with a supplied fill; no loss guarantee."""
    if type(distance_ticks) is not int or distance_ticks <= 0:
        raise ValueError("Positive actual stop distance required")
    if type(contracts) is not int or contracts <= 0:
        raise ValueError("Positive integer contracts required")
    if type(exit_slippage_ticks) is not int or exit_slippage_ticks < 0:
        raise ValueError("Nonnegative integer slippage required")
    if any(type(x) is not Fraction or x < 0 for x in (paid_entry_fee, exit_fee)):
        raise ValueError("Exact nonnegative fees required")
    return Fraction(distance_ticks + exit_slippage_ticks, 2) * contracts + paid_entry_fee + exit_fee * contracts
