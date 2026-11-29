"""Sensitivity audit for exploratory B-2026 target heuristics; not optimization."""
from pathlib import Path
import json
import pandas as pd
import fede_b2026_alternative_targets as targets

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
DATA = ROOT / "data" / "derived" / "fede_full_session"
CUTOFF = "2026-09-01"


def metrics(frame):
    valid = frame[frame.target_research_status != "no_eligible_pre_event_target"].copy()
    if valid.empty:
        return {"events": len(frame), "eligible": 0, "touches": 0,
                "touch_fraction_not_win_rate": None, "median_distance_points": None}
    return {
        "events": len(frame), "eligible": len(valid),
        "touches": int(valid.target_proxy_touched_after_ifvg.sum()),
        "touch_fraction_not_win_rate": float(valid.target_proxy_touched_after_ifvg.mean()),
        "median_distance_points": float(valid.target_proxy_distance_points.median()),
    }


def main():
    events = pd.read_csv(REPORTS / "fede_b2026_event_review_candidates_132.csv")
    bars = pd.read_parquet(DATA / "MNQ_2026_window_bars.parquet")
    configs = [(1, 1, .50), (2, 2, .50), (3, 3, .50),
               (2, 2, .25), (2, 2, 1.00)]
    rows = []
    for left, right, tolerance in configs:
        targets.PIVOT_LEFT = left
        targets.PIVOT_RIGHT = right
        targets.TOLERANCE = tolerance
        result = targets.build_target_research(events, bars)
        for label, subset in [
            ("all", result),
            ("development_before_2026-09-01", result[result.trading_date.astype(str) < CUTOFF]),
            ("later_from_2026-09-01", result[result.trading_date.astype(str) >= CUTOFF]),
        ]:
            row = {"pivot_left": left, "pivot_right": right,
                   "equal_pool_tolerance_points": tolerance, "period": label,
                   **metrics(subset)}
            rows.append(row)
    frame = pd.DataFrame(rows)
    out = REPORTS / "fede_b2026_target_sensitivity_132.csv"
    frame.to_csv(out, index=False)
    summary = {
        "status": "sensitivity_diagnostic_not_strategy_optimization",
        "cutoff": CUTOFF,
        "measurement_horizon": "from IFVG availability to end of the selected strategy window",
        "configurations": configs,
        "results": rows,
        "warning": "Do not select pivot parameters by maximizing target touches on this same exploratory sample. The strong sensitivity itself is evidence that target definition is not yet stable.",
        "output": str(out.relative_to(ROOT)),
    }
    (REPORTS / "fede_b2026_target_sensitivity_132.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8")
    print(frame.to_string(index=False))
    print("Saved", out)


if __name__ == "__main__":
    main()
