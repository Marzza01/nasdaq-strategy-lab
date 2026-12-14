"""Minimal Fede 2026 session/setup gates; no market-pattern detector is implied."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, time
from zoneinfo import ZoneInfo

NEW_YORK = ZoneInfo('America/New_York')
WINDOWS = {
    'asia': (time(8, 0), time(9, 30)),
    'ny_am': (time(9, 30), time(11, 0)),
}
MIN_RISK_PERCENT = 0.5
MAX_RISK_PERCENT = 0.7


@dataclass(frozen=True)
class TradeGate:
    allowed: bool
    reason: str
    window: str | None = None
    setup: str | None = None


def strategy_window(timestamp: datetime) -> str | None:
    """Classify a timestamp for historical research and replay only.

    The legacy asia label means the unresolved 08:00-09:30 ET candidate
    interval used by prior research. It is not an authorization to trade:
    the definitive 2026 source omits AM/PM for Asia.
    """
    if not isinstance(timestamp, datetime) or timestamp.tzinfo is None:
        raise ValueError('timestamp must be a timezone-aware datetime')
    local = timestamp.astimezone(NEW_YORK).time().replace(tzinfo=None)
    for name, (start, end) in WINDOWS.items():
        if start <= local < end:
            return name
    return None


def authorized_strategy_window(timestamp: datetime) -> str | None:
    """Return only a source-resolved window for this research/backtest gate.

    NY AM is explicitly 09:30-11:00 ET. The legacy Asia candidate interval is
    deliberately excluded until its AM/PM meaning is confirmed by the source.
    This is not a live-order authorization or an execution interface.
    """
    candidate = strategy_window(timestamp)
    return candidate if candidate == 'ny_am' else None


def select_setup(
    manipulation_ready: bool,
    continuation_ready: bool,
    pullback_ready: bool,
) -> str | None:
    """Use the source's sequential opportunity order, not three concurrent entries."""
    flags = (manipulation_ready, continuation_ready, pullback_ready)
    if any(not isinstance(flag, bool) for flag in flags):
        raise TypeError('setup readiness flags must be bool')
    if manipulation_ready:
        return 'manipulation'
    if continuation_ready:
        return 'continuation'
    if pullback_ready:
        return 'pullback'
    return None


def evaluate_trade_gate(
    *,
    timestamp: datetime,
    manipulation_ready: bool,
    continuation_ready: bool,
    pullback_ready: bool,
    liquidity_sweep_confirmed: bool,
    ifvg_confirmed: bool,
    clear_liquidity_target: bool,
    higher_timeframe_clear: bool,
    day_conditions_good: bool,
    trades_taken_this_window: int,
    risk_percent: float,
) -> TradeGate:
    """Apply only explicit 2026 essentials and one-trade/session risk controls.

    SMT and CISD are intentionally not mandatory universal gates. Their presence can
    be logged as confluence by a caller, but this function does not require either.
    """
    research_window = strategy_window(timestamp)
    if research_window is None:
        return TradeGate(False, 'outside_strategy_window')
    window = authorized_strategy_window(timestamp)
    if window is None:
        reason = (
            'asia_window_unresolved'
            if research_window == 'asia'
            else 'strategy_window_not_authorized'
        )
        return TradeGate(False, reason, research_window)
    bools = (
        liquidity_sweep_confirmed, ifvg_confirmed, clear_liquidity_target,
        higher_timeframe_clear, day_conditions_good,
    )
    if any(not isinstance(flag, bool) for flag in bools):
        raise TypeError('trade gate evidence flags must be bool')
    if isinstance(trades_taken_this_window, bool) or not isinstance(trades_taken_this_window, int) or trades_taken_this_window < 0:
        raise ValueError('trades_taken_this_window must be a non-negative integer')
    if not MIN_RISK_PERCENT <= float(risk_percent) <= MAX_RISK_PERCENT:
        return TradeGate(False, 'risk_outside_source_range', window)
    if trades_taken_this_window >= 1:
        return TradeGate(False, 'one_trade_per_window_limit', window)
    if not day_conditions_good:
        return TradeGate(False, 'day_conditions_not_suitable', window)
    if not higher_timeframe_clear:
        return TradeGate(False, 'higher_timeframe_context_unclear', window)
    if not liquidity_sweep_confirmed:
        return TradeGate(False, 'liquidity_sweep_missing', window)
    if not ifvg_confirmed:
        return TradeGate(False, 'ifvg_missing', window)
    if not clear_liquidity_target:
        return TradeGate(False, 'clear_liquidity_target_missing', window)
    setup = select_setup(manipulation_ready, continuation_ready, pullback_ready)
    if setup is None:
        return TradeGate(False, 'no_valid_setup_model', window)
    return TradeGate(True, 'eligible_for_backtest_only', window, setup)
