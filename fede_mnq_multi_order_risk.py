"""Retrospective gross initial-stop exposure of distinct supplied MNQ orders."""
from collections import defaultdict
from datetime import datetime
from fractions import Fraction as F
from fede_partial_entry_review import review as account
from fede_2026_opportunity_ledger_review import clock, ident
from fede_2026_bound_context_review import digest


def review(*, as_of, account_scope, orders):
    cut = clock(as_of)
    scope = ident(account_scope)
    if not isinstance(orders, list) or not orders:
        raise ValueError("Explicit nonempty order list required")
    trades, order_ids, fills = set(), set(), set()
    summaries, groups = [], defaultdict(list)
    for q in orders:
        if not isinstance(q, dict) or set(q) != {"trade_id", "order_id", "side", "order", "events", "risk"}:
            raise ValueError("Exact independent order fields required")
        tid, oid = ident(q["trade_id"]), ident(q["order_id"])
        if tid in trades or oid in order_ids:
            raise ValueError("Duplicate trade or order identity")
        trades.add(tid); order_ids.add(oid)
        r = account(as_of=cut, **{k:q[k] for k in ("side", "order", "events", "risk")})
        p = r["payload"]
        previous = F(0)
        for e in p["events"]:
            fid = e["fill_id"]
            if fid in fills:
                raise ValueError("Duplicate fill identity across orders")
            fills.add(fid)
            current = F(e["open_initial_stop_cost_scenario_usd_exact"])
            groups[clock(datetime.fromisoformat(e["at"]))].append(dict(order_id=oid, fill_id=fid,
                known_at=e["known_at"], delta_usd_exact=str(current-previous)))
            previous = current
        summaries.append(dict(trade_id=tid, order_id=oid, side=p["side"], accounting_sha256=r["payload_sha256"],
            remaining_contracts=p["remaining_contracts"], unfilled_order_quantity=p["unfilled_order_quantity"],
            open_initial_stop_risk_usd_exact=p["open_initial_stop_cost_scenario_usd_exact"],
            cumulative_entry_risk_usd_exact=p["cumulative_entry_risk_usd_exact"],
            peak_order_risk_usd_exact=p["peak_open_initial_stop_cost_scenario_usd_exact"],
            order_budget_usd_exact=p["risk_budget_usd_exact"],
            cumulative_within_order_budget=p["cumulative_entry_risk_within_declared_budget"],
            peak_within_order_budget=p["peak_open_risk_within_declared_budget"]))
    open_risk = low_peak = high_peak = F(0)
    timeline = []
    for at, events in sorted(groups.items()):
        events.sort(key=lambda e:(e["order_id"], e["fill_id"]))
        ds = [F(e["delta_usd_exact"]) for e in events]
        after = open_risk + sum(ds, F(0))
        # Within one timestamp, each order has at most one fill. Exits first
        # minimize the peak; entries first maximize it. Neither is inferred.
        low = max(open_risk, after)
        high = open_risk + sum((d for d in ds if d > 0), F(0))
        low_peak, high_peak = max(low_peak, low), max(high_peak, high)
        timeline.append(dict(at=at.isoformat(), events=events, before_usd_exact=str(open_risk),
            after_usd_exact=str(after), group_peak_lower_usd_exact=str(low),
            group_peak_upper_usd_exact=str(high), same_clock_order_unresolved=len(events)>1))
        open_risk = after
    summaries.sort(key=lambda r:r["order_id"])
    if open_risk != sum((F(r["open_initial_stop_risk_usd_exact"]) for r in summaries), F(0)):
        raise ValueError("Aggregate exposure reconciliation failed")
    body = dict(format="fede_mnq_multi_order_risk/v1", as_of=cut.isoformat(), account_scope=scope,
        orders=summaries, timeline=timeline, supplied_order_count=len(summaries),
        open_gross_risk_usd_exact=str(open_risk), peak_gross_risk_lower_usd_exact=str(low_peak),
        peak_gross_risk_upper_usd_exact=str(high_peak), peak_gross_risk_exact=low_peak==high_peak,
        cumulative_entry_risk_usd_exact=str(sum((F(r["cumulative_entry_risk_usd_exact"]) for r in summaries), F(0))),
        sum_of_individual_peaks_usd_exact=str(sum((F(r["peak_order_risk_usd_exact"]) for r in summaries), F(0))),
        unfilled_order_quantity=sum(r["unfilled_order_quantity"] for r in summaries),
        retrospective_event_time_not_knowledge_time=True, account_scope_authenticated=False,
        account_coverage_verified=False, pending_order_risk_included=False, offsetting_positions_netted=False,
        risk_is_fixed_initial_stop_scenario_not_actual_maximum=True, remaining_account_risk_budget_usd=None,
        source_multiple_order_policy_confirmed=False, actual_trade_count=None,
        realized_profits_credited_to_budget=False, slot_released_by_exit=False, execution_authorized=False)
    return dict(body, review_sha256=digest(body))
