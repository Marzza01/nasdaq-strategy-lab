"""Causal ORB path observations; separates range-edge and profile retests."""
from pathlib import Path
import json
import pandas as pd

from fabio_anchored_profiles import prepare
from fabio_opening_range_review import DURATIONS, opening_review
from fabio_orderflow_features import NY, TICK_SIZE, effort_result

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "reports" / "fabio_orb_path_audit_2026-12-04.json"
LEVELS = ("poc", "val", "vah")


def _event(row, level_name=None, level_price=None, bars=None):
    stamp = pd.Timestamp(row.ts).tz_convert(NY)
    minute_start = stamp.floor("min")
    minute = None
    if bars is not None and minute_start in bars.index:
        b = bars.loc[minute_start]
        move_ticks = (float(b.close) - float(b.open)) / TICK_SIZE
        minute = {
            "minute_start_et": minute_start.isoformat(),
            "bar_available_et": (minute_start + pd.Timedelta(minutes=1)).isoformat(),
            "open": float(b.open), "high": float(b.high), "low": float(b.low),
            "close": float(b.close), "volume": int(b.volume),
            "bid_executed_volume": int(b.bid), "ask_executed_volume": int(b.ask),
            "delta": int(b.delta), "price_change_ticks": float(move_ticks),
            "effort_result_descriptor": effort_result(int(b.delta), move_ticks),
            "includes_prints_before_event": True,
            "includes_prints_after_event": True,
            "is_source_rule_or_trade_signal": False,
        }
    return {
        "timestamp_et": stamp.tz_convert(NY).isoformat(),
        "price": float(row.price), "level_name": level_name,
        "level_price": float(level_price) if level_price is not None else None,
        "completed_minute_observation": minute,
    }


def _first_event(frame, mask, bars, level_name=None, level_price=None):
    selected = frame.loc[mask]
    if selected.empty:
        return None
    return _event(selected.iloc[0], level_name, level_price, bars)


