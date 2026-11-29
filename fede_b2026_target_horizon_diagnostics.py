"""Per-family and time-horizon diagnostics for Fede B-2026 targets; not a backtest."""
from pathlib import Path
import json
import pandas as pd
from fede_b2026_full_session_targets import load_full_session_bars, candidate_levels, aware, touch_latency_interval

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
HORIZONS = {"5m": 5, "15m": 15, "30m": 30, "window_close": None}


def build_diagnostics(events, bars):
    rows = []
    for _, event in events.iterrows():
        levels, _, post = candidate_levels(event, bars)
        if post.empty or not levels:
            continue
        event_time = aware(event.ifvg_available_at, "ifvg_available_at")
        direction = int(event.structural_ifvg_direction)
        for level in levels:
            price = float(level["target_proxy_price"])
            row = {"event_id": event.event_id, "trading_date": event.trading_date,
                   "window": event.window, "direction": direction, **level}
            for name, minutes in HORIZONS.items():
                horizon = post if minutes is None else post[post._utc < event_time + pd.Timedelta(minutes=minutes)]
                if horizon.empty:
                    row[f"touch_{name}"] = False
                    row[f"minutes_to_touch_{name}"] = None
                    row[f"minutes_to_touch_{name}_upper_bound_exclusive"] = None
                    row[f"first_touch_bar_start_{name}"] = None
                    row[f"first_touch_bar_end_{name}"] = None
                    continue
                hit_mask = (pd.to_numeric(horizon.high) >= price if direction == 1
                            else pd.to_numeric(horizon.low) <= price)
                hit = bool(hit_mask.any())
                row[f"touch_{name}"] = hit
                first = horizon.loc[hit_mask].iloc[0] if hit else None
                if first is not None:
                    lower, upper = touch_latency_interval(event_time, first.timestamp_local, bar_minutes=1)
                    row[f"minutes_to_touch_{name}"] = lower
                    row[f"minutes_to_touch_{name}_upper_bound_exclusive"] = upper
                    row[f"first_touch_bar_start_{name}"] = pd.Timestamp(first.timestamp_local).isoformat()
                    row[f"first_touch_bar_end_{name}"] = (pd.Timestamp(first.timestamp_local) + pd.Timedelta(minutes=1)).isoformat()
                else:
                    row[f"minutes_to_touch_{name}"] = None
                    row[f"minutes_to_touch_{name}_upper_bound_exclusive"] = None
                    row[f"first_touch_bar_start_{name}"] = None
                    row[f"first_touch_bar_end_{name}"] = None
            rows.append(row)
    return pd.DataFrame(rows)


def summarize(frame):
    result = []
    for kind, group in frame.groupby("target_proxy_type", dropna=False):
        item = {"target_type": kind, "candidate_levels": int(len(group)),
                "unique_events": int(group.event_id.nunique()),
                "median_distance_points": float(group.target_proxy_distance_points.median())}
        for horizon in HORIZONS:
            item[f"touches_{horizon}"] = int(group[f"touch_{horizon}"].sum())
            item[f"touch_fraction_{horizon}_candidate_levels_not_win_rate"] = float(group[f"touch_{horizon}"].mean())
            per_event = group.groupby("event_id")[f"touch_{horizon}"].any()
            item[f"events_touched_{horizon}"] = int(per_event.sum())
            item[f"event_touch_fraction_{horizon}_not_win_rate"] = float(per_event.mean())
        result.append(item)
    if not result:
        return pd.DataFrame(columns=["target_type", "candidate_levels", "unique_events"])
    return pd.DataFrame(result).sort_values(["unique_events", "candidate_levels"], ascending=False)


def main():
    events = pd.read_csv(REPORTS / "fede_b2026_event_review_candidates_132.csv")
    bars = load_full_session_bars()
    levels = build_diagnostics(events, bars)
    summary = summarize(levels)
    levels_path = REPORTS / "fede_b2026_target_family_horizons_132.csv"
    summary_path = REPORTS / "fede_b2026_target_family_horizons_summary_132.csv"
    meta_path = REPORTS / "fede_b2026_target_family_horizons_132.json"
    levels.to_csv(levels_path, index=False)
    summary.to_csv(summary_path, index=False)
    meta = {"status": "exploratory_target_reachability_not_backtest",
            "events": int(events.event_id.nunique()), "candidate_level_rows": int(len(levels)),
            "target_families": summary.target_type.tolist(),
            "horizons_minutes": {"5m": 5, "15m": 15, "30m": 30, "window_close": "strategy window end"},
            "touch_time_precision": "first touch is localized to a 1m OHLC bar interval [lower, upper); exact intrabar timestamp is unavailable",
            "warning": "Each row is a candidate target level, not an independent trade. A touch is not a win, fill, or PnL. Candidate events overlap. Target families are exploratory proxies, not verified Fede rules.",
            "outputs": [str(levels_path.relative_to(ROOT)), str(summary_path.relative_to(ROOT))]}
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(meta_path.read_text(encoding="utf-8"))
    print(summary.to_string(index=False))

if __name__ == "__main__":
    main()
