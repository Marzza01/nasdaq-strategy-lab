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


def _first_completed_minute_acceptance(bars, boundary, direction):
    """Return first completed 1m close outside the range; engineering proxy only."""
    mask = bars.close > boundary if direction == "bullish" else bars.close < boundary
    accepted = bars.loc[mask]
    if accepted.empty:
        return None
    minute_start = pd.Timestamp(accepted.index[0]).tz_convert(NY)
    row = accepted.iloc[0]
    available = minute_start + pd.Timedelta(minutes=1)
    return {
        "minute_start_et": minute_start.isoformat(),
        "bar_available_et": available.isoformat(),
        "open": float(row.open), "high": float(row.high),
        "low": float(row.low), "close": float(row.close),
        "volume": int(row.volume), "bid_executed_volume": int(row.bid),
        "ask_executed_volume": int(row.ask), "delta": int(row.delta),
        "price_change_ticks": float((row.close - row.open) / TICK_SIZE),
        "is_source_confirmed_candle_duration": False,
        "is_source_rule_or_trade_signal": False,
    }


def _first_tick_in_band(frame, lower, upper, after_timestamp, bars, level_name):
    selected = frame.loc[
        (frame.ts > after_timestamp)
        & (frame.price >= lower)
        & (frame.price <= upper)
    ]
    if selected.empty:
        return None
    return _event(selected.iloc[0], level_name, None, bars)


