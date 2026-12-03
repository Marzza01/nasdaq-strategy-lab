"""Causal level-history descriptors; never a sweep validity or trade gate."""
from pathlib import Path
from datetime import timedelta

import pandas as pd

from fede_full_session_data import load_symbol, session_open_for
from fede_b2026_priority_chronology_audit import parse_ts

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "reports/fede_b2026_liquidity_history_audit_2026-12-03.csv"


def high_side(name):
    if name not in {"prev_day_high", "prev_week_high", "prev_day_low", "prev_week_low"}:
        raise ValueError(f"unknown reference level: {name}")
    return name.endswith("high")


def beyond(bars, level, high, *, inclusive=False):
    if high:
        return bars.high.ge(level) if inclusive else bars.high.gt(level)
    return bars.low.le(level) if inclusive else bars.low.lt(level)


def first_available(bars, mask):
    hits = bars.index[mask]
    return (hits[0] + pd.Timedelta(minutes=1)).isoformat() if len(hits) else ""


def describe(session, earlier_week, row):
    pen, reclaim, cutoff = (parse_ts(row[k]) for k in (
        "penetration_available_at_et", "reclaim_available_at_et", "ifvg_available_at_et"))
    day = pd.Timestamp(row["trading_date"]).date()
    start = session_open_for(day)
    if not start < pen <= reclaim < cutoff:
        raise ValueError("invalid event chronology")
    closed = session.loc[(session.index >= start) & (session.index < cutoff)]
    if not closed.index.equals(pd.date_range(start, cutoff, freq="min", inclusive="left")):
        raise ValueError("incomplete session history")
    before = closed.loc[closed.index < pen - pd.Timedelta(minutes=1)]
    after = closed.loc[closed.index >= reclaim]
    high = high_side(row["level_name"])
    target_high = high_side(row["candidate_target_name_proxy"])
    level, target = float(row["level_price"]), float(row["candidate_target_price_proxy"])
    reached = beyond(closed, target, target_high, inclusive=True)
    prior = beyond(before, level, high)
    week_start = session_open_for(day - timedelta(days=day.weekday()))
    earlier = earlier_week.loc[(earlier_week.index >= week_start) & (earlier_week.index < start)]
    is_week = row["level_name"].startswith("prev_week")
    prior_close = before.close.gt(level) if high else before.close.lt(level)
    after_close = after.close.gt(level) if high else after.close.lt(level)
    last = closed.close.iloc[-1]
    return {
        "event_id": row["event_id"], "sweep_group_id": row["sweep_group_id"],
        "trading_date": row["trading_date"], "decision_et": cutoff.isoformat(),
        "ifvg_tf": row["ifvg_timeframe_minutes"], "level_name": row["level_name"],
        "level_price": level, "session_open": closed.open.iloc[0],
        "prior_session_minutes": len(before), "prior_strict_beyond_minutes": int(prior.sum()),
        "prior_close_beyond_minutes": int(prior_close.sum()),
        "first_prior_beyond_available_et": first_available(before, prior),
        "earlier_week_observed_minutes": len(earlier) if is_week else None,
        "earlier_week_strict_beyond_minutes": int(beyond(earlier, level, high).sum()) if is_week else None,
        "post_reclaim_close_beyond_minutes": int(after_close.sum()),
        "decision_close": last, "decision_close_beyond_swept_level": bool(last > level if high else last < level),
        "target_proxy": row["candidate_target_name_proxy"], "target_price": target,
        "target_reached_minutes_through_decision": int(reached.sum()),
        "first_target_reached_available_et": first_available(closed, reached),
        "manual_review_required": True, "eligible_for_trade_signal": False,
        "eligible_for_backtest": False,
    }


def build_audit():
    chronology = pd.read_csv(ROOT / "reports/fede_b2026_priority_chronology_audit_2026-11-30.csv")
    minute, _ = load_symbol("MNQ")
    minute = minute.set_index("timestamp_local")[["open", "high", "low", "close"]]
    rows = [describe(minute, minute, r) for r in chronology.to_dict("records")]
    result = pd.DataFrame(rows)
    if len(result) != 7 or result.event_id.nunique() != 7 or result.sweep_group_id.nunique() != 6:
        raise ValueError("unexpected priority cohort identities")
    return result


if __name__ == "__main__":
    result = build_audit()
    result.to_csv(OUTPUT, index=False, lineterminator="\n")
    print(result[["trading_date", "ifvg_tf", "prior_strict_beyond_minutes",
                  "earlier_week_strict_beyond_minutes", "post_reclaim_close_beyond_minutes",
                  "decision_close_beyond_swept_level", "target_reached_minutes_through_decision"]].to_string(index=False))
