"""Definitive 2026 source schedule, isolated from historical AM replay labels."""
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
SOURCE_WINDOWS = {"asia_pm_2000_2130": (time(20),time(21,30)),
                  "ny_am_0930_1100": (time(9,30),time(11))}
SOURCE_VIDEO_ID = "IzV6U0RjU7k"
SOURCE_FRAME_OFFSET_SECONDS = 510
ASIA_CLOCK_CONFIRMED = True
LEGACY_ASIA_AM_IS_SOURCE_WINDOW = False

# Stable ledger session IDs; do not reuse historical morning-Asia labels.
SESSION_SOURCE_WINDOWS = {"NY_AM": "ny_am_0930_1100",
                          "ASIA_PM": "asia_pm_2000_2130"}

def source_session_bounds(day: date, session: str) -> tuple[datetime, datetime]:
    """Return UTC bounds for one NY civil date and definitive source session.

    The end is exclusive for candidate selection; callers may review the
    completed session at that instant. No exchange calendar or execution
    permission is implied.
    """
    if type(day) is not date or not isinstance(session, str) or session not in SESSION_SOURCE_WINDOWS:
        raise ValueError('Explicit NY civil date and source session required')
    start, end = SOURCE_WINDOWS[SESSION_SOURCE_WINDOWS[session]]
    return tuple(datetime.combine(day, t, NY).astimezone(timezone.utc) for t in (start, end))

def review_source_schedule(timestamp: datetime) -> dict:
    """Classify local clock only. Half-open intervals are engineering policy.
    Calendar date is New York local date, not an adjudicated futures trading date.
    No holiday, data coverage, session ledger or execution authorization implied.
    """
    if not isinstance(timestamp, datetime) or timestamp.utcoffset() is None:
        raise ValueError("timezone-aware datetime required")
    local = timestamp.astimezone(NY)
    clock = local.time()
    session, phase = None, "outside"
    for name,(start,end) in SOURCE_WINDOWS.items():
        prep = (datetime.combine(local.date(),start)-timedelta(minutes=15)).time()
        if start<=clock<end:
            session,phase=name,"operating_window"
            break
        if prep<=clock<start:
            session,phase=name,"preparation"
            break
    return {"ny_calendar_date":local.date().isoformat(),"ny_timestamp":local.isoformat(),
            "source_window":session,"phase":phase,
            "legacy_morning_asia_interval":time(8)<=clock<time(9,30),
            "trading_date_adjudicated":False,"boundary_policy":"half_open_engineering_assumption",
            "execution_authorized":False,"backtest_authorized":False}
