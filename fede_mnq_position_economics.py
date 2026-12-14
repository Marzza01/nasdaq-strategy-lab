"""Exact MNQ economics for a supplied single-entry position, not a stop rule."""
from fractions import Fraction


def project(*, side, entry_ticks, remaining_contracts, closed_net,
            unallocated_entry_fee, reported_stop_ticks, exit_fee_per_contract,
            exit_slippage_ticks):
    """Project a hypothetical residual exit at a reported stop with declared costs.

    Actual closed P&L is separate from modeled residual P&L. No gap, broker
    protection, cash reservation, stop selection or execution is inferred.
    """
    if type(side) is not int or side not in (-1, 1):
        raise ValueError("Invalid side")
    if type(entry_ticks) is not int or entry_ticks <= 0:
        raise ValueError("Positive entry ticks required")
    if type(remaining_contracts) is not int or remaining_contracts < 0:
        raise ValueError("Nonnegative remaining quantity required")
    if any(type(v) is not Fraction for v in (closed_net, unallocated_entry_fee, exit_fee_per_contract)):
        raise ValueError("Exact monetary inputs required")
    if min(unallocated_entry_fee, exit_fee_per_contract) < 0:
        raise ValueError("Negative fee")
    if type(exit_slippage_ticks) is not int or exit_slippage_ticks < 0:
        raise ValueError("Nonnegative integer slippage required")
    n = remaining_contracts
    if n:
        if type(reported_stop_ticks) is not int or reported_stop_ticks <= 0:
            raise ValueError("Positive reported stop required for open position")
    elif reported_stop_ticks is not None or unallocated_entry_fee:
        raise ValueError("Flat position cannot have residual stop or entry fee")
    result = dict(format="fede_mnq_residual_economics/v1",
                  remaining_contracts=n, closed_net_usd_exact=str(closed_net),
                  unallocated_entry_fee_usd_exact=str(unallocated_entry_fee),
                  modeled_residual_exit_fee_usd_exact=str(exit_fee_per_contract * n),
                  modeled_residual_slippage_usd_exact=str(Fraction(exit_slippage_ticks*n, 2)),
                  reported_stop_ticks=reported_stop_ticks,
                  modeled_stop_fill_ticks=None, residual_net_at_stop_usd_exact=None,
                  combined_net_at_stop_usd_exact=None,
                  projection_status="flat_no_residual_projection",
                  broker_protection_authenticated=False, gap_or_fill_guarantee=False,
                  stop_amendment_authorized=False, execution_authorized=False,
                  source_stop_rule_confirmed=False)
    if n:
        modeled_fill = reported_stop_ticks - side*exit_slippage_ticks
        if modeled_fill <= 0:
            result["projection_status"] = "nonpositive_modeled_fill_unavailable"
        else:
            residual = (side*(modeled_fill-entry_ticks)*Fraction(n, 2)
                        - unallocated_entry_fee - exit_fee_per_contract*n)
            result.update(modeled_stop_fill_ticks=modeled_fill,
                          residual_net_at_stop_usd_exact=str(residual),
                          combined_net_at_stop_usd_exact=str(closed_net+residual),
                          projection_status="hypothetical_reported_stop_only")
    return result
