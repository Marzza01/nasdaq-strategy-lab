#!/usr/bin/env python3
"""Source-faithful guardrails for Fede's definitive 2026 session/risk rules.

The optional SQLite ledger persists one-trade-per-session state across process
restarts. It stores guardrail state only; it does not create or manage orders.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from enum import Enum
from pathlib import Path
import sqlite3
import time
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
        # datetime subclasses date, but a trading-session key must be a pure
        # calendar date; accepting datetime would silently hide a time value
        # inside the session-budget key.
        if not isinstance(self.trading_date, date) or isinstance(self.trading_date, datetime):
            raise TypeError("trading_date must be datetime.date, not datetime")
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
    if not isinstance(reached_first_intermediate_swing, bool):
        raise TypeError("reached_first_intermediate_swing must be an explicit boolean")
    if not isinstance(is_final_target, bool):
        raise TypeError("is_final_target must be an explicit boolean")
    return reached_first_intermediate_swing and not is_final_target


class SessionRiskGuard:
    """Session ledger with optional durable SQLite storage.

    Without ``database_path`` behavior remains in-memory. With a path, a
    unique (trading_date, session) key makes the one-trade budget durable and
    atomic across restarts/processes. No broker or order execution is involved.
    """

    def __init__(self, database_path: str | Path | None = None) -> None:
        self._trades: Dict[SessionKey, str] = {}
        self._risk: Dict[SessionKey, Decimal] = {}
        self._outcomes: Dict[SessionKey, Outcome] = {}
        self._entry_timestamps: Dict[SessionKey, datetime] = {}
        self._connection: sqlite3.Connection | None = None

        if database_path is not None:
            path = Path(database_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            self._connection = sqlite3.connect(str(path), timeout=30, isolation_level=None)
            self._connection.execute("PRAGMA busy_timeout = 30000")
            self._enable_wal_with_retry()
            self._connection.execute(
                """CREATE TABLE IF NOT EXISTS session_ledger (
                    trading_date TEXT NOT NULL,
                    session TEXT NOT NULL,
                    trade_id TEXT NOT NULL,
                    risk_fraction TEXT NOT NULL,
                    outcome TEXT,
                    entry_timestamp TEXT,
                    PRIMARY KEY (trading_date, session)
                )"""
            )
            self._load_all()

    def _enable_wal_with_retry(self, timeout_seconds: float = 30.0) -> None:
        """Enable WAL safely when multiple processes initialize the ledger.

        SQLite can return SQLITE_BUSY/SQLITE_LOCKED immediately when two new
        connections attempt the journal-mode transition at the same time.
        Retry only those transient lock errors; propagate all other failures.
        """
        if self._connection is None:
            return
        deadline = time.monotonic() + timeout_seconds
        while True:
            try:
                self._connection.execute("PRAGMA journal_mode = WAL").fetchone()
                return
            except sqlite3.OperationalError as exc:
                code = getattr(exc, "sqlite_errorcode", None)
                base_code = code & 0xFF if isinstance(code, int) else None
                retryable = base_code in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)
                if not retryable or time.monotonic() >= deadline:
                    raise
                time.sleep(0.05)

    def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def __enter__(self) -> "SessionRiskGuard":
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.close()

    @staticmethod
    def _date_text(key: SessionKey) -> str:
        return key.trading_date.isoformat()

    def _load_row(self, row: tuple | None, key: SessionKey) -> None:
        self._trades.pop(key, None)
        self._risk.pop(key, None)
        self._outcomes.pop(key, None)
        self._entry_timestamps.pop(key, None)
        if row is None:
            return
        trade_id, risk_fraction, outcome, entry_timestamp = row
        self._trades[key] = str(trade_id)
        self._risk[key] = Decimal(str(risk_fraction))
        if outcome is not None:
            self._outcomes[key] = Outcome(str(outcome))
        if entry_timestamp is not None:
            self._entry_timestamps[key] = datetime.fromisoformat(str(entry_timestamp))

    def _refresh_key(self, key: SessionKey) -> None:
        if self._connection is None:
            return
        row = self._connection.execute(
            """SELECT trade_id, risk_fraction, outcome, entry_timestamp
               FROM session_ledger WHERE trading_date = ? AND session = ?""",
            (self._date_text(key), key.session.value),
        ).fetchone()
        self._load_row(row, key)

    def _load_all(self) -> None:
        if self._connection is None:
            return
        rows = self._connection.execute(
            """SELECT trading_date, session, trade_id, risk_fraction, outcome, entry_timestamp
               FROM session_ledger"""
        ).fetchall()
        for trading_date, session, trade_id, risk_fraction, outcome, entry_timestamp in rows:
            key = SessionKey(date.fromisoformat(trading_date), Session(session))
            self._load_row((trade_id, risk_fraction, outcome, entry_timestamp), key)

    def entry_timestamp(self, key: SessionKey) -> datetime | None:
        self._refresh_key(key)
        return self._entry_timestamps.get(key)

    def request_trade(
        self,
        key: SessionKey,
        trade_id: str,
        risk_fraction: RiskInput,
        *,
        clear_target: bool,
        day_conditions_good: bool,
        entry_timestamp: datetime | None = None,
    ) -> Decision:
        if not isinstance(key, SessionKey):
            return Decision(False, "INVALID_SESSION_KEY", "A valid date/session key is required.")
        if not isinstance(trade_id, str) or not trade_id.strip():
            return Decision(False, "INVALID_TRADE_ID", "trade_id must be a non-empty string.")
        if entry_timestamp is not None and (
            not isinstance(entry_timestamp, datetime)
            or entry_timestamp.tzinfo is None
            or entry_timestamp.utcoffset() is None
        ):
            return Decision(False, "INVALID_ENTRY_TIMESTAMP", "entry_timestamp must be timezone-aware when supplied.")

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

        self._refresh_key(key)
        if key in self._outcomes:
            return Decision(False, "SESSION_CLOSED_AFTER_TP_SL", "This session ended after its TP or SL.")
        if key in self._trades:
            return Decision(False, "ONE_TRADE_PER_SESSION", "A trade has already been taken in this session.")

        if self._connection is not None:
            try:
                self._connection.execute("BEGIN IMMEDIATE")
                self._connection.execute(
                    """INSERT INTO session_ledger
                       (trading_date, session, trade_id, risk_fraction, outcome, entry_timestamp)
                       VALUES (?, ?, ?, ?, NULL, ?)""",
                    (
                        self._date_text(key),
                        key.session.value,
                        trade_id,
                        str(risk),
                        entry_timestamp.isoformat() if entry_timestamp is not None else None,
                    ),
                )
                self._connection.execute("COMMIT")
            except sqlite3.IntegrityError:
                self._connection.execute("ROLLBACK")
                self._refresh_key(key)
                if key in self._outcomes:
                    return Decision(False, "SESSION_CLOSED_AFTER_TP_SL", "This session ended after its TP or SL.")
                return Decision(False, "ONE_TRADE_PER_SESSION", "A trade has already been taken in this session.")
            except Exception:
                self._connection.execute("ROLLBACK")
                raise

        self._trades[key] = trade_id
        self._risk[key] = risk
        if entry_timestamp is not None:
            self._entry_timestamps[key] = entry_timestamp
        return Decision(True, "PERMITTED_BY_GUARDRAILS", "Session/risk guardrails passed; setup validity remains external.")

    def record_outcome(self, key: SessionKey, trade_id: str, outcome: Outcome) -> Decision:
        if not isinstance(key, SessionKey):
            return Decision(False, "INVALID_SESSION_KEY", "A valid date/session key is required.")
        self._refresh_key(key)
        if key not in self._trades:
            return Decision(False, "NO_REGISTERED_TRADE", "No trade is registered for this session.")
        if self._trades[key] != trade_id:
            return Decision(False, "TRADE_ID_MISMATCH", "The supplied trade_id does not match the registered trade.")
        if key in self._outcomes:
            return Decision(False, "SESSION_ALREADY_CLOSED", "The session has already been closed by an outcome.")
        if not isinstance(outcome, Outcome):
            return Decision(False, "UNSUPPORTED_OUTCOME", "Only source-confirmed TP or SL outcomes close this session.")

        if self._connection is not None:
            self._connection.execute("BEGIN IMMEDIATE")
            cursor = self._connection.execute(
                """UPDATE session_ledger SET outcome = ?
                   WHERE trading_date = ? AND session = ? AND trade_id = ? AND outcome IS NULL""",
                (outcome.value, self._date_text(key), key.session.value, trade_id),
            )
            if cursor.rowcount != 1:
                self._connection.execute("ROLLBACK")
                self._refresh_key(key)
                if key in self._outcomes:
                    return Decision(False, "SESSION_ALREADY_CLOSED", "The session has already been closed by an outcome.")
                if key not in self._trades:
                    return Decision(False, "NO_REGISTERED_TRADE", "No trade is registered for this session.")
                return Decision(False, "TRADE_ID_MISMATCH", "The supplied trade_id does not match the registered trade.")
            self._connection.execute("COMMIT")

        self._outcomes[key] = outcome
        return Decision(True, f"SESSION_CLOSED_{outcome.value}", "No further variable is permitted in this session.")

    def snapshot(self, key: SessionKey) -> SessionSnapshot:
        self._refresh_key(key)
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
