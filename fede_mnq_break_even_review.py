"""Exact hypothetical residual and whole-trade break-even comparators; no stop rule."""
from fractions import Fraction
from math import ceil
from fede_mnq_position_economics import project


def review(**inputs):
    reported = project(**inputs)
    n = inputs['remaining_contracts']
    result = dict(format='fede_mnq_break_even_review/v1', reported_projection=reported,
                  residual=None, whole_trade=None, source_be_rule_confirmed=False,
                  stop_amendment_authorized=False, execution_authorized=False,
                  realized_profit_releases_budget=False, broker_protection_authenticated=False)
    if not n:
        return result
    side, entry, slip = (inputs[k] for k in ('side', 'entry_ticks', 'exit_slippage_ticks'))
    cost = inputs['unallocated_entry_fee'] + n*inputs['exit_fee_per_contract']
    for key, credit in (('residual', Fraction(0)), ('whole_trade', inputs['closed_net'])):
        exact = Fraction(slip) + 2*(cost-credit)/n
        offset = ceil(exact)
        # Both hypothetical stop and modeled fill must remain positive.
        feasible = max(offset, 1+slip-entry) if side == 1 else offset
        stop = entry + side*feasible
        valid = stop > 0 and stop-side*slip > 0
        row = dict(exact_directional_offset_ticks=str(exact), rounded_directional_offset_ticks=offset,
                   comparator_stop_ticks=stop if valid else None,
                   comparator_directional_offset_ticks=feasible if valid else None,
                   modeled_net_usd_exact=None, exact_zero=None,
                   status='hypothetical_nonnegative_comparator' if valid else 'no_positive_price_comparator')
        if valid:
            p = project(**dict(inputs, reported_stop_ticks=stop))
            value = Fraction(p['residual_net_at_stop_usd_exact' if key == 'residual' else 'combined_net_at_stop_usd_exact'])
            row.update(modeled_net_usd_exact=str(value), exact_zero=value == 0)
        result[key] = row
    return result
