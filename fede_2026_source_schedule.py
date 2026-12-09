"""Definitive 2026 source schedule, isolated from historical AM replay labels."""
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
SOURCE_WINDOWS = {"asia_pm_2000_2130": (time(20),time(21,30)),
                  "ny_am_0930_1100": (time(9,30),time(11))}
SOURCE_VIDEO_ID = "IzV6U0RjU7k"
SOURCE_FRAME_OFFSET_SECONDS = 510
ASIA_CLOCK_CONFIRMED = True
LEGACY_ASIA_AM_IS_SOURCE_WINDOW = False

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
