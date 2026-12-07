#!/usr/bin/env python3
"""Source-faithful guardrails for Fede's definitive 2026 session/risk rules.

This module intentionally does NOT calculate contract size, choose stop/target
prices, classify M1/M2/M3, place orders, or move stops automatically. Those
behaviours are not sufficiently specified by the currently available 2026
primary transcript and the Day 15/17/19 primary transcripts remain unavailable.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from enum import Enum
from typing import Dict, Union

MIN_RISK_FRACTION = Decimal("0.005")
MAX_RISK_FRACTION = Decimal("0.007")
RiskInput = Union[str, int, float, Decimal]


class Session(str, Enum):
    ASIA = "ASIA"
    NY_AM = "NY_AM"


class Outcome(str, Enum):
    TP = "TP"
    SL = "SL"


@dataclass(frozen=True)
class SessionKey:
    trading_date: date
    session: Session

    def __post_init__(self) -> None:
        if not isinstance(self.trading_date, date):
            raise TypeError("trading_date must be datetime.date")
        if not isinstance(self.session, Session):
            raise TypeError("session must be a Session enum value")


@dataclass(frozen=True)
class Decision:
    allowed: bool
    code: str
    message: str


@dataclass(frozen=True)
class SessionSnapshot:
    state: str
    trade_id: str | None
    risk_fraction: Decimal | None
    outcome: Outcome | None


def parse_risk_fraction(value: RiskInput) -> Decimal:
    """Parse a percentage fraction (0.005 means 0.5%), not 0.5."""
    try:
        parsed = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError("risk fraction must be a finite decimal number") from exc
    if not parsed.is_finite():
        raise ValueError("risk fraction must be finite")
    return parsed


def validate_risk_fraction(value: RiskInput) -> Decimal:
    """Enforce only the source-stated 0.5%-0.7% range; do not select within it."""
    parsed = parse_risk_fraction(value)
    if parsed < MIN_RISK_FRACTION or parsed > MAX_RISK_FRACTION:
        raise ValueError("risk fraction must be between 0.005 and 0.007 inclusive")
    return parsed


def requires_manual_break_even_review(
    *, reached_first_intermediate_swing: bool, is_final_target: bool
) -> bool:
    """Signal a review event only; never move the stop automatically.

    The 2026 source describes moving the stop when price reaches the first
    intermediate high/low that is not the final target, but does not quantify
    the destination price. This function therefore only flags the condition.
    """
    return bool(reached_first_intermediate_swing and not is_final_target)


class SessionRiskGuard:
    """In-memory session ledger implementing the source-confirmed guardrails."""

    def __init__(self) -> None:
        self._trades: Dict[SessionKey, str] = {}
        self._risk: Dict[SessionKey, Decimal] = {}
        self._outcomes: Dict[SessionKey, Outcome] = {}

    def request_trade(
        self,
        key: SessionKey,
        trade_id: str,
        risk_fraction: RiskInput,
        *,
        clear_target: bool,
        day_conditions_good: bool,
    ) -> Decision:
        if not isinstance(key, SessionKey):
            return Decision(False, "INVALID_SESSION_KEY", "A valid date/session key is required.")
        if not isinstance(trade_id, str) or not trade_id.strip():
            return Decision(False, "INVALID_TRADE_ID", "trade_id must be a non-empty string.")

        try:
            risk = validate_risk_fraction(risk_fraction)
        except ValueError as exc:
            return Decision(False, "RISK_OUT_OF_SOURCE_RANGE", str(exc))

        if not isinstance(clear_target, bool) or not isinstance(day_conditions_good, bool):
            return Decision(False, "INVALID_GATE_INPUT", "Target and day-condition gates must be explicit booleans.")
        if not day_conditions_good:
            return Decision(False, "ABSTAIN_BAD_DAY_CONDITIONS", "Source rule: abstain when the day's general conditions are bad.")
        if not clear_target:
            return Decision(False, "ABSTAIN_NO_CLEAR_TARGET", "Source rule: a clear objective is required.")
        if key in self._outcomes:
            return Decision(False, "SESSION_CLOSED_AFTER_TP_SL", "This session ended after its TP or SL.")
        if key in self._trades:
            return Decision(False, "ONE_TRADE_PER_SESSION", "A trade has already been taken in this session.")

        self._trades[key] = trade_id
        self._risk[key] = risk
        return Decision(True, "PERMITTED_BY_GUARDRAILS", "Session/risk guardrails passed; setup validity remains external.")

    def record_outcome(self, key: SessionKey, trade_id: str, outcome: Outcome) -> Decision:
        if key not in self._trades:
            return Decision(False, "NO_REGISTERED_TRADE", "No trade is registered for this session.")
        if self._trades[key] != trade_id:
            return Decision(False, "TRADE_ID_MISMATCH", "The supplied trade_id does not match the registered trade.")
        if key in self._outcomes:
            return Decision(False, "SESSION_ALREADY_CLOSED", "The session has already been closed by an outcome.")
        if not isinstance(outcome, Outcome):
            return Decision(False, "UNSUPPORTED_OUTCOME", "Only source-confirmed TP or SL outcomes close this session.")

        self._outcomes[key] = outcome
        return Decision(True, f"SESSION_CLOSED_{outcome.value}", "No further variable is permitted in this session.")

    def snapshot(self, key: SessionKey) -> SessionSnapshot:
        if key in self._outcomes:
            outcome = self._outcomes[key]
            state = f"CLOSED_{outcome.value}"
        elif key in self._trades:
            outcome = None
            state = "TRADE_TAKEN"
        else:
            outcome = None
            state = "AVAILABLE"
        return SessionSnapshot(
            state=state,
            trade_id=self._trades.get(key),
            risk_fraction=self._risk.get(key),
            outcome=outcome,
        )
