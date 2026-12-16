"""Causal FVG contact evidence, not a POI/model adjudicator."""
from pathlib import Path
import pandas as pd

from fede_2026_ifvg import detect_fvgs
from fede_full_session_data import load_symbol, session_open_for
from fede_b2026_priority_chronology_audit import parse_ts

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
TIMEFRAMES = (5, 15, 60, 240)
PRIOR_OBSERVED_SESSIONS = 5


def select_history(minute, day, cutoff):
    """Use current session to cutoff and five earlier observed sessions only."""
    day = str(day)
    past = minute.loc[minute.index < cutoff]
    dates = sorted(past.trading_date.astype(str).unique())
    if not dates or dates[-1] != day:
        raise ValueError("current trading date missing")
    dates = dates[-(PRIOR_OBSERVED_SESSIONS + 1):]
    selected = past.loc[past.trading_date.astype(str).isin(dates)].copy()
    for key, bars in selected.groupby("trading_date", sort=True):
        start = session_open_for(pd.Timestamp(key).date())
        end = cutoff if str(key) == day else bars.index[-1] + pd.Timedelta(minutes=1)
        start = pd.Timestamp(start).tz_convert(bars.index.tz)
        end = pd.Timestamp(end).tz_convert(bars.index.tz)
        expected = pd.date_range(start, end, freq="min", inclusive="left")
        if not bars.index.equals(expected):
            raise ValueError(f"{key}: incomplete observed minute sequence")
        if str(key) != day and len(bars) not in (1140, 1380):
            raise ValueError(f"{key}: unsupported prior observed session length")
    return selected, dates


def completed_candles(minute, tf):
    """Aggregate session-anchored full-duration bars; discard any partial tail."""
    pieces = []
    for _, group in minute.groupby("trading_date", sort=True):
        if len(group) and not group.index.equals(pd.date_range(group.index[0], periods=len(group), freq="min")):
            raise ValueError("incomplete or unordered observed minute sequence in candle aggregation")
        n = len(group) // tf * tf
        if not n:
            continue
        part = group.iloc[:n].resample(f"{tf}min", origin=group.index[0]).agg(
            {"open": "first", "high": "max", "low": "min", "close": "last"})
        pieces.append(part)
    if not pieces:
        return pd.DataFrame(columns=["open", "high", "low", "close"])
    return pd.concat(pieces).sort_index()


def first_end(bars, mask):
    ix = bars.index[mask]
    return (ix[0] + pd.Timedelta(minutes=1)).isoformat() if len(ix) else ""


def contact_evidence(zone, available, minute, candles, tf, penetration, reclaim, cutoff):
    """Return geometry for zones touched during sweep-to-IFVG, or None."""
    pen_start = penetration - pd.Timedelta(minutes=1)
    # A zone cannot be contacted before its formation candle closes.
    observed = minute.loc[(minute.index >= available) & (minute.index < cutoff)]
    before = observed.loc[observed.index < pen_start]
    during = observed.loc[observed.index >= pen_start]
    touches = during.high.ge(zone.lower) & during.low.le(zone.upper)
    if not touches.any():
        return None
    contact = during.index[touches][0]
    later = during.loc[during.index > contact]
    prior_touches = before.high.ge(zone.lower) & before.low.le(zone.upper)
    if zone.direction == 1:
        filled_before = before.low.le(zone.lower)
        exit_later = later.close.gt(zone.upper)
        wrong_later = later.close.lt(zone.lower)
    else:
        filled_before = before.high.ge(zone.upper)
        exit_later = later.close.lt(zone.lower)
        wrong_later = later.close.gt(zone.upper)
    # Higher-TF invalidation is distinct from a 1m close and is only observed
    # in fully completed candles before the penetration minute opens.
    ends = candles.index + pd.Timedelta(minutes=tf)
    tf_before = candles.loc[(candles.index >= available) & (ends <= pen_start)]
    tf_invalid = (tf_before.close.lt(zone.lower) if zone.direction == 1
                  else tf_before.close.gt(zone.upper))
    from_contact = during.loc[during.index >= contact]
    opposite = (from_contact.close.lt(zone.lower) if zone.direction == 1
                else from_contact.close.gt(zone.upper))
    return {
        "first_opposite_close_from_contact_et": first_end(from_contact, opposite),
        "formed_et": available.isoformat(), "lower": zone.lower, "upper": zone.upper,
        "zone_direction": "bullish" if zone.direction == 1 else "bearish",
        "formed_before_penetration_bar": bool(available <= pen_start),
        "prior_touch_minutes": int(prior_touches.sum()),
        "prior_far_edge_reached": bool(filled_before.any()),
        "prior_tf_body_close_beyond": bool(tf_invalid.any()),
        "first_contact_available_et": (contact + pd.Timedelta(minutes=1)).isoformat(),
        "contact_phase": ("penetration_bar" if contact == pen_start else
                          "before_or_at_reclaim_bar" if contact < reclaim else "after_reclaim"),
        "first_later_directional_exit_close_et": first_end(later, exit_later),
        "first_later_opposite_far_edge_close_et": first_end(later, wrong_later),
        "contact_minutes": int(touches.sum()),
    }


