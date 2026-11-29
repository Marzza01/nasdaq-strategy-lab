"""Research alternative liquidity target proxies using only pre-IFVG information.

These are exploratory engineering heuristics, not claims about Fede's exact target rules.
"""
from pathlib import Path
import json
import pandas as pd
from fede_b2026_full_session_targets import touch_latency_interval

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
DERIVED = ROOT / "data" / "derived" / "fede_full_session"
TOLERANCE = 0.50
PIVOT_LEFT = 2
PIVOT_RIGHT = 2


def aware(value, field):
    stamp = pd.Timestamp(value)
    if stamp.tzinfo is None:
        raise ValueError(f"{field} must be timezone-aware")
    return stamp.tz_convert("UTC")


def confirmed_pivots(pre):
    rows = []
    highs = pd.to_numeric(pre.high, errors="raise").tolist()
    lows = pd.to_numeric(pre.low, errors="raise").tolist()
    for i in range(PIVOT_LEFT, len(pre) - PIVOT_RIGHT):
        hwin = highs[i-PIVOT_LEFT:i+PIVOT_RIGHT+1]
        lwin = lows[i-PIVOT_LEFT:i+PIVOT_RIGHT+1]
        if highs[i] == max(hwin) and hwin.count(highs[i]) == 1:
            rows.append({"kind": "pivot_high", "price": highs[i], "pivot_index": i,
                         "confirmed_index": i + PIVOT_RIGHT})
        if lows[i] == min(lwin) and lwin.count(lows[i]) == 1:
            rows.append({"kind": "pivot_low", "price": lows[i], "pivot_index": i,
                         "confirmed_index": i + PIVOT_RIGHT})
    return rows


def candidate_levels(event, all_bars):
    event_time = aware(event.ifvg_available_at, "ifvg_available_at")
    day = all_bars[all_bars.trading_date.astype(str) == str(event.trading_date)].copy()
    day["_utc"] = pd.to_datetime(day.timestamp_local, utc=True)
    day_pre = day[day._utc < event_time].sort_values("_utc")
    window = day[day.window == event.window].sort_values("_utc").reset_index(drop=True)
    pre = window[window._utc < event_time].reset_index(drop=True)
    post = window[window._utc >= event_time].reset_index(drop=True)
    if len(pre) < 6 or post.empty:
        return [], pre, post
    direction = int(event.structural_ifvg_direction)
    if direction not in (-1, 1):
        raise ValueError("structural_ifvg_direction must be -1 or +1")
    last_price = float(pre.iloc[-1].close)
    entry = float(event.inversion_close)
    levels = []

    def add(kind, price, source_time):
        price = float(price)
        if direction == 1 and (price <= last_price + .25 or price <= entry):
            return
        if direction == -1 and (price >= last_price - .25 or price >= entry):
            return
        levels.append({"target_proxy_type": kind, "target_proxy_price": price,
                       "target_proxy_source_time": str(source_time),
                       "target_proxy_distance_points": abs(price-entry),
                       "target_proxy_direction": direction})

    # PDH/PDL/PWH/PWL are deliberately excluded here: the 1m MNQ source used
    # for this review contains only the two strategy windows, not full Globex
    # bars from the prior evening. Their overnight sweep status cannot be proven.

    pivots = confirmed_pivots(pre)
    for pivot in pivots:
        k, price = pivot["confirmed_index"], pivot["price"]
        later = pre.iloc[k+1:]
        if pivot["kind"] == "pivot_high":
            breached = (pd.to_numeric(later.high) > price + .25).any()
            relevant = direction == 1
        else:
            breached = (pd.to_numeric(later.low) < price - .25).any()
            relevant = direction == -1
        if not breached and relevant:
            add("unswept_" + pivot["kind"], price, pre.iloc[k].timestamp_local)

    # Equal highs/lows: confirmed pivots clustered within two MNQ ticks.
    for kind in ("pivot_high", "pivot_low"):
        selected = [x for x in pivots if x["kind"] == kind]
        for pivot in selected:
            cluster = [x for x in selected if abs(x["price"] - pivot["price"]) <= TOLERANCE]
            if len(cluster) < 2:
                continue
            level = sum(x["price"] for x in cluster) / len(cluster)
            after_confirm = pre.iloc[min(x["confirmed_index"] for x in cluster)+1:]
            breached = ((pd.to_numeric(after_confirm.high) > level + .25).any() if kind == "pivot_high"
                        else (pd.to_numeric(after_confirm.low) < level - .25).any())
            if not breached and ((direction == 1 and kind == "pivot_high")
                                 or (direction == -1 and kind == "pivot_low")):
                add("equal_" + kind, level, "confirmed_pivot_cluster")
                break

    # Opening range candidates only if the range completed and remains unswept.
    for minutes in (5, 15):
        if len(pre) <= minutes:
            continue
        opening, after = pre.iloc[:minutes], pre.iloc[minutes:]
        if direction == 1:
            price = float(opening.high.max())
            breached = (pd.to_numeric(after.high) > price + .25).any()
            kind = f"unswept_{minutes}m_opening_range_high"
        else:
            price = float(opening.low.min())
            breached = (pd.to_numeric(after.low) < price - .25).any()
            kind = f"unswept_{minutes}m_opening_range_low"
        if not breached:
            add(kind, price, opening.iloc[-1].timestamp_local)

    unique = {}
    for level in levels:
        key = round(level["target_proxy_price"] / .25)
        if key not in unique or level["target_proxy_distance_points"] < unique[key]["target_proxy_distance_points"]:
            unique[key] = level
    return sorted(unique.values(), key=lambda x: x["target_proxy_distance_points"]), pre, post


