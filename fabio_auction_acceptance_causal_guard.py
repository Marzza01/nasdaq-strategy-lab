"""Causal guard for Fabio auction acceptance observations; no regime classifier."""
from __future__ import annotations
from pathlib import Path
import json
import pandas as pd

from fabio_auction_acceptance_review import review
from fabio_executed_footprint import SAMPLE

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "reports" / "fabio_auction_acceptance_causal_guard_2026-12-04.json"
CUTOFF = "2026-11-09T16:00:00-05:00"


def build_guard() -> dict:
    raw = pd.read_parquet(SAMPLE / "NQZ6_2026-11-09_ticks.parquet")
    rows = review(raw, CUTOFF, tf=5)
    volume_ok = all(
        int(row.above_volume + row.inside_or_at_volume + row.below_volume) == int(row.volume)
        for row in rows.itertuples()
    )
    delta_ok = all(
        int(row.above_delta + row.inside_or_at_delta + row.below_delta) == int(row.delta)
        for row in rows.itertuples()
    )
    prior_ok = bool((pd.to_datetime(rows.reference_available_et) < pd.to_datetime(rows.decision_et)).all())
    manual_blank = bool(
        rows.acceptance_manual.fillna("").astype(str).str.strip().eq("").all()
        and rows.regime_manual.fillna("").astype(str).str.strip().eq("").all()
    )
    if not (volume_ok and delta_ok and prior_ok and manual_blank):
        raise ValueError("auction acceptance observation invariants failed")

    outside = rows.close_location.ne("inside_or_at")
    outside_close_majority_inside = int((outside & rows.inside_or_at_fraction.gt(0.5)).sum())
    return {
        "status": "causal_auction_value_observation_only_no_acceptance_classifier",
        "sample": {
            "symbol": str(rows.symbol.iloc[0]),
            "session_date": "2026-11-09",
            "source_file": "data/sample/es-nq-tick-sample-2026-11-09/NQZ6_2026-11-09_ticks.parquet",
            "timeframe_minutes": 5,
            "cutoff_et": CUTOFF,
            "rows": int(len(rows)),
            "total_volume": int(rows.volume.sum()),
        },
        "source_rule": (
            "Fabio describes out-of-balance conditions as acceptance of both price and volume outside VAH/VAL; "
            "he describes a failed break returning inside value as a hook/fakeout with order-flow confirmation."
        ),
        "observed": {
            "close_location_counts": {
                str(k): int(v) for k, v in rows.close_location.value_counts().sort_index().items()
            },
            "outside_close_rows": int(outside.sum()),
            "outside_close_with_majority_volume_inside": outside_close_majority_inside,
            "volume_partition_reconciles": volume_ok,
            "delta_partition_reconciles": delta_ok,
            "reference_is_prior_completed_profile": prior_ok,
            "manual_acceptance_labels_blank": manual_blank,
            "manual_regime_labels_blank": manual_blank,
        },
        "implementation_gates": {
            "acceptance_classifier_enabled": False,
            "failed_auction_classifier_enabled": False,
            "regime_classifier_enabled": False,
            "trade_signals": 0,
            "backtest_trades": 0,
            "live_orders": 0,
        },
        "limitations": [
            "One NQ contract/session only; not multi-session validation.",
            "The source does not provide a numeric minimum duration or volume threshold for acceptance.",
            "A close outside value alone is not promoted to source-defined acceptance.",
            "The volume-majority-inside count is a descriptive comparison, not Fabio's validated threshold.",
            "The profile reference is the prior completed developing-profile snapshot; no future profile is used.",
            "Manual acceptance/regime labels remain blank and no auction state is inferred.",
        ],
    }


def main() -> None:
    report = build_guard()
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "sample": report["sample"],
        "observed": report["observed"],
        "implementation_gates": report["implementation_gates"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
