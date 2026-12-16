"""Break-even comparators for supplied FIFO partial fills, never stop instructions."""
from fractions import Fraction as F
from math import ceil, floor
from fede_partial_entry_review import review as account
from fede_b2026_execution_spec import exact_number
from fede_2026_bound_context_review import digest


def review(*, as_of, side, order, events, risk, reported_stop_ticks):
    envelope = account(as_of=as_of, side=side, order=order, events=events, risk=risk)
    p = envelope['payload']
    lots = []
    for e in p['events']:
        if e['kind'] == 'entry':
            lots.append(dict(fill_id=e['fill_id'], price_ticks=e['price_ticks'],
                             remaining=e['contracts'], fee_per_contract=F(e['commission_usd_exact'])/e['contracts']))
        else:
            left = e['contracts']
            for lot in lots:
                take = min(left, lot['remaining'])
                lot['remaining'] -= take
                left -= take
                if not left:
                    break
            if left:
                raise ValueError('FIFO quantity reconciliation failed')
    lots = [lot for lot in lots if lot['remaining']]
    n = sum(lot['remaining'] for lot in lots)
    paid = sum((lot['remaining']*lot['fee_per_contract'] for lot in lots), F(0))
    if n != p['remaining_contracts'] or paid != F(p['unallocated_entry_fees_usd_exact']):
        raise ValueError('FIFO accounting reconciliation failed')
    if n and (type(reported_stop_ticks) is not int or reported_stop_ticks <= 0):
        raise ValueError('Positive reported stop required')
    if not n and reported_stop_ticks is not None:
        raise ValueError('No residual stop for flat position')
    fee = exact_number(risk['estimated_exit_fee_per_contract'], 'exit fee')
    slip = risk['estimated_exit_slippage_ticks']
    credit = F(p['closed_net_usd_exact'])
    basis = sum(lot['remaining']*lot['price_ticks'] for lot in lots)
    cost = paid+n*fee
    body = dict(format='fede_mnq_fifo_break_even/v1', accounting_sha256=envelope['payload_sha256'],
                accounting=p['accounting'], side=side, remaining_contracts=n,
                unfilled_order_quantity=p['unfilled_order_quantity'], closed_net_usd_exact=str(credit),
                unallocated_entry_fee_usd_exact=str(paid), weighted_entry_ticks_exact=str(F(basis,n)) if n else None,
                lots=[dict(fill_id=l['fill_id'], price_ticks=l['price_ticks'], remaining=l['remaining'],
                           fee_per_contract_usd_exact=str(l['fee_per_contract'])) for l in lots],
                reported_stop_ticks=reported_stop_ticks, reported_projection=None, residual=None, whole_trade=None,
                source_be_rule_confirmed=False, broker_protection_authenticated=False,
                realized_profit_releases_budget=False, slot_released_by_exit=False,
                stop_amendment_authorized=False, execution_authorized=False)
    def projection(stop):
        fill = stop-side*slip
        if stop <= 0 or fill <= 0:
            return None
        value = F(side*(n*fill-basis),2)-cost
        return dict(modeled_fill_ticks=fill, residual_net_usd_exact=str(value), combined_net_usd_exact=str(value+credit))
    if n:
        body['reported_projection'] = projection(reported_stop_ticks)
        for key, applied_credit in (('residual', F(0)), ('whole_trade', credit)):
            exact = F(basis,n)+side*(slip+2*(cost-applied_credit)/n)
            rounded = ceil(exact) if side == 1 else floor(exact)
            candidate = max(rounded,1+slip) if side == 1 else rounded
            projected = projection(candidate)
            value = None if projected is None else F(projected['residual_net_usd_exact' if key == 'residual' else 'combined_net_usd_exact'])
            body[key] = dict(exact_stop_ticks=str(exact), rounded_stop_ticks=rounded,
                             comparator_stop_ticks=candidate if projected is not None else None,
                             modeled_net_usd_exact=None if value is None else str(value), exact_zero=None if value is None else value == 0,
                             status='no_positive_price_comparator' if projected is None else 'hypothetical_nonnegative_comparator')
    return dict(body, review_sha256=digest(body))
