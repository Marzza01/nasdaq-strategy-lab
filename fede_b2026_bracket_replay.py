"""Offline MNQ bracket replay research scaffold; not the Fede strategy.

No market-data retrieval, broker, or order routing. Numerical bracket execution
is tested on synthetic paths. Manual BE is an explicit scenario, never inferred.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import isfinite
from pathlib import Path
import json
from fede_2026_rules import NEW_YORK, WINDOWS, strategy_window
from fede_2026_source_schedule import SOURCE_WINDOWS, review_source_schedule
from fede_b2026_review_validation import (
    DEFAULT_INPUT, TEMPLATE, read_rows, validate_rows, json_report,
)

TICK = 0.25
USD_PER_TICK = 0.50  # MNQ, per contract
MINUTE = timedelta(minutes=1)


def ticks(value: float) -> int:
    if isinstance(value, bool) or not isfinite(value) or value <= 0:
        raise ValueError("price must be finite and positive")
    n = round(value / TICK)
    if abs(n * TICK - value) > 1e-8:
        raise ValueError("off-tick price")
    return n


@dataclass(frozen=True)
class Bar:
    start: datetime  # bar-start timestamp
    open: float
    high: float
    low: float
    close: float


@dataclass(frozen=True)
class Bracket:
    available_at: datetime  # completed IFVG; earliest next-bar opening
    side: int
    stop: float
    target: float
    slippage_ticks_per_side: int
    commission_round_trip_usd: float
    # Optional manually evidenced scenario. Trigger is checked at the named
    # minute bar; if reached, the BE stop becomes active on the next bar.
    break_even_trigger_at: datetime | None = None
    break_even_trigger_price: float | None = None
    # Optional explicitly adjudicated boundary fill reference before slippage.
    entry_reference_price: float | None = None
    # Position multiplier; one MNQ contract by default for isolated tests.
    contracts: int = 1


def _exit_result(
    *,
    t: datetime,
    ts: datetime,
    raw_exit: int,
    entry: int,
    side: int,
    slip: int,
    fee: float,
    reason: str,
    ambiguous: bool,
    be_active: bool,
    be_activated_at: datetime | None,
    be_trigger_touched: bool,
    entry_reference: int,
    contracts: int,
) -> dict:
    exit_ticks = raw_exit - side * slip
    if exit_ticks <= 0:
        raise ValueError("simulated exit price nonpositive")
    gross_per_contract = (exit_ticks - entry) * side * USD_PER_TICK
    commission_total = fee * contracts
    return {
        "status": "simulated_bracket_scenario_only",
        "entry_bar_start": t.isoformat(),
        "entry_reference_price": entry_reference * TICK,
        "entry_price": entry * TICK,
        "contracts": contracts,
        "exit_bar_start": ts.isoformat(),
        "exit_bar_end": (ts + MINUTE).isoformat(),
        "exit_price": exit_ticks * TICK,
        "reason": reason,
        "ambiguous_stop_target": ambiguous,
        "break_even_activated": be_active,
        "break_even_activation_at": be_activated_at.isoformat() if be_activated_at else None,
        "break_even_trigger_touched_on_exit_bar": be_trigger_touched,
        "gross_after_slippage_usd": round(gross_per_contract * contracts, 2),
        "gross_per_contract_after_slippage_usd": round(gross_per_contract, 2),
        "commission_per_contract_usd": round(fee, 2),
        "commission_round_trip_usd": round(commission_total, 2),
        "net_usd": round(gross_per_contract * contracts - commission_total, 2),
        "fill_model": "minute_OHLC_conservative_assumption",
    }


def replay_bracket(plan: Bracket, bars: list[Bar], *, clock_policy="legacy_research", auto_be_price=None, partial_contracts=0, exit_slippage_ticks=None) -> dict:
    """Replay a fixed bracket or a separately evidenced manual BE scenario.

    Entry uses entry_reference_price when supplied, otherwise the first bar open,
    then applies adverse entry slippage. Gross P&L and commission scale by contracts.
    Gap-through stop: opening price (worse than stop), then adverse slip.
    Gap-through target: target, no favorable opening improvement.
    If stop and target are touched within one minute: stop first.
    If a manual BE trigger is touched, it is confirmed only at that bar's
    close; the entry-price stop activates on the next minute bar. This avoids
    inventing an intrabar path or same-bar stop movement.
    At window end: last bar close, then adverse slip.

    clock_policy explicitly selects legacy research or source_2026_research.
    Neither mode certifies an eligible source opportunity.

    These are OHLC simulation assumptions, not observed order fills or
    universal source rules from Fede.
    """
    t = plan.available_at
    if t.tzinfo is None or t.second or t.microsecond:
        raise ValueError("availability must be timezone-aware and minute aligned")
    if clock_policy == "legacy_research":
        classify = strategy_window
        windows = WINDOWS
    elif clock_policy == "source_2026_research":
        def classify(ts):
            r=review_source_schedule(ts)
            return r["source_window"] if r["phase"]=="operating_window" else None
        windows = SOURCE_WINDOWS
    else:
        raise ValueError("Unknown research clock policy")
    window = classify(t)
    if window is None:
        raise ValueError("availability outside strategy window")
    if type(plan.side) is not int or plan.side not in (-1, 1):
        raise ValueError("invalid side")
    slip = plan.slippage_ticks_per_side
    if type(slip) is not int or slip < 0:
        raise ValueError("slippage must be nonnegative integer ticks")
    exit_slip = slip if exit_slippage_ticks is None else exit_slippage_ticks
    if type(exit_slip) is not int or exit_slip < 0:
        raise ValueError("exit slippage must be nonnegative integer ticks")
    if exit_slippage_ticks is not None and clock_policy!="source_2026_research":
        raise ValueError("Separate exit slippage requires source-2026 research mode")
    if type(plan.contracts) is not int or plan.contracts < 1:
        raise ValueError("contracts must be a positive integer")
    fee = plan.commission_round_trip_usd
    if isinstance(fee, bool) or not isfinite(fee) or fee < 0:
        raise ValueError("invalid commission")
    stop, target = ticks(plan.stop), ticks(plan.target)
    be_at, be_price = plan.break_even_trigger_at, plan.break_even_trigger_price
    if (be_at is None) != (be_price is None):
        raise ValueError("manual break-even requires both trigger timestamp and price")
    if type(partial_contracts) is not int or not 0<=partial_contracts<plan.contracts:
        raise ValueError("Partial requires positive remaining whole contracts")
    auto_be=auto_be_price is not None
    if partial_contracts and not auto_be:raise ValueError("Partial requires automatic intermediate management")
    if auto_be and (be_at is not None or clock_policy!="source_2026_research"):
        raise ValueError("Automatic BE requires separate source-2026 research mode")
    be_trigger = ticks(auto_be_price) if auto_be else ticks(be_price) if be_price is not None else None
    if be_at is not None:
        if be_at.tzinfo is None or be_at.second or be_at.microsecond:
            raise ValueError("break-even trigger must be timezone-aware and minute aligned")
        if be_at <= t or classify(be_at) != window:
            raise ValueError("break-even trigger must be after entry in the same window")
    local = t.astimezone(NEW_YORK)
    end = datetime.combine(local.date(), windows[window][1], tzinfo=NEW_YORK)
    if not bars:
        raise ValueError("missing bars")
    expected = t
    normalized = []
    for bar in bars:
        if bar.start.tzinfo is None or bar.start != expected or bar.start >= end:
            raise ValueError("bars must be contiguous from availability within window")
        o, h, l, c = (ticks(x) for x in (bar.open, bar.high, bar.low, bar.close))
        if not l <= min(o, c) <= max(o, c) <= h:
            raise ValueError("invalid OHLC")
        normalized.append((bar.start, o, h, l, c))
        expected += MINUTE
    if expected != end:
        raise ValueError("incomplete path to window end")
    if be_at is not None and be_at not in {item[0] for item in normalized}:
        raise ValueError("break-even trigger timestamp is not present in the replay path")

    side = plan.side
    opening = normalized[0][1]
    entry_reference = (
        opening if plan.entry_reference_price is None
        else ticks(plan.entry_reference_price)
    )
    entry = entry_reference + side * slip
    if entry <= 0 or not (
        (entry_reference - stop) * side > 0
        and (target - entry_reference) * side > 0
        and (entry - stop) * side > 0
        and (target - entry) * side > 0
    ):
        status = (
            "not_filled_invalid_bracket_at_open"
            if plan.entry_reference_price is None
            else "not_filled_invalid_bracket_at_entry_reference"
        )
        result = {"status": status}
        if clock_policy == "source_2026_research":
            result.update(clock_policy=clock_policy,source_window=window,execution_authorized=False,source_fidelity_certified=False,backtest_trade=False)
        return result

    if be_trigger is not None and not (
        (be_trigger - entry) * side > 0 and (target - be_trigger) * side > 0
    ):
        raise ValueError("break-even trigger must lie between actual entry and target")

    be_active = False
    be_activated_at: datetime | None = None
    partial=None
    for ts, o, h, l, c in normalized:
        active_stop = entry if be_active else stop
        adverse = l if side == 1 else h
        favorable = h if side == 1 else l
        trigger_touched = (
            be_trigger is not None and not be_active and (auto_be or ts == be_at)
            and (favorable - be_trigger) * side >= 0
        )
        if (o - active_stop) * side <= 0:
            raw, reason, ambiguous = o, ("break_even_gap" if be_active else "stop_gap"), False
        elif (o - target) * side >= 0:
            raw, reason, ambiguous = target, "target_gap", False
        elif (adverse - active_stop) * side <= 0:
            raw, reason = active_stop, ("break_even_stop" if be_active else "stop")
            ambiguous = (favorable - target) * side >= 0
        elif (favorable - target) * side >= 0:
            raw, reason, ambiguous = target, "target", False
        elif ts + MINUTE == end:
            raw, reason, ambiguous = c, "window_close", False
        else:
            if trigger_touched:
                if partial_contracts and partial is None:
                    partial=dict(bar_start=ts.isoformat(),price_ticks=be_trigger-side*exit_slip,contracts=partial_contracts)
                be_active = True
                be_activated_at = ts + MINUTE
            continue

        # Stop-first ambiguity overrides any partial on this bar. A target
        # reached without stop, or session close after touch, permits both exits.
        if partial_contracts and partial is None and trigger_touched and reason in ("target","target_gap","window_close"):
            partial=dict(bar_start=ts.isoformat(),price_ticks=be_trigger-side*exit_slip,contracts=partial_contracts)
        result = _exit_result(
            t=t, ts=ts, raw_exit=raw, entry=entry, side=side, slip=exit_slip,
            fee=fee, reason=reason, ambiguous=ambiguous, be_active=be_active,
            be_activated_at=be_activated_at,
            be_trigger_touched=trigger_touched,
            entry_reference=entry_reference,
            contracts=plan.contracts-(partial_contracts if partial is not None else 0),
        )
        if partial_contracts:
            from fractions import Fraction
            final_n=result["contracts"];final_ticks=ticks(result["exit_price"])
            fills=[]
            if partial is not None:
                if partial["price_ticks"]<=0:raise ValueError("Nonpositive partial price")
                fills.append(dict(partial,reason="intermediate_partial"))
            fills.append(dict(bar_start=ts.isoformat(),price_ticks=final_ticks,contracts=final_n,reason=reason))
            gross=sum(Fraction((f["price_ticks"]-entry)*side*f["contracts"],2) for f in fills)
            fees=Fraction(str(fee))*plan.contracts
            result.update(contracts=plan.contracts,final_exit_contracts=final_n,exit_fills=fills,
                partial_contracts_planned=partial_contracts,partial_contracts_filled=partial_contracts if partial is not None else 0,
                gross_after_slippage_usd=round(float(gross),2),gross_per_contract_after_slippage_usd=round(float(gross/plan.contracts),2),
                commission_round_trip_usd=round(float(fees),2),net_usd=round(float(gross-fees),2),
                net_usd_exact=str(gross-fees),remaining_contracts=0,
                exit_price_is_final_leg=True,partial_hypothesis=True)
        if exit_slippage_ticks is not None:
            result.update(entry_slippage_ticks=slip,exit_slippage_ticks=exit_slip,
                slippage_is_declared_hypothesis=True)
        if auto_be:
            result.update(automatic_be_hypothesis=True,automatic_be_trigger_price=auto_be_price,
                break_even_net_zero_guaranteed=False)
        if clock_policy == "source_2026_research":
            result.update(clock_policy=clock_policy,source_window=window,
                execution_authorized=False,source_fidelity_certified=False,backtest_trade=False)
        return result
    raise AssertionError("unreachable")


def readiness(review_path: Path = DEFAULT_INPUT, template_path: Path = TEMPLATE) -> dict:
    template, headers = read_rows(template_path)
    if not review_path.is_file():
        return {"status": "blocked_missing_review", "expected_cases": len(template),
                "historical_replay_executed": False}
    rows, actual_headers = read_rows(review_path)
    if set(headers) - set(actual_headers):
        return {"status": "blocked_missing_review_columns", "historical_replay_executed": False}
    report = validate_rows(rows, template)
    return {
        "status": "blocked_missing_numeric_execution_spec" if report["backtest_gate"] == "pass"
                  else "blocked_review_gate",
        "review": json_report(report),
        "missing_execution_fields": [
            "numeric stop and target prices with pre-entry evidence",
            "explicit entry timing and fill convention",
            "verified break-even rule or explicit no-BE research scenario",
            "risk budget and contract sizing", "commission and slippage assumptions",
        ],
        "historical_replay_executed": False,
    }


if __name__ == "__main__":
    print(json.dumps(readiness(), indent=2))
