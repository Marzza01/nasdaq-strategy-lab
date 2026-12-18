"""Experimental NY opening comparison. Times identify completed bars, never fills."""
import argparse
import json
from datetime import date, timedelta
from pathlib import Path

from fede_2026_asia_pm_candidates import contiguous, load
from fede_2026_frozen_synthetic_cohort import minute_bars
from fede_2026_source_schedule import source_session_bounds
from fede_b2026_bracket_replay import Bar
from fede_historical_geometry import events


MINUTE = timedelta(minutes=1)
POLICY = "first_ny_gap_0930_0945_until_1000_v1"


def compare_minutes(bars, opening):
    """Use the two preceding minutes and up to 30 completed opening minutes."""
    if not 3 <= len(bars) <= 32 or bars[0].start != opening - 2 * MINUTE:
        raise ValueError("Expected a prefix starting at 09:28 New York")
    geometry = events(bars, 60)
    # Index 2 starts at 09:30, index 16 at 09:44. Never reselect a later gap.
    gap = next((e for e in geometry if e["kind"] == "fvg_formed" and e["index"] <= 16), None)
    result = dict(policy=POLICY, cut=(bars[-1].start + MINUTE).isoformat(),
                  formed_at=None, wick_at=None, close_at=None, delay_minutes=None,
                  trade_signal=False, execution_authorized=False)
    if gap is None:
        result["state"] = "seeking" if len(bars) < 17 else "no_gap"
        return result

    result["formed_at"] = gap["available_at"]
    matched = {e["kind"]: e for e in geometry if e["reference_index"] == gap["index"]}
    wick = matched.get("ifvg_first_wick")
    close = matched.get("ifvg_first_strict_close")
    if wick:
        result["wick_at"] = wick["available_at"]
    if close:
        result["close_at"] = close["available_at"]
        result["delay_minutes"] = close["index"] - wick["index"]
        result["state"] = "same_minute" if close["index"] == wick["index"] else "later_close"
    elif wick:
        result["state"] = "wick_only_at_cutoff" if len(bars) == 32 else "awaiting_close"
    else:
        result["state"] = "no_cross_at_cutoff" if len(bars) == 32 else "awaiting_cross"
    return result


def capture_snapshot(observer, step):
    """Rebuild the current snapshot from the validated prefix, including after restart."""
    if step["status"] != "accepted" or observer.config["session"] != "NY_AM":
        return None
    elapsed = len(observer.bars) - (observer.start - observer.prefix_start) // timedelta(seconds=30)
    if elapsed % 2 or not 2 <= elapsed <= 60:
        return None
    # Keep two complete minutes before the opening to form the first triplet.
    snapshot = compare_minutes(minute_bars(observer.bars[-(elapsed + 4):]), observer.start)
    payload = step["observation"]["payload"]
    if snapshot["cut"] != payload["cut"]:
        raise ValueError("Opening comparison and accepted cut disagree")
    snapshot.update(received_at=payload["received_at"], prefix_sha256=payload["prefix_sha256"],
                    input_kind=payload["input_kind"])
    return snapshot


def replay(rows, first, last):
    """Yield one result per weekday, counting missing minutes explicitly."""
    if last < first:
        raise ValueError("Inverted date range")
    day = first
    while day <= last:
        if day.weekday() < 5:
            opening, _ = source_session_bounds(day, "NY_AM")
            window = contiguous(rows, opening - 2 * MINUTE, 32)
            if window is None:
                result = dict(policy=POLICY, state="incomplete")
            else:
                bars = [Bar(r["timestamp"], r["open"], r["high"], r["low"], r["close"])
                        for r in window]
                result = compare_minutes(bars, opening)
            yield dict(day=day.isoformat(), input_kind="offline_replay", **result)
        day += timedelta(days=1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("minute_csv", type=Path, help="Local MNQ sample with minute start timestamps")
    parser.add_argument("first", type=date.fromisoformat)
    parser.add_argument("last", type=date.fromisoformat)
    args = parser.parse_args()
    for record in replay(load(args.minute_csv), args.first, args.last):
        print(json.dumps(record, allow_nan=False))