def audit_opening_path(raw: pd.DataFrame, session_date: str, minutes: int, as_of: str) -> dict:
    """Measure distinct ORB/profile retest locations without creating a setup.

    Model 1 descriptions mention a profile reload area and example VAL
    invalidation; Model 2 describes a range breakout/pullback with aggression
    and result. This audit measures exact level crossings and the range edge
    separately. It does not infer a tolerance band, acceptance rule, trigger,
    stop, target, protection, or probability.
    """
    if minutes not in DURATIONS:
        raise ValueError(f"minutes must be one of {DURATIONS}")
    cutoff = pd.Timestamp(as_of)
    if cutoff.tzinfo is None or cutoff.utcoffset() is None:
        raise ValueError("as_of must be timezone-aware")
    cutoff = cutoff.tz_convert(NY)
    date = pd.Timestamp(session_date).date()
    opening = opening_review(raw, str(date), minutes, cutoff.isoformat())
    x = prepare(raw)
    start = pd.Timestamp(f"{date} 09:30", tz=NY)
    end = start + pd.Timedelta(minutes=minutes)
    session = x.loc[(x.ts >= start) & (x.ts < cutoff)].copy()
    session["ts_et"] = session.ts.dt.tz_convert(NY)
    post = session.loc[session.ts_et >= end].copy()
    post = post.sort_values("ts", kind="stable").reset_index(drop=True)

    directional = {}
    if not post.empty:
        minute_index = post.ts_et.dt.floor("min")
        bars = post.assign(minute_start_et=minute_index).groupby(
            "minute_start_et", sort=True
        ).agg(
            open=("price", "first"), high=("price", "max"), low=("price", "min"),
            close=("price", "last"), volume=("volume", "sum"),
            bid=("bid_sz", "sum"), ask=("ask_sz", "sum"),
        )
        bars["delta"] = bars.ask - bars.bid
        bars.index = pd.DatetimeIndex(bars.index).tz_convert(NY)
        bars = bars.loc[bars.index + pd.Timedelta(minutes=1) <= cutoff]
        high, low = float(opening["high"]), float(opening["low"])
        for direction, breakout_mask, retest_mask in (
            ("bullish", post.price > high, post.price <= high),
            ("bearish", post.price < low, post.price >= low),
        ):
            breakout_rows = post.loc[breakout_mask]
            if breakout_rows.empty:
                directional[direction] = {
                    "first_breakout": None, "first_range_edge_return": None,
                    "first_profile_level_crossings": {k: None for k in LEVELS},
                    "breakout_then_boundary_return_observed": False,
                }
                continue
            breakout = breakout_rows.iloc[0]
            after = post.loc[post.ts > breakout.ts]
            boundary = _first_event(
                after, retest_mask.loc[after.index], bars, "opening_range_edge",
                high if direction == "bullish" else low,
            )
            if boundary is not None:
                boundary_time = pd.Timestamp(boundary["timestamp_et"])
                breakout_time = pd.Timestamp(breakout.ts).tz_convert(NY)
                boundary["seconds_after_breakout"] = (boundary_time - breakout_time).total_seconds()
                boundary["same_minute_as_breakout"] = boundary_time.floor("min") == breakout_time.floor("min")
                boundary["source_qualified_retest"] = False
            level_events = {}
            for level_name in LEVELS:
                level_price = float(opening[level_name])
                mask = after.price <= level_price if direction == "bullish" else after.price >= level_price
                level_events[level_name] = _first_event(
                    after, mask, bars, level_name, level_price
                )
            directional[direction] = {
                "first_breakout": _event(breakout, bars=bars),
                "first_range_edge_return": boundary,
                "first_profile_level_crossings": level_events,
                "breakout_then_boundary_return_observed": boundary is not None,
            }
    else:
        directional = {
            direction: {
                "first_breakout": None, "first_range_edge_return": None,
                "first_profile_level_crossings": {k: None for k in LEVELS},
                "breakout_then_boundary_return_observed": False,
            }
            for direction in ("bullish", "bearish")
        }

    return {
        "status": "causal_orb_path_observation_only",
        "symbol": opening["symbol"], "session_date": str(date),
        "opening_range_minutes": minutes, "range_start_et": opening["start_et"],
        "range_available_et": opening["available_et"], "as_of_et": opening["as_of_et"],
        "opening_range": {
            "high": opening["high"], "low": opening["low"],
            "mid": opening["mid"], "range_points": opening["range_points"],
        },
        "opening_profile": {
            "poc": opening["poc"], "val": opening["val"], "vah": opening["vah"],
            "volume": opening["volume"], "delta": opening["delta"],
            "profile_fraction": 0.68,
        },
        "directional_path_observations": directional,
        "model_separation": {
            "model_1_profile_reload": (
                "Exact POC/VAL/VAH crossings are location observations; "
                "no near-tolerance band or entry rule is inferred."
            ),
            "model_2_breakout_retest": (
                "First print beyond the opening-range edge and first later boundary return "
                "are separate from profile crossings; no source-defined acceptance "
                "or retest-qualification rule is inferred."
            ),
            "orderflow": (
                "Completed one-minute tape-bar delta and price response are raw "
                "descriptors only; no proprietary absorption or acceptance label."
            ),
        },
        "limits": [
            "The 1-minute aggregation is an engineering observation, not a source-confirmed candle duration.",
            "The exact Model 1 reload band and candle invalidation boundary remain unresolved.",
            "The Model 2 aggression/result threshold and acceptance/retest rule remain unresolved.",
            "IVB statistical protection/projection and probability formula are not reconstructed.",
            "No signal, trade, stop, target, P&L, backtest result or live order is generated.",
        ],
        "eligible_for_trade_signal": False, "eligible_for_backtest": False,
        "live_authorized": False,
    }


def build_sample_report() -> dict:
    from fabio_executed_footprint import SAMPLE
    raw = pd.read_parquet(SAMPLE / "NQZ6_2026-11-09_ticks.parquet")
    rows = [
        audit_opening_path(raw, "2026-11-09", minutes, "2026-11-09T11:00:00-05:00")
        for minutes in DURATIONS
    ]
    return {
        "status": "one_session_causal_path_observation_not_strategy_validation",
        "sample_file": "data/sample/es-nq-tick-sample-2026-11-09/NQZ6_2026-11-09_ticks.parquet",
        "rows": rows,
        "sample_limitations": [
            "One NQ contract/session only; no multi-session inference.",
            "Sample source and contract roll are not a verified Fabio original backtest.",
            "No proprietary IVB output or author-adjudicated chart is available.",
        ],
    }


def main():
    report = build_sample_report()
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for row in report["rows"]:
        print(json.dumps({
            "minutes": row["opening_range_minutes"],
            "range": row["opening_range"], "poc_val_vah": row["opening_profile"],
            "paths": row["directional_path_observations"],
        }, ensure_ascii=False))
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
