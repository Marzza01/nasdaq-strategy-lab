"""Separate causal review for the standard-priority September 25 1m IFVG."""
from pathlib import Path
import json
import pandas as pd
from fede_full_session_data import load_symbol, session_open_for
from fede_2026_ifvg import detect_ifvg_events
from fede_b2026_priority_chronology_audit import parse_ts
from fede_b2026_full_session_targets import candidate_levels
from fede_b2026_decision_mitigation_audit import compare_path
from fede_b2026_poi_evidence import build_event
from fede_b2026_chart_review_v2 import svg_chart

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
OUT = REPORTS / "fede_b2026_september_early_review"
EID = "2026-09-25|ny_am_0930_1100|prev_day_high|1m|930"


def verify_inversion(bars, event):
    """Require exact manifest zone and its first strict close inversion."""
    matches = [z for z in detect_ifvg_events(bars, timeframe_minutes=1)
               if z.created_index == int(event.ifvg_created_index)]
    if len(matches) != 1:
        raise ValueError("first inversion missing or ambiguous")
    z = matches[0]
    if (z.inverted_index != int(event.ifvg_inverted_index) or z.inverted_index != len(bars)-1
        or z.signal_direction != int(event.structural_ifvg_direction)
        or (z.lower,z.upper) != (float(event.fvg_lower),float(event.fvg_upper))
        or bars[-1]["close"] != float(event.inversion_close)):
        raise ValueError("manifest inversion mismatch")
    return z


def build(minute, event, later):
    cutoff = parse_ts(event.ifvg_available_at)
    start = session_open_for(pd.Timestamp(event.trading_date).date())
    past = minute.loc[(minute.timestamp_local >= start) & (minute.timestamp_local < cutoff)].copy()
    if not pd.DatetimeIndex(past.timestamp_local).equals(pd.date_range(start, cutoff, freq="min", inclusive="left")):
        raise ValueError("incomplete causal session")
    for k in ("trading_date","level_name","level_price"):
        if event[k] != later[k]:
            raise ValueError("sweep identity mismatch")
    reclaim = parse_ts(event.sweep_available_at)
    pen = parse_ts(later["penetration_available_at_et"])
    if reclaim != parse_ts(later["reclaim_available_at_et"]) or not pen < reclaim < cutoff:
        raise ValueError("reclaim identity mismatch")
    level = float(event.level_price)
    by_time = past.set_index("timestamp_local")
    first = by_time.loc[by_time.high > level].index[0] + pd.Timedelta(minutes=1)
    rec = by_time.loc[reclaim-pd.Timedelta(minutes=1)]
    if first != pen or not rec.high > level > rec.close:
        raise ValueError("raw penetration/reclaim mismatch")
    records = past[["timestamp_local","open","high","low","close"]].rename(columns={"timestamp_local":"timestamp"}).to_dict("records")
    z = verify_inversion(records,event)
    created = records[z.created_index]["timestamp"] + pd.Timedelta(minutes=1)
    chronology = dict(later, event_id=event.event_id, ifvg_timeframe_minutes=1,
                      ifvg_available_at_et=cutoff.isoformat(), fvg_created_available_at_et=created.isoformat())
    past["_utc"] = past.timestamp_utc
    targets = {}
    paths = {}
    for width in (2,1):
        levels,_,post = candidate_levels(event,past,pivot_width=width,decision_only=True)
        if post.size or not levels:
            raise ValueError("no causal targets")
        targets[str(width)] = levels
        paths[str(width)] = {str(tf):compare_path(by_time,tf,levels[0]["target_proxy_price"]) for tf in (1,2,3,5,15)}
    _, summary = build_event(minute.set_index("timestamp_local"),chronology)
    row = dict(event_id=event.event_id, penetration=pen.isoformat(), reclaim=reclaim.isoformat(),
               created=created.isoformat(), decision=cutoff.isoformat(), close=float(event.inversion_close),
               fvg=[z.lower,z.upper], age_minutes=int((cutoff-created).total_seconds()/60),
               targets=targets, nearest_target_paths=paths, poi_summary=summary,
               original_target=float(event.candidate_target_price),
               original_paths={str(tf):compare_path(by_time,tf,event.candidate_target_price) for tf in (1,2,3,5,15)},
               status="pending_manual_source_review",eligible_for_trade_signal=False,eligible_for_backtest=False)
    chart = svg_chart(event,past.tail(30),chronology=chronology,bar_minutes=1)
    return row,chart


def main():
    events = pd.read_csv(REPORTS/"fede_b2026_event_review_candidates_132.csv")
    selected = events.loc[events.event_id==EID]
    later = pd.read_csv(REPORTS/"fede_b2026_priority_chronology_audit_2026-11-30.csv")
    later = later.loc[(later.trading_date=="2026-09-25") & (later.ifvg_timeframe_minutes==5)]
    if len(selected)!=1 or len(later)!=1:
        raise ValueError("source identity not unique")
    minute,_ = load_symbol("MNQ")
    row,chart=build(minute,selected.iloc[0],later.iloc[0].to_dict())
    OUT.mkdir(exist_ok=True)
    (OUT/"evidence.json").write_text(json.dumps(row,indent=2)+"\n",encoding="utf-8")
    (OUT/"at_0931.svg").write_text(chart,encoding="utf-8")
    print("Verified early IFVG:",row["created"],row["decision"],row["age_minutes"],row["nearest_target_paths"])


if __name__=="__main__":
    main()