def build_event(minute, event):
    pen, reclaim, cutoff = (parse_ts(event[k]) for k in
        ("penetration_available_at_et", "reclaim_available_at_et", "ifvg_available_at_et"))
    if not pen <= reclaim < cutoff:
        raise ValueError("invalid chronology")
    history, dates = select_history(minute, event["trading_date"], cutoff)
    side = {"long": 1, "short": -1}[event["candidate_trade_direction"]]
    rows, summary = [], []
    for tf in TIMEFRAMES:
        candles = completed_candles(history, tf)
        bars = candles.rename_axis("timestamp").reset_index().to_dict("records")
        zones = detect_fvgs(bars, timeframe_minutes=tf)
        # Fast price-range prefilter cannot remove an actually contacted zone.
        reaction = history.loc[history.index >= pen - pd.Timedelta(minutes=1)]
        lo, hi = reaction.low.min(), reaction.high.max()
        matches = []
        for z in zones:
            if z.lower > hi or z.upper < lo:
                continue
            available = candles.index[z.created_index] + pd.Timedelta(minutes=tf)
            evidence = contact_evidence(z, available, history, candles, tf, pen, reclaim, cutoff)
            if evidence is None:
                continue
            evidence.update(event_id=event["event_id"], sweep_group_id=event["sweep_group_id"],
                            trading_date=event["trading_date"], decision_et=cutoff.isoformat(),
                            poi_tf=tf, candidate_direction=event["candidate_trade_direction"],
                            direction_aligned=bool(z.direction == side),
                            history_first_session=dates[0], history_sessions=len(dates),
                            manual_review_required=True, eligible_for_trade_signal=False)
            matches.append(evidence)
        pre = [x for x in matches if x["direction_aligned"] and x["formed_before_penetration_bar"]]
        intact = [x for x in pre if not x["prior_far_edge_reached"] and not x["prior_tf_body_close_beyond"]]
        exited = [x for x in intact if x["first_later_directional_exit_close_et"]]
        no_opposite = [x for x in exited if not x["first_opposite_close_from_contact_et"]]
        summary.append({"event_id":event["event_id"], "sweep_group_id":event["sweep_group_id"],
                        "trading_date":event["trading_date"], "decision_et":cutoff.isoformat(),
                        "poi_tf":tf, "history_first_session":dates[0], "history_sessions":len(dates),
                        "closed_bars":len(bars), "formed_fvgs":len(zones), "contacted_fvgs":len(matches),
                        "aligned_preexisting_contacted":len(pre), "aligned_preexisting_not_filled_or_tf_invalid_before_pen":len(intact),
                        "aligned_preexisting_intact_with_later_exit":len(exited),
                        "aligned_preexisting_intact_exit_no_opposite_close_through_decision":len(no_opposite),
                        "manual_review_required":True, "eligible_for_trade_signal":False})
        rows.extend(matches)
    return rows, summary


def build_audit():
    chronology = pd.read_csv(REPORTS / "fede_b2026_priority_chronology_audit_2026-11-30.csv")
    if len(chronology) != 7 or chronology.event_id.nunique() != 7 or chronology.sweep_group_id.nunique() != 6:
        raise ValueError("unexpected cohort identities")
    minute, _ = load_symbol("MNQ")
    minute = minute.set_index("timestamp_local")
    rows, summaries = [], []
    for event in chronology.to_dict("records"):
        a, b = build_event(minute, event)
        rows.extend(a)
        summaries.extend(b)
    return pd.DataFrame(rows), pd.DataFrame(summaries)


if __name__ == "__main__":
    detail, summary = build_audit()
    detail.to_csv(REPORTS / "fede_b2026_poi_contact_evidence_2026-12-03.csv", index=False, lineterminator="\n")
    summary.to_csv(REPORTS / "fede_b2026_poi_contact_summary_2026-12-03.csv", index=False, lineterminator="\n")
    print(f"{len(detail)} contact records; {len(summary)} event/timeframe combinations")
    print(summary[["trading_date","poi_tf","contacted_fvgs","aligned_preexisting_contacted","aligned_preexisting_not_filled_or_tf_invalid_before_pen","aligned_preexisting_intact_with_later_exit"]].to_string(index=False))
