#!/usr/bin/env python3
"""Pre-trade guard for the confirmed rules in Fede's definitive 2026 strategy.

This is a local, manual-gated reference implementation. It does not classify
M1/M2/M3, generate signals, size positions, place orders, or move stops.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from enum import Enum
from zoneinfo import ZoneInfo

from fede_2026_risk_guard import (
    Decision,
    Outcome,
    Session,
    SessionKey,
    SessionRiskGuard,
    SessionSnapshot,
    requires_manual_break_even_review,
)
from fede_2026_model_adjudication import STRATEGY_VERSION, can_confirm, validate_adjudication

NEW_YORK = ZoneInfo("America/New_York")


@dataclass(frozen=True)
class SessionWindow:
    start: time
    end: time
    preparation_minutes: int = 15

    @property
    def preparation_start(self) -> time:
        start_dt = datetime.combine(datetime.min.date(), self.start)
        return (start_dt - timedelta(minutes=self.preparation_minutes)).time()


# The 2026 source says "08:00–09:30 New York time" for Asia but does not
# specify AM/PM. Treating that as 08:00 AM would collide with the NY premarket;
# 08:00 PM is plausible, but remains an inference until a primary visual/audio
# source confirms it. Fail closed: Asia is not an authorized window yet.
SESSION_WINDOWS = {
    Session.NY_AM: SessionWindow(start=time(9, 30), end=time(11, 0)),
}


class SessionPhase(str, Enum):
    PREPARATION = "PREPARATION"
    ACTIVE = "ACTIVE"
    CLOSED = "CLOSED"
    OUTSIDE = "OUTSIDE"
    UNRESOLVED = "UNRESOLVED"


@dataclass(frozen=True)
class SessionTiming:
    session: Session
    phase: SessionPhase
    local_timestamp: datetime
    preparation_start: time | None
    session_start: time | None
    session_end: time | None
    timezone: str = "America/New_York"


class Definitive2026StrategyGuard:
    """Compose session timing, HTF review and source-confirmed risk guardrails.

    Session intervals use the implementation convention [start, end): start
    is included and end is excluded. Fede states the session times, but the
    source does not discuss exact boundary semantics; this convention is made
    explicit here so it can be reviewed rather than silently assumed.

    State is in-memory by default. Supplying ``ledger_path`` enables a local
    SQLite ledger that persists the one-trade budget, entry timestamp and
    TP/SL outcome across restarts. This is not broker/order integration.
    """

    def __init__(self, ledger_path: str | Path | None = None) -> None:
        self._risk_guard = SessionRiskGuard(database_path=ledger_path)

    def close(self) -> None:
        """Close the optional persistent ledger connection."""
        self._risk_guard.close()

    @staticmethod
    def evaluate_session_timing(session: Session, timestamp: datetime) -> SessionTiming:
        if not isinstance(session, Session):
            raise TypeError("session must be a Session enum value")
        if not isinstance(timestamp, datetime):
            raise TypeError("timestamp must be a datetime")
        if timestamp.tzinfo is None or timestamp.utcoffset() is None:
            raise ValueError("timestamp must be timezone-aware")

        local = timestamp.astimezone(NEW_YORK)
        if session is Session.ASIA:
            return SessionTiming(
                session=session,
                phase=SessionPhase.UNRESOLVED,
                local_timestamp=local,
                preparation_start=None,
                session_start=None,
                session_end=None,
            )

        local_time = local.timetz().replace(tzinfo=None)
        window = SESSION_WINDOWS[session]
        if window.preparation_start <= local_time < window.start:
            phase = SessionPhase.PREPARATION
        elif window.start <= local_time < window.end:
            phase = SessionPhase.ACTIVE
        elif local_time >= window.end:
            phase = SessionPhase.CLOSED
        else:
            phase = SessionPhase.OUTSIDE

        return SessionTiming(
            session=session,
            phase=phase,
            local_timestamp=local,
            preparation_start=window.preparation_start,
            session_start=window.start,
            session_end=window.end,
        )

    def request_trade(
        self,
        *,
        trade_id: str,
        session: Session,
        timestamp: datetime,
        instrument: str,
        risk_fraction: str | int | float,
        model_adjudication: dict | None,
        clear_target: bool,
        day_conditions_good: bool,
    ) -> Decision:
        try:
            timing = self.evaluate_session_timing(session, timestamp)
        except (TypeError, ValueError) as exc:
            return Decision(False, "INVALID_SESSION_TIMESTAMP", str(exc))

        if timing.phase is SessionPhase.UNRESOLVED:
            return Decision(
                False,
                "ASIA_WINDOW_UNRESOLVED",
                "The 2026 source gives Asia as 08:00–09:30 New York time but omits AM/PM. No Asia trades are permitted until the primary source confirms the clock window.",
            )
        if timing.phase is SessionPhase.PREPARATION:
            return Decision(False, "PREPARATION_ONLY", "Use the 15-minute preparation period; the trading window has not started.")
        if timing.phase is SessionPhase.CLOSED:
            return Decision(False, "SESSION_WINDOW_CLOSED", "The source-defined session window has ended.")
        if timing.phase is SessionPhase.OUTSIDE:
            return Decision(False, "OUTSIDE_SESSION_WINDOW", "The timestamp is outside the source-defined session window.")

        if not isinstance(instrument, str) or not instrument.strip():
            return Decision(False, "INVALID_INSTRUMENT", "A non-empty instrument identifier is required.")
        if not isinstance(model_adjudication, dict):
            return Decision(False, "MODEL_ADJUDICATION_REQUIRED", "A manually confirmed M1/M2/M3 evidence record is required.")
        if model_adjudication.get("strategy_version") != STRATEGY_VERSION:
            return Decision(False, "MODEL_ADJUDICATION_WRONG_STRATEGY_VERSION", "Only adjudications tied to the definitive 2026 strategy may pass this gate; historical 2025 material remains separate.")
        if not can_confirm(model_adjudication):
            errors = validate_adjudication(model_adjudication)
            detail = "; ".join(errors[:3]) if errors else "decision must be CONFIRMED"
            return Decision(False, "MODEL_ADJUDICATION_INCOMPLETE", detail)
        if model_adjudication.get("session") != session.value or model_adjudication.get("instrument") != instrument:
            return Decision(False, "MODEL_ADJUDICATION_CONTEXT_MISMATCH", "Instrument/session do not match the manually adjudicated model record.")
        try:
            adjudicated_entry = datetime.fromisoformat(
                model_adjudication["entry"]["timestamp"].replace("Z", "+00:00")
            )
        except (KeyError, TypeError, ValueError):
            return Decision(False, "MODEL_ADJUDICATION_TIMESTAMP_INVALID", "The adjudicated entry timestamp is invalid.")
        if adjudicated_entry.tzinfo is None or adjudicated_entry.utcoffset() is None:
            return Decision(False, "MODEL_ADJUDICATION_TIMESTAMP_INVALID", "The adjudicated entry timestamp must include a timezone.")
        if adjudicated_entry.astimezone(timezone.utc) != timestamp.astimezone(timezone.utc):
            return Decision(False, "MODEL_ADJUDICATION_ENTRY_MISMATCH", "The requested trade timestamp must match the adjudicated entry timestamp.")

        local_date = timing.local_timestamp.date()
        key = SessionKey(local_date, session)
        decision = self._risk_guard.request_trade(
            key,
            trade_id,
            risk_fraction,
            clear_target=clear_target,
            day_conditions_good=day_conditions_good,
            entry_timestamp=timestamp.astimezone(timezone.utc),
        )
        return decision

    def record_outcome(self, *, session: Session, timestamp: datetime, trade_id: str, outcome: Outcome) -> Decision:
        try:
            timing = self.evaluate_session_timing(session, timestamp)
        except (TypeError, ValueError) as exc:
            return Decision(False, "INVALID_SESSION_TIMESTAMP", str(exc))
        key = SessionKey(timing.local_timestamp.date(), session)
        registered_at = self._risk_guard.entry_timestamp(key)
        if registered_at is not None and timestamp.astimezone(timezone.utc) < registered_at:
            return Decision(False, "OUTCOME_PRECEDES_TRADE", "A TP/SL outcome timestamp cannot precede the registered entry timestamp.")
        return self._risk_guard.record_outcome(key, trade_id, outcome)

    def snapshot(self, *, session: Session, timestamp: datetime) -> SessionSnapshot:
        timing = self.evaluate_session_timing(session, timestamp)
        key = SessionKey(timing.local_timestamp.date(), session)
        return self._risk_guard.snapshot(key)

    @staticmethod
    def requires_manual_break_even_review(
        *, reached_first_intermediate_swing: bool, is_final_target: bool
    ) -> bool:
        return requires_manual_break_even_review(
            reached_first_intermediate_swing=reached_first_intermediate_swing,
            is_final_target=is_final_target,
        )
