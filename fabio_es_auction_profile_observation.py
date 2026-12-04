"""Independent ES auction/profile observation; not an ES strategy or NQ model validation."""
from __future__ import annotations
from pathlib import Path
import hashlib
import json
import pandas as pd

from fabio_auction_acceptance_review import review
from fabio_developing_profile_timeline import timeline

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "data" / "sample" / "es-nq-tick-sample-2026-11-09" / "ESZ6_2026-11-09_ticks.parquet"
CUTOFF = "2026-11-09T16:00:00-05:00"
TIMELINE_OUT = ROOT / "reports" / "fabio_es_developing_profile_timeline_2026-12-04.csv"
AUCTION_OUT = ROOT / "reports" / "fabio_es_auction_acceptance_review_2026-12-04.csv"
REPORT_OUT = ROOT / "reports" / "fabio_es_auction_profile_observation_2026-12-04.json"


def summarize(raw: pd.DataFrame, cutoff: str = CUTOFF) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    profile = timeline(raw, cutoff, tf=5)
    auction = review(raw, cutoff, tf=5)
    volume_ok = bool((auction.above_volume + auction.inside_or_at_volume + auction.below_volume == auction.volume).all())
    delta_ok = bool((auction.above_delta + auction.inside_or_at_delta + auction.below_delta == auction.delta).all())
    prior_ok = bool((pd.to_datetime(auction.reference_available_et) < pd.to_datetime(auction.decision_et)).all())
    manual_blank = bool(
        profile.manual_bias.fillna("").eq("").all()
        and profile.manual_regime.fillna("").eq("").all()
        and auction.acceptance_manual.fillna("").eq("").all()
        and auction.regime_manual.fillna("").eq("").all()
    )
    no_signals = bool(not profile.eligible_for_trade_signal.any() and not auction.eligible_for_trade_signal.any())
    if not all((volume_ok, delta_ok, prior_ok, manual_blank, no_signals)):
        raise ValueError("ES auction/profile observation invariants failed")

    outside = auction.close_location.ne("inside_or_at")
    summary = {
        "status": "es_profile_observation_only_not_strategy_validation",
        "instrument": str(profile.symbol.iloc[0]),
        "session_date": "2026-11-09",
        "cutoff_et": cutoff,
        "timeframe_minutes": 5,
        "developing_profile": {
            "rows": int(len(profile)),
            "session_volume": int(profile.session_volume.iloc[-1]),
            "session_delta": int(profile.session_delta.iloc[-1]),
            "value_migration_counts": {str(k): int(v) for k, v in profile.session_value_migration_descriptor.value_counts().sort_index().items()},
            "close_location_counts": {str(k): int(v) for k, v in profile.close_location.value_counts().sort_index().items()},
            "manual_bias_blank": bool(profile.manual_bias.eq("").all()),
            "manual_regime_blank": bool(profile.manual_regime.eq("").all()),
        },
        "auction_vs_prior_developing_value": {
            "rows": int(len(auction)),
            "interval_volume": int(auction.volume.sum()),
            "close_location_counts": {str(k): int(v) for k, v in auction.close_location.value_counts().sort_index().items()},
            "outside_value_closes": int(outside.sum()),
            "outside_closes_with_majority_volume_inside": int((outside & auction.inside_or_at_fraction.gt(0.5)).sum()),
            "volume_partition_reconciles": volume_ok,
            "delta_partition_reconciles": delta_ok,
            "reference_is_strictly_prior": prior_ok,
            "manual_acceptance_blank": bool(auction.acceptance_manual.eq("").all()),
            "manual_regime_blank": bool(auction.regime_manual.eq("").all()),
        },
        "scope_controls": {
            "general_profile_measurement_for_es": True,
            "fabio_nasdaq_drift_model_applied_to_es": False,
            "es_results_validate_nq_strategy": False,
            "smt_or_intermarket_signal_inferred": False,
            "acceptance_threshold_inferred": False,
            "trade_signals": 0,
            "backtest_trades": 0,
            "live_orders": 0,
        },
        "limitations": [
            "One ES session only; no multi-session auction acceptance validation.",
            "Fabio's Nasdaq drift model is not assumed to transfer to ES.",
            "The source defines acceptance qualitatively as price and volume outside value but gives no numeric duration/volume threshold.",
            "Outside closes and volume partitions are descriptive observations, not acceptance labels.",
            "The 68% value-area target is source-described; exact expansion/tie-break algorithm remains an engineering convention.",
            "No NQ/ES SMT, directional confirmation or trade signal is inferred.",
        ],
    }
    return summary, profile, auction


def main() -> None:
    raw = pd.read_parquet(SAMPLE)
    summary, profile, auction = summarize(raw)
    TIMELINE_OUT.parent.mkdir(parents=True, exist_ok=True)
    profile.to_csv(TIMELINE_OUT, index=False)
    auction.to_csv(AUCTION_OUT, index=False)
    summary["source"] = {
        "file": str(SAMPLE.relative_to(ROOT)),
        "sha256": hashlib.sha256(SAMPLE.read_bytes()).hexdigest(),
        "tick_rows": int(len(raw)),
        "tick_volume": int(raw.volume.sum()),
    }
    REPORT_OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": summary["status"],
        "instrument": summary["instrument"],
        "profile_rows": summary["developing_profile"]["rows"],
        "auction_rows": summary["auction_vs_prior_developing_value"]["rows"],
        "outside_closes": summary["auction_vs_prior_developing_value"]["outside_value_closes"],
        "volume_partition": summary["auction_vs_prior_developing_value"]["volume_partition_reconciles"],
        "delta_partition": summary["auction_vs_prior_developing_value"]["delta_partition_reconciles"],
        "signals": summary["scope_controls"]["trade_signals"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

