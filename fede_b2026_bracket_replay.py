"""Offline MNQ bracket replay research scaffold; not the Fede strategy.

No market-data retrieval, broker, or order routing. The CLI checks evidence
readiness only. Numerical bracket execution is tested on synthetic paths.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import isfinite
from pathlib import Path
import json
from fede_2026_rules import NEW_YORK, WINDOWS, strategy_window
from fede_b2026_review_validation import (
    DEFAULT_INPUT, TEMPLATE, read_rows, validate_rows, json_report,
)

TICK = 0.25
USD_PER_TICK = 0.50  # MNQ, one contract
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


def replay_bracket(plan: Bracket, bars: list[Bar]) -> dict:
    """Fixed bracket only. No BE or position sizing inferred from Fede.

    Gap-through stop: opening price (worse than stop), then adverse slip.
    Gap-through target: target, no favorable opening improvement.
    If both touched within one minute: stop first. At window end: last
    bar close, then adverse slip. These are simulation assumptions, not fills.
    """
    t = plan.available_at
    if t.tzinfo is None or t.second or t.microsecond:
        raise ValueError("availability must be timezone-aware and minute aligned")
    window = strategy_window(t)
    if window is None:
        raise ValueError("availability outside strategy window")
    if type(plan.side) is not int or plan.side not in (-1, 1):
        raise ValueError("invalid side")
    slip = plan.slippage_ticks_per_side
    if type(slip) is not int or slip < 0:
        raise ValueError("slippage must be nonnegative integer ticks")
    fee = plan.commission_round_trip_usd
    if isinstance(fee, bool) or not isfinite(fee) or fee < 0:
        raise ValueError("invalid commission")
    stop, target = ticks(plan.stop), ticks(plan.target)
    local = t.astimezone(NEW_YORK)
    end = datetime.combine(local.date(), WINDOWS[window][1], tzinfo=NEW_YORK)
    if not bars:
        raise ValueError("missing bars")
    expected = t
    normalized = []
    for bar in bars:
        if bar.start.tzinfo is None or bar.start != expected or bar.start >= end:
            raise ValueError("bars must be contiguous from availability within window")
        o,h,l,c = (ticks(x) for x in (bar.open,bar.high,bar.low,bar.close))
        if not l <= min(o,c) <= max(o,c) <= h:
            raise ValueError("invalid OHLC")
        normalized.append((bar.start,o,h,l,c))
        expected += MINUTE
    if expected != end:
        raise ValueError("incomplete path to window end")
    side = plan.side
    opening = normalized[0][1]
    entry = opening + side*slip
    if entry <= 0 or not ((opening-stop)*side > 0 and (target-opening)*side > 0 and
            (entry-stop)*side > 0 and (target-entry)*side > 0):
        return {"status":"not_filled_invalid_bracket_at_open"}
    for ts,o,h,l,c in normalized:
        adverse = l if side == 1 else h
        favorable = h if side == 1 else l
        if (o-stop)*side <= 0:
            raw,reason,ambiguous = o,"stop_gap",False
        elif (o-target)*side >= 0:
            raw,reason,ambiguous = target,"target_gap",False
        elif (adverse-stop)*side <= 0:
            raw,reason,ambiguous = stop,"stop", (favorable-target)*side >= 0
        elif (favorable-target)*side >= 0:
            raw,reason,ambiguous = target,"target",False
        elif ts+MINUTE == end:
            raw,reason,ambiguous = c,"window_close",False
        else:
            continue
        exit_ticks = raw-side*slip
        if exit_ticks <= 0:
            raise ValueError("simulated exit price nonpositive")
        return {
            "status":"simulated_fixed_bracket_only",
            "entry_bar_start":t.isoformat(),
            "entry_price":entry*TICK,
            "exit_bar_start":ts.isoformat(),
            "exit_bar_end":(ts+MINUTE).isoformat(),
            "exit_price":exit_ticks*TICK,
            "reason":reason,
            "ambiguous_stop_target":ambiguous,
            "gross_after_slippage_usd":(exit_ticks-entry)*side*USD_PER_TICK,
            "commission_round_trip_usd":fee,
            "net_usd":round((exit_ticks-entry)*side*USD_PER_TICK-fee,2),
        }
    raise AssertionError("unreachable")


def readiness(review_path: Path=DEFAULT_INPUT, template_path: Path=TEMPLATE) -> dict:
    template, headers = read_rows(template_path)
    if not review_path.is_file():
        return {"status":"blocked_missing_review","expected_cases":len(template),
                "historical_replay_executed":False}
    rows, actual_headers = read_rows(review_path)
    if set(headers)-set(actual_headers):
        return {"status":"blocked_missing_review_columns","historical_replay_executed":False}
    report = validate_rows(rows, template)
    return {
        "status": "blocked_missing_numeric_execution_spec" if report["backtest_gate"]=="pass"
                  else "blocked_review_gate",
        "review":json_report(report),
        "missing_execution_fields":["numeric stop and target prices with pre-entry evidence",
            "explicit entry timing and fill convention", "verified break-even rule or explicit no-BE research scenario",
            "risk budget and contract sizing", "commission and slippage assumptions"],
        "historical_replay_executed":False,
    }


if __name__ == "__main__":
    print(json.dumps(readiness(), indent=2))
