"""Source-clock Asia PM minute coverage and causal context availability.

Only counts, times, and source hashes are published. No price data, synthetic
bars, trend labels, target selections, signals, or execution permissions.
"""
from datetime import date, datetime, time, timedelta, timezone
from hashlib import sha256
from pathlib import Path
import csv
import json

from fede_2026_source_schedule import NY, SOURCE_WINDOWS

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data/multialphas_sample"
OUTPUT = ROOT / "reports/fede_2026_asia_pm_coverage_2026-12-08.json"
SYMBOLS = ("MNQ", "NQ", "ES")
MINUTE = timedelta(minutes=1)


def index_minutes(values):
    """Reject naive, duplicate and off-minute inputs rather than filling gaps."""
    out = set()
    for value in values:
        t = datetime.fromisoformat(value)
        if t.utcoffset() is None or t.second or t.microsecond:
            raise ValueError("Expected aware minute-aligned timestamp")
        t = t.astimezone(timezone.utc)
        if t in out:
            raise ValueError("Duplicate UTC minute")
        out.add(t)
    return out


def observed_dates(index):
    result = set()
    for t in index:
        local = t.astimezone(NY)
        clock = local.time()
        if clock >= time(18):
            result.add(local.date() + timedelta(days=1))
        elif clock < time(17):
            result.add(local.date())
    return result


def coverage(index, start, minutes):
    utc = start.astimezone(timezone.utc)
    count = sum(utc + i * MINUTE in index for i in range(minutes))
    return {"start_et": start.isoformat(), "end_et": (utc + minutes * MINUTE).astimezone(NY).isoformat(),
            "expected_minutes": minutes, "observed_minutes": count,
            "complete": count == minutes}


def build_inventory(indexes):
    if set(indexes) != set(SYMBOLS):
        raise ValueError("All three symbols required")
    dates = sorted(set().union(*(observed_dates(x) for x in indexes.values())))
    events = []
    for i, trading_day in enumerate(dates):
        evening = trading_day - timedelta(days=1)
        start_clock, end_clock = SOURCE_WINDOWS["asia_pm_2000_2130"]
        start = datetime.combine(evening, start_clock, NY)
        end = datetime.combine(evening, end_clock, NY)
        prep = start - timedelta(minutes=15)
        exchange_open = datetime.combine(evening, time(18), NY)
        duration = int((end - start).total_seconds() // 60)
        previous_observed = dates[i-1] if i else None
        symbols = {}
        for symbol, idx in indexes.items():
            def context(cut):
                result = {}
                for tf in (15,60,240):
                    # Anchor to the 18:00 session open, not UTC midnight.
                    n = int((cut-exchange_open).total_seconds()//60)//tf
                    bar = coverage(idx, exchange_open+(n-1)*tf*MINUTE, tf) if n else None
                    result[str(tf)] = {"last_completed_current_session_bucket":bar,
                                       "complete":bool(bar and bar["complete"])}
                return result
            prior = (coverage(idx, datetime.combine(previous_observed,time(10),NY),240)
                     if previous_observed else None)
            symbols[symbol] = {
                "preparation":coverage(idx,prep,15),"operating":coverage(idx,start,duration),
                "context_at_preparation":context(prep),"context_at_open":context(start),
                "previous_observed_session_10_14_4h_candidate":prior,
            }
        events.append({"research_trading_date":trading_day.isoformat(),"ny_evening_date":evening.isoformat(),
                       "window":"asia_pm_2000_2130","preparation_et":prep.isoformat(),
                       "open_et":start.isoformat(),"end_et":end.isoformat(),
                       "previous_observed_trading_date":previous_observed.isoformat() if previous_observed else None,
                       "symbols":symbols,
                       "complete_all_three":all(v["preparation"]["complete"] and v["operating"]["complete"] for v in symbols.values()),
                       "manual_htf_direction":None,"selected_target":None,"execution_authorized":False})
    return events


def build():
    indexes, hashes = {}, {}
    for symbol in SYMBOLS:
        p=DATA/f"{symbol}_1m_sample.csv"
        with p.open("rb") as f:
            hashes[symbol] = {"file":p.relative_to(ROOT).as_posix(),"sha256":sha256(f.read()).hexdigest()}
        with p.open(encoding="utf-8-sig",newline="") as f:
            indexes[symbol]=index_minutes(r["timestamp"] for r in csv.DictReader(f))
        hashes[symbol]["unique_minutes"]=len(indexes[symbol])
    events=build_inventory(indexes)
    return {"source_hashes":hashes,"source_clock":"America/New_York",
            "trading_date_policy":"18:00 session rollover research convention, not exchange calendar validation",
            "observed_dates_only":True,"coverage_not_market_activity_verification":True,
            "summary":{"dates":len(events),"all_three_complete":sum(e["complete_all_three"] for e in events),
                "by_symbol":{s:{"preparation_complete":sum(e["symbols"][s]["preparation"]["complete"] for e in events),
                "operating_complete":sum(e["symbols"][s]["operating"]["complete"] for e in events),
                "open_15m_complete":sum(e["symbols"][s]["context_at_open"]["15"]["complete"] for e in events),
                "open_1h_complete":sum(e["symbols"][s]["context_at_open"]["60"]["complete"] for e in events),
                "open_current_session_4h_complete":sum(e["symbols"][s]["context_at_open"]["240"]["complete"] for e in events),
                "previous_observed_4h_candidate_complete":sum(bool(e["symbols"][s]["previous_observed_session_10_14_4h_candidate"] and e["symbols"][s]["previous_observed_session_10_14_4h_candidate"]["complete"]) for e in events)} for s in SYMBOLS}},
            "events":events,"raw_prices_published":False,"htf_trend_adjudicated":False,
            "calendar_validated":False,"pipeline_migrated":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    r=build()
    OUTPUT.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r["summary"],indent=2))
    print(r["events"][0]["research_trading_date"],r["events"][-1]["research_trading_date"])