def _first_completed_minute_close_below_level(bars, level, after_timestamp):
    """Report a completed 1m close below a reference; never label it as a source stop."""
    available = bars.index + pd.Timedelta(minutes=1)
    after = pd.Timestamp(after_timestamp).tz_convert(NY)
    mask = (available > after) & (bars.close < level)
    selected = bars.loc[mask]
    if selected.empty:
        return None
    minute_start = pd.Timestamp(selected.index[0]).tz_convert(NY)
    row = selected.iloc[0]
    return {
        "minute_start_et": minute_start.isoformat(),
        "bar_available_et": (minute_start + pd.Timedelta(minutes=1)).isoformat(),
        "open": float(row.open), "high": float(row.high),
        "low": float(row.low), "close": float(row.close),
        "volume": int(row.volume), "delta": int(row.delta),
        "reference_val": float(level),
        "is_source_confirmed_candle_duration": False,
        "is_source_rule_or_trade_signal": False,
    }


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

    val, poc = float(opening["val"]), float(opening["poc"])
    if val > poc:
        raise ValueError("opening profile geometry requires VAL <= POC")
    model_1_bullish_location = {
        "reload_region": {
            "lower_val": val, "upper_poc": poc,
            "bounds_inclusive_for_observation": True,
            "source_interpretation": "Bullish example describes a reload area between value-area low and POC.",
            "exact_entry_tolerance_source_defined": False,
        },
        "first_post_breakout_tick_in_region": None,
        "first_post_breakout_completed_1m_close_below_val": None,
        "profile_fraction_used": 0.68,
        "profile_fraction_source_confirmed": False,
        "short_side_symmetry_source_defined": False,
        "trade_signal": False,
    }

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
                    "first_completed_minute_close_beyond_range": None,
                    "first_post_acceptance_boundary_return": None,
                    "first_post_acceptance_profile_level_crossings": {k: None for k in LEVELS},
                    "first_profile_level_crossings": {k: None for k in LEVELS},
                    "breakout_then_boundary_return_observed": False,
                    "post_acceptance_boundary_return_observed": False,
                }
                continue
            breakout = breakout_rows.iloc[0]
            after = post.loc[post.ts > breakout.ts]
            if direction == "bullish":
                model_1_bullish_location["first_post_breakout_tick_in_region"] = _first_tick_in_band(
                    after, val, poc, breakout.ts, bars,
                    "model_1_bullish_val_to_poc_reload_region",
                )
                model_1_bullish_location["first_post_breakout_completed_1m_close_below_val"] = (
                    _first_completed_minute_close_below_level(bars, val, breakout.ts)
                )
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

            range_edge = high if direction == "bullish" else low
            acceptance = _first_completed_minute_acceptance(bars, range_edge, direction)
            post_acceptance_boundary = None
            post_acceptance_levels = {k: None for k in LEVELS}
            if acceptance is not None:
                available = pd.Timestamp(acceptance["bar_available_et"])
                after_acceptance = post.loc[post.ts >= available.tz_convert("UTC")]
                if not after_acceptance.empty:
                    return_mask = (
                        after_acceptance.price <= range_edge if direction == "bullish"
                        else after_acceptance.price >= range_edge
                    )
                    post_acceptance_boundary = _first_event(
                        after_acceptance, return_mask, bars, "opening_range_edge", range_edge
                    )
                    if post_acceptance_boundary is not None:
                        return_time = pd.Timestamp(post_acceptance_boundary["timestamp_et"])
                        post_acceptance_boundary["seconds_after_acceptance"] = (
                            return_time - available
                        ).total_seconds()
                        post_acceptance_boundary["same_minute_as_acceptance_available"] = (
                            return_time.floor("min") == available.floor("min")
                        )
                        post_acceptance_boundary["source_qualified_retest"] = False
                    for level_name in LEVELS:
                        level_price = float(opening[level_name])
                        level_mask = (
                            after_acceptance.price <= level_price if direction == "bullish"
                            else after_acceptance.price >= level_price
                        )
                        post_acceptance_levels[level_name] = _first_event(
                            after_acceptance, level_mask, bars, level_name, level_price
                        )

            directional[direction] = {
                "first_breakout": _event(breakout, bars=bars),
                "first_range_edge_return": boundary,
                "first_completed_minute_close_beyond_range": acceptance,
                "first_post_acceptance_boundary_return": post_acceptance_boundary,
                "first_post_acceptance_profile_level_crossings": post_acceptance_levels,
                "first_profile_level_crossings": level_events,
                "breakout_then_boundary_return_observed": boundary is not None,
                "post_acceptance_boundary_return_observed": post_acceptance_boundary is not None,
            }
    else:
        directional = {
            direction: {
                "first_breakout": None, "first_range_edge_return": None,
                "first_completed_minute_close_beyond_range": None,
                "first_post_acceptance_boundary_return": None,
                "first_post_acceptance_profile_level_crossings": {k: None for k in LEVELS},
                "first_profile_level_crossings": {k: None for k in LEVELS},
                "breakout_then_boundary_return_observed": False,
                "post_acceptance_boundary_return_observed": False,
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
        "model_1_bullish_location_observations": model_1_bullish_location,
        "model_separation": {
            "model_1_bullish_location": (
                "The source describes a bullish reload area between VAL and POC and an example VAL invalidation. "
                "The interval and completed 1m close below VAL are reported as location observations/proxies only; "
                "no exact entry tolerance or source candle duration is inferred."
            ),
            "model_1_profile_reload": (
                "Exact POC/VAL/VAH crossings are location observations; "
                "no near-tolerance band or entry rule is inferred."
            ),
            "model_2_breakout_retest": (
                "First print beyond the opening-range edge, first completed one-minute close "
                "outside the range, immediate boundary return, and post-close boundary return "
                "are reported as distinct events and separately from profile crossings. The one-minute close is an engineering "
                "acceptance proxy, not a source-confirmed candle duration or Fabio rule; "
                "no retest-qualification rule is inferred."
            ),
            "orderflow": (
                "Completed one-minute tape-bar delta and price response are raw "
                "descriptors only; no proprietary absorption or acceptance label."
            ),
        },
        "limits": [
            "The 1-minute aggregation and completed-close acceptance proxy are engineering observations, not a source-confirmed candle duration or Fabio rule.",
            "A post-acceptance boundary return is not automatically a qualified pullback or trade setup.",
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
        "acceptance_proxy_definition": (
            "First completed one-minute bar after range completion whose close is strictly outside "
            "the frozen range; availability is the bar end. This is an engineering proxy, not a "
            "source-confirmed Fabio candle duration or acceptance rule."
        ),
        "post_acceptance_return_definition": (
            "First observed tick at or back through the relevant opening-range edge at or after "
            "the completed-close availability timestamp. It is not automatically a qualified retest."
        ),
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