def build_target_research(events, bars):
    rows = []
    for _, event in events.iterrows():
        levels, pre, post = candidate_levels(event, bars)
        if not levels:
            rows.append({"event_id": event.event_id, "target_research_status": "no_eligible_pre_event_target"})
            continue
        chosen = levels[0]
        direction = int(event.structural_ifvg_direction)
        touched = ((pd.to_numeric(post.high) >= chosen["target_proxy_price"]).any()
                   if direction == 1 else
                   (pd.to_numeric(post.low) <= chosen["target_proxy_price"]).any())
        first = None
        elapsed_minutes = None
        elapsed_upper = None
        first_bar_end = None
        if touched:
            mask = (pd.to_numeric(post.high) >= chosen["target_proxy_price"] if direction == 1
                    else pd.to_numeric(post.low) <= chosen["target_proxy_price"])
            first = post.loc[mask].iloc[0].timestamp_local
            elapsed_minutes, elapsed_upper = touch_latency_interval(event.ifvg_available_at, first, bar_minutes=1)
            first_bar_end = (pd.Timestamp(first) + pd.Timedelta(minutes=1)).isoformat()
        rows.append({
            "event_id": event.event_id, "trading_date": event.trading_date,
            "window": event.window, "candidate_timeframe_minutes": event.candidate_timeframe_minutes,
            "direction": direction, "entry_proxy": float(event.inversion_close),
            **chosen, "eligible_target_count": len(levels),
            "target_proxy_touched_after_ifvg": bool(touched),
            "first_target_touch_after_ifvg": first,
            "first_target_touch_bar_end": first_bar_end,
            "minutes_to_target_proxy_touch": elapsed_minutes,
            "minutes_to_target_proxy_touch_lower_bound": elapsed_minutes,
            "minutes_to_target_proxy_touch_upper_bound_exclusive": elapsed_upper,
            "target_touch_time_precision": "1m_bar_interval_not_intrabar_timestamp" if touched else None,
            "target_touched_within_5m": bool(touched and elapsed_minutes <= 5),
            "target_touched_within_10m": bool(touched and elapsed_minutes <= 10),
            "target_touched_within_15m": bool(touched and elapsed_minutes <= 15),
            "target_touched_within_30m": bool(touched and elapsed_minutes <= 30),
            "post_ifvg_bars": len(post),
            "status": "research_proxy_only_not_trade",
            "all_candidate_levels": json.dumps(levels),
        })
    return pd.DataFrame(rows)


def main():
    events = pd.read_csv(REPORTS / "fede_b2026_event_review_candidates_132.csv")
    bars = pd.read_parquet(DERIVED / "MNQ_2026_window_bars.parquet")
    result = build_target_research(events, bars)
    out = REPORTS / "fede_b2026_alternative_liquidity_targets_132.csv"
    result.to_csv(out, index=False)
    measured = result[result.target_research_status != "no_eligible_pre_event_target"]
    summary = {
        "status": "exploratory_target_proxy_research_not_backtest",
        "candidate_events": len(result),
        "events_with_eligible_targets": len(measured),
        "events_without_eligible_targets": int((result.target_research_status == "no_eligible_pre_event_target").sum()),
        "nearest_candidate_target_touched": int(measured.target_proxy_touched_after_ifvg.sum()) if len(measured) else 0,
        "touch_fraction_not_win_rate": float(measured.target_proxy_touched_after_ifvg.mean()) if len(measured) else None,
        "touches_within_5m": int(measured.target_touched_within_5m.sum()) if len(measured) else 0,
        "touches_within_10m": int(measured.target_touched_within_10m.sum()) if len(measured) else 0,
        "touches_within_15m": int(measured.target_touched_within_15m.sum()) if len(measured) else 0,
        "touches_within_30m": int(measured.target_touched_within_30m.sum()) if len(measured) else 0,
        "median_target_distance_points": float(measured.target_proxy_distance_points.median()) if len(measured) else None,
        "median_eligible_targets_per_event": float(measured.eligible_target_count.median()) if len(measured) else None,
        "touch_time_precision": "first touch is localized to a 1m OHLC bar interval [lower, upper); exact intrabar timestamp is unavailable",
        "heuristics": ["confirmed 2-left/2-right pivots", "equal pivot pools within 0.50 MNQ points",
                       "unswept 5m/15m opening range extremes"],
        "limitations": ["heuristic levels are not confirmed Fede targets",
                        "pivot confirmation uses only bars closed before IFVG availability",
                        "PDH/PDL/PWH/PWL excluded because full overnight MNQ history is unavailable",
                        "no stop, fills, spread, fees, slippage, R multiple or trade selection",
                        "overlapping candidates may describe the same move"],
        "output": str(out.relative_to(ROOT)),
    }
    (REPORTS / "fede_b2026_alternative_liquidity_targets_132.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if len(measured):
        print(measured[["trading_date", "window", "candidate_timeframe_minutes",
                        "target_proxy_type", "target_proxy_price", "target_proxy_distance_points",
                        "eligible_target_count", "target_proxy_touched_after_ifvg"]].to_string(index=False))


if __name__ == "__main__":
    main()
