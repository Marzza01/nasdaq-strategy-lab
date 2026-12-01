"""Offline fixed-bracket sensitivity; not adjudicated Fede strategy or live orders."""
import json
from pathlib import Path
from itertools import product
import pandas as pd
from fede_b2026_bracket_replay import Bar, Bracket, replay_bracket
from fede_full_session_data import load_symbol

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "reports/fede_b2026_priority_execution_path_audit_2026-11-30.csv"
OUT = ROOT / "reports/fede_b2026_priority_economic_sensitivity_2026-11-30"
STOPS = {"creator": "original_fvg_creation_bar_extreme_stop_proxy",
         "inversion": "ifvg_inversion_bar_extreme_stop_proxy"}
TARGETS = {"external": "primary_target_price", "pivot_2x2": "nearest_2x2_target_price",
           "pivot_1x1": "nearest_1x1_target_price"}
COSTS = {"base_hypothesis": (1, 2.0), "stress_hypothesis": (2, 3.0)}

def evaluate(row, bars):
    if row["direction"] not in ("long", "short"):
        raise ValueError("unknown direction")
    side = 1 if row["direction"] == "long" else -1
    stamp = pd.Timestamp(row["ifvg_available_at_et"]).to_pydatetime()
    if not bars or bars[0].open != float(row["next_minute_open_assumption"]):
        raise ValueError("entry reference mismatch")
    result = []
    for stop, target, cost in product(STOPS, TARGETS, COSTS):
        slip, fee = COSTS[cost]
        record = {k: row[k] for k in ("event_id", "sweep_group_id", "trading_date",
                  "is_primary_review_variant", "sweep_and_ifvg_same_window")}
        record.update(stop_proxy=stop, target_proxy=target, cost_scenario=cost,
                      commission_usd=fee, slippage_ticks_per_side=slip,
                      manual_adjudicated=False, live_authorized=False)
        if pd.isna(row[TARGETS[target]]):
            record.update(status="unavailable_target")
        else:
            plan = Bracket(stamp, side, float(row[STOPS[stop]]),
                           float(row[TARGETS[target]]), slip, fee)
            record.update(replay_bracket(plan, bars))
        result.append(record)
    return result

def summarize(frame):
    # One fixed pre-existing primary variant per same-window sweep. No best-of selection.
    eligible = frame[frame.is_primary_review_variant & frame.sweep_and_ifvg_same_window]
    if eligible.duplicated(["sweep_group_id", "stop_proxy", "target_proxy", "cost_scenario"]).any():
        raise ValueError("duplicate sweep in aggregate")
    rows = []
    for keys, group in eligible.groupby(["stop_proxy", "target_proxy", "cost_scenario"]):
        filled = group[group.status == "simulated_bracket_scenario_only"]
        rows.append(dict(zip(["stop_proxy", "target_proxy", "cost_scenario"], keys)) |
                    {"eligible_events": len(group), "simulated": len(filled),
                     "unavailable_or_invalid": len(group)-len(filled),
                     "positive": int((filled.net_usd > 0).sum()),
                     "negative": int((filled.net_usd < 0).sum()),
                     "net_usd": round(float(filled.net_usd.sum()), 2) if len(filled) else None,
                     "ambiguous": int(filled.ambiguous_stop_target.eq(True).sum())})
    return rows

def main():
    rows = pd.read_csv(INPUT)
    if rows.event_id.duplicated().any():
        raise ValueError("duplicate event")
    minute, _ = load_symbol("MNQ")
    minute["timestamp_local"] = pd.to_datetime(minute.timestamp_local)
    result = []
    for row in rows.to_dict("records"):
        start, end = map(pd.Timestamp, (row["ifvg_available_at_et"], row["window_end_et"]))
        path = minute[(minute.trading_date.astype(str) == str(row["trading_date"])) &
                      (minute.timestamp_local >= start) & (minute.timestamp_local < end)]
        path = path.sort_values("timestamp_local")
        bars = [Bar(r.timestamp_local.to_pydatetime(), r.open, r.high, r.low, r.close)
                for r in path.itertuples()]
        result.extend(evaluate(row, bars))
    frame = pd.DataFrame(result)
    summary = {"status": "hypothetical_diagnostic_not_strategy_backtest",
               "source_variants": len(rows), "unique_sweeps": int(rows.sweep_group_id.nunique()),
               "scenario_rows": len(frame), "simulated_rows": int(frame.status.eq("simulated_bracket_scenario_only").sum()),
               "adjudicated": 0, "live_authorized": False,
               "aggregate_scope": "primary variants only; sweep and IFVG same window; fixed policies; no BE; one hypothetical MNQ contract",
               "policies": summarize(frame)}
    frame.to_csv(OUT.with_suffix(".csv"), index=False)
    OUT.with_suffix(".json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()

