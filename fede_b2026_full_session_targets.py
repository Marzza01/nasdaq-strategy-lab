"""Full-Globex target research for Fede B-2026; exploratory, not a backtest."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "multialphas_sample" / "MNQ_1m_sample.csv"
REPORTS = ROOT / "reports"
LEFT = 2
RIGHT = 2
TICK = 0.25


def aware(value, field):
    stamp = pd.Timestamp(value)
    if stamp.tzinfo is None:
        raise ValueError(f"{field} must be timezone-aware")
    return stamp.tz_convert("UTC")


def touch_latency_interval(event_time, first_bar_start, bar_minutes=1):
    """Return the observable latency bucket [lower, upper) for OHLC bars.

    A one-minute OHLC bar cannot reveal the exact intrabar touch timestamp.
    The returned lower bound is the bar-start offset from signal availability;
    the upper bound is exclusive and one bar duration later.
    """
    if isinstance(bar_minutes, bool) or not isinstance(bar_minutes, (int, float)) or bar_minutes <= 0:
        raise ValueError("bar_minutes must be positive")
    available = aware(event_time, "event_time")
    bar_start = aware(first_bar_start, "first_bar_start")
    lower = (bar_start - available).total_seconds() / 60.0
    if lower < -1e-9:
        raise ValueError("first touch bar starts before event availability")
    lower = max(0.0, lower)
    return round(lower, 6), round(lower + float(bar_minutes), 6)


def load_full_session_bars(path=DATA):
    bars = pd.read_csv(path)
    required = {"timestamp", "open", "high", "low", "close", "volume"}
    if not required.issubset(bars.columns):
        raise ValueError(f"Missing columns: {required - set(bars.columns)}")
    bars["_utc"] = pd.to_datetime(bars.timestamp, utc=True, errors="raise")
    bars["timestamp_local"] = bars["_utc"].dt.tz_convert("America/New_York")
    local = bars.timestamp_local
    minute = local.dt.hour * 60 + local.dt.minute
    dates = []
    for ts, m in zip(local, minute, strict=True):
        if m >= 18 * 60:
            dates.append((ts + pd.Timedelta(days=1)).date().isoformat())
        elif m < 17 * 60:
            dates.append(ts.date().isoformat())
        else:
            dates.append(None)
    bars["trading_date"] = dates
    return bars[bars.trading_date.notna()].sort_values("_utc").reset_index(drop=True)


def confirmed_pivots(pre, left=None, right=None):
    left = LEFT if left is None else left
    right = RIGHT if right is None else right
    highs = pd.to_numeric(pre.high).tolist()
    lows = pd.to_numeric(pre.low).tolist()
    found = []
    for i in range(left, len(pre) - right):
        hw = highs[i-left:i+right+1]
        lw = lows[i-left:i+right+1]
        if highs[i] == max(hw) and hw.count(highs[i]) == 1:
            found.append(("session_pivot_high", highs[i], i, i + right, "pivot"))
        if lows[i] == min(lw) and lw.count(lows[i]) == 1:
            found.append(("session_pivot_low", lows[i], i, i + right, "pivot"))
    return found


def window_bounds(event):
    day = pd.Timestamp(str(event.trading_date)).date()
    if event.window == "asia_0800_0930":
        return (pd.Timestamp(f"{day} 08:00", tz="America/New_York").tz_convert("UTC"),
                pd.Timestamp(f"{day} 09:30", tz="America/New_York").tz_convert("UTC"))
    if event.window == "ny_am_0930_1100":
        return (pd.Timestamp(f"{day} 09:30", tz="America/New_York").tz_convert("UTC"),
                pd.Timestamp(f"{day} 11:00", tz="America/New_York").tz_convert("UTC"))
    raise ValueError(f"Unsupported strategy window: {event.window}")


def _truth(value):
    return str(value).strip().lower() in ("true", "1", "1.0")


def candidate_levels(event, all_bars, *, pivot_width=None, decision_only=False):
    left, right = (LEFT, RIGHT) if pivot_width is None else (pivot_width, pivot_width)
    if left < 1 or right < 1:
        raise ValueError('pivot widths must be positive')
    event_time = aware(event.ifvg_available_at, "ifvg_available_at")
    session = all_bars[all_bars.trading_date.astype(str) == str(event.trading_date)].copy()
    session = session[session._utc < event_time].sort_values("_utc").reset_index(drop=True)
    start, end = window_bounds(event)
    window = all_bars[(all_bars.trading_date.astype(str) == str(event.trading_date)) &
                      (all_bars._utc >= start) & (all_bars._utc < end)].sort_values("_utc").reset_index(drop=True)
    pre_window = window[window._utc < event_time].reset_index(drop=True)
    post = window[window._utc >= event_time].reset_index(drop=True)
    if len(session) < left + right + 2 or pre_window.empty or (post.empty and not decision_only):
        return [], session, post
    direction = int(event.structural_ifvg_direction)
    if direction not in (-1, 1):
        raise ValueError("structural_ifvg_direction must be -1 or +1")
    last_price = float(session.iloc[-1].close)
    entry = float(event.inversion_close)
    levels = []

    def add(kind, price, source, already_swept=False):
        if pd.isna(price) or already_swept:
            return
        price = float(price)
        if direction == 1 and (price <= last_price + TICK or price <= entry):
            return
        if direction == -1 and (price >= last_price - TICK or price >= entry):
            return
        levels.append({"target_proxy_type": kind, "target_proxy_price": price,
                       "target_proxy_source": str(source),
                       "target_proxy_distance_points": abs(price-entry),
                       "target_proxy_direction": direction})

    # Completed previous-day/week levels, accepted only when not already swept
    # between the Globex session open and the IFVG availability timestamp.
    for field, complete_field, kind, side in (
        ("prev_day_high", "prev_day_complete", "prev_day_high", 1),
        ("prev_day_low", "prev_day_complete", "prev_day_low", -1),
        ("prev_week_high", "prev_week_complete", "prev_week_high", 1),
        ("prev_week_low", "prev_week_complete", "prev_week_low", -1),
    ):
        if direction != side or not _truth(getattr(event, complete_field, False)):
            continue
        price = getattr(event, field, float("nan"))
        swept = ((pd.to_numeric(session.high) >= float(price)).any() if side == 1 and pd.notna(price)
                 else (pd.to_numeric(session.low) <= float(price)).any() if pd.notna(price)
                 else True)
        add(kind, price, "completed_prior_period_context", swept)

    # Confirmed pivots may come from any earlier part of the current Globex session.
    pivots = confirmed_pivots(session, left, right)
    for kind, price, pivot_i, confirmed_i, _ in pivots:
        relevant = (direction == 1 and kind == "session_pivot_high") or (direction == -1 and kind == "session_pivot_low")
        if not relevant:
            continue
        later = session.iloc[confirmed_i+1:]
        swept = ((pd.to_numeric(later.high) >= price).any() if direction == 1
                 else (pd.to_numeric(later.low) <= price).any())
        add(kind, price, session.iloc[pivot_i].timestamp_local, swept)

    # Opening-range levels are tied to the selected strategy window, not Globex open.
    for minutes in (5, 15):
        if len(pre_window) < minutes:
            continue
        opening = pre_window.iloc[:minutes]
        after_opening = pre_window.iloc[minutes:]
        if direction == 1:
            price = float(opening.high.max())
            swept = (pd.to_numeric(after_opening.high) >= price).any()
            kind = f"unswept_{minutes}m_opening_range_high"
        else:
            price = float(opening.low.min())
            swept = (pd.to_numeric(after_opening.low) <= price).any()
            kind = f"unswept_{minutes}m_opening_range_low"
        add(kind, price, opening.iloc[-1].timestamp_local, swept)

    # De-duplicate identical tick levels while preserving the nearest semantic label.
    unique = {}
    for level in levels:
        key = round(level["target_proxy_price"] / TICK)
        if key not in unique or level["target_proxy_distance_points"] < unique[key]["target_proxy_distance_points"]:
            unique[key] = level
    return sorted(unique.values(), key=lambda x: x["target_proxy_distance_points"]), session, post


def build_target_research(events, bars):
    rows = []
    for _, event in events.iterrows():
        levels, pre_session, post = candidate_levels(event, bars)
        if not levels:
            rows.append({"event_id": event.event_id, "target_research_status": "no_eligible_full_session_target"})
            continue
        chosen = levels[0]
        direction = int(event.structural_ifvg_direction)
        mask = (pd.to_numeric(post.high) >= chosen["target_proxy_price"] if direction == 1
                else pd.to_numeric(post.low) <= chosen["target_proxy_price"])
        touched = bool(mask.any())
        first = post.loc[mask].iloc[0].timestamp_local if touched else None
        if touched:
            latency_lower, latency_upper = touch_latency_interval(event.ifvg_available_at, first, bar_minutes=1)
            first_bar_end = (pd.Timestamp(first) + pd.Timedelta(minutes=1)).isoformat()
        else:
            latency_lower, latency_upper, first_bar_end = None, None, None
        rows.append({"event_id": event.event_id, "trading_date": event.trading_date,
                     "window": event.window, "direction": direction,
                     "entry_proxy": float(event.inversion_close), **chosen,
                     "eligible_target_count": len(levels),
                     "target_proxy_touched_within_strategy_window": touched,
                     "first_target_touch": first, "first_target_touch_bar_end": first_bar_end,
                     "minutes_to_target_touch": latency_lower,
                     "minutes_to_target_touch_lower_bound": latency_lower,
                     "minutes_to_target_touch_upper_bound_exclusive": latency_upper,
                     "target_touch_time_precision": "1m_bar_interval_not_intrabar_timestamp" if touched else None,
                     "bars_after_ifvg_in_window": len(post),
                     "full_globex_pre_event_bars": len(pre_session),
                     "all_candidate_levels": json.dumps(levels),
                     "target_research_status": "eligible_full_session_target", "status": "research_proxy_only_not_trade"})
    return pd.DataFrame(rows)


def main():
    events = pd.read_csv(REPORTS / "fede_b2026_event_review_candidates_132.csv")
    bars = load_full_session_bars()
    result = build_target_research(events, bars)
    csv_path = REPORTS / "fede_b2026_full_session_target_research_132.csv"
    json_path = REPORTS / "fede_b2026_full_session_target_research_132.json"
    result.to_csv(csv_path, index=False)
    measured = result[result.target_research_status != "no_eligible_full_session_target"]
    summary = {"status": "exploratory_full_globex_target_research_not_backtest",
               "events": len(result), "eligible": len(measured),
               "targets_touched_in_strategy_window": int(measured.target_proxy_touched_within_strategy_window.sum()) if len(measured) else 0,
               "touch_fraction_not_win_rate": float(measured.target_proxy_touched_within_strategy_window.mean()) if len(measured) else None,
               "median_target_distance_points": float(measured.target_proxy_distance_points.median()) if len(measured) else None,
               "target_types": sorted(measured.target_proxy_type.unique().tolist()) if len(measured) else [],
               "source_rows": len(bars), "source_trading_dates": int(bars.trading_date.nunique()),
               "touch_time_precision": "first target touch is localized to a 1m OHLC bar interval [lower, upper); exact intrabar timestamp is unavailable",
               "limitations": ["targets are exploratory proxies, not verified Fede rules", "touches are not trades or wins",
                               "no entry fills, stop, spread, commissions, slippage or R multiple",
                               "OHLCV has no aggressor side, BBO or depth", "events may overlap and are not independent",
                               "first-touch time is a 1m bar interval, not an exact intrabar timestamp"],
               "output": str(csv_path.relative_to(ROOT))}
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if len(measured):
        print(measured[["trading_date", "window", "target_proxy_type", "target_proxy_price",
                        "target_proxy_distance_points", "target_proxy_touched_within_strategy_window"]].to_string(index=False))

if __name__ == "__main__":
    main()
