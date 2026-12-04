"""Source-bounded Fabio aggressive candle-profile review.

The explicit skip example is value-area migration opposed by candle colour.
POC and executed delta remain separate context, not invented universal gates.
No entries, orders, stops, targets, P&L or signals are produced.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "derived" / "fabio_orderflow"
REPORT = ROOT / "reports" / "fabio_candle_profile_scalp_review_2026-12-04.json"
TIMEFRAMES = (1, 5)

def _sign(value: float) -> int:
    return 1 if value > 0 else (-1 if value < 0 else 0)

def _direction_name(value: int) -> str:
    return {1: "up", -1: "down", 0: "flat_or_mixed"}[value]

def audit(frame: pd.DataFrame, timeframe: int, instrument: str = "NQZ6") -> tuple[pd.DataFrame, dict]:
    """Audit consecutive completed NQ candle profiles without inventing entries."""
    if instrument != "NQZ6":
        raise ValueError("Fabio's candle-profile source example is NQ-specific; ES transfer is not validated")
    if timeframe not in TIMEFRAMES:
        raise ValueError("timeframe must be 1 or 5 minutes")
    required = {"date", "bucket", "available_at", "open", "high", "low", "close",
                "delta", "poc", "val", "vah", "complete_minute_coverage"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    if frame.empty:
        raise ValueError("empty candle frame")
    x = frame.copy().reset_index(drop=True)
    if not isinstance(x.bucket.dtype, pd.DatetimeTZDtype) or not isinstance(x.available_at.dtype, pd.DatetimeTZDtype):
        raise ValueError("timezone-aware bucket and available_at timestamps required")
    if x.bucket.dt.tz != x.available_at.dt.tz:
        raise ValueError("bucket and available_at timezones must match")
    if x.bucket.duplicated().any() or not x.bucket.is_monotonic_increasing:
        raise ValueError("ordered unique candle buckets required")
    if not pd.api.types.is_bool_dtype(x.complete_minute_coverage) or x.complete_minute_coverage.isna().any():
        raise ValueError("explicit non-null coverage booleans required")
    if not (x.available_at == x.bucket + pd.Timedelta(minutes=timeframe)).all():
        raise ValueError("available_at must equal the candle close time")
    if not (x.date.astype(str).to_numpy() == x.bucket.dt.strftime("%Y-%m-%d").to_numpy()).all():
        raise ValueError("session date must match the local candle date")
    numeric = ["open", "high", "low", "close", "delta", "poc", "val", "vah"]
    x[numeric] = x[numeric].apply(pd.to_numeric, errors="raise")
    if not np.isfinite(x[numeric].to_numpy(dtype=float)).all():
        raise ValueError("candle and profile values must be finite")
    valid_profile = (x.val <= x.poc) & (x.poc <= x.vah)
    valid_ohlc = ((x.low <= x[["open", "close", "val"]].min(axis=1))
                  & (x.high >= x[["open", "close", "vah"]].max(axis=1))
                  & (x.low <= x.high))
    if not (valid_profile & valid_ohlc).all():
        raise ValueError("invalid OHLC or candle-profile geometry")

    rows = []
    for i, current in x.iterrows():
        base = {
            "date": str(current.date), "bucket": current.bucket.isoformat(),
            "available_at": current.available_at.isoformat(), "previous_bucket": None,
            "pair_status": "no_prior_candle", "val_shift": None, "vah_shift": None,
            "poc_shift": None, "area_state": "unavailable", "area_direction": 0,
            "poc_direction": 0, "candle_direction": _sign(float(current.close-current.open)),
            "delta_direction": _sign(float(current.delta)), "delta_context": "unavailable",
            "poc_context": "unavailable", "value_candle_aligned": False,
            "source_alignment_state": "not_comparable", "candidate_for_manual_review": False,
            "strict_area_candle_delta_alignment": False,
            "eligible_for_trade_signal": False,
        }
        if i == 0:
            rows.append(base)
            continue
        previous = x.iloc[i-1]
        base["previous_bucket"] = previous.bucket.isoformat()
        if str(previous.date) != str(current.date):
            base["pair_status"] = "cross_session_boundary"
        elif not (bool(previous.complete_minute_coverage) and bool(current.complete_minute_coverage)):
            base["pair_status"] = "incomplete_minute_coverage"
        elif previous.available_at != current.bucket:
            base["pair_status"] = "timestamp_gap"
        else:
            base["pair_status"] = "comparable"
            val_shift = float(current.val-previous.val)
            vah_shift = float(current.vah-previous.vah)
            poc_shift = float(current.poc-previous.poc)
            val_dir, vah_dir, poc_dir = _sign(val_shift), _sign(vah_shift), _sign(poc_shift)
            if val_dir == 0 and vah_dir == 0:
                area_state, area_dir = "unchanged", 0
            elif val_dir == vah_dir and val_dir != 0:
                area_state, area_dir = _direction_name(val_dir), val_dir
            else:
                area_state, area_dir = "mixed", 0
            candle_dir, delta_dir = base["candle_direction"], base["delta_direction"]
            if area_state in ("up", "down") and candle_dir == area_dir and delta_dir == area_dir:
                alignment_state = "value_candle_delta_aligned_manual_review"
            elif area_state in ("up", "down") and candle_dir == area_dir and delta_dir == -area_dir:
                alignment_state = "skip_delta_value_conflict"
            elif area_state in ("up", "down") and candle_dir == area_dir:
                alignment_state = "delta_neutral_manual_review_required"
            elif area_state in ("up", "down") and candle_dir == -area_dir:
                alignment_state = "skip_value_candle_conflict"
            elif area_state == "unchanged":
                alignment_state = "no_value_area_migration"
            elif area_state == "mixed":
                alignment_state = "mixed_value_area_migration"
            else:
                alignment_state = "neutral_candle"
            base.update({
                "val_shift": val_shift, "vah_shift": vah_shift, "poc_shift": poc_shift,
                "area_state": area_state, "area_direction": area_dir, "poc_direction": poc_dir,
                "delta_context": ("aligned" if area_dir and delta_dir == area_dir
                                  else "opposed" if area_dir and delta_dir == -area_dir
                                  else "neutral_or_flat"),
                "poc_context": ("aligned" if area_dir and poc_dir == area_dir
                                else "opposed" if area_dir and poc_dir == -area_dir
                                else "flat_or_unavailable"),
                "value_candle_aligned": bool(area_dir and area_dir == candle_dir),
                "source_alignment_state": alignment_state,
                "candidate_for_manual_review": alignment_state == "value_candle_delta_aligned_manual_review",
                "strict_area_candle_delta_alignment": bool(area_dir and area_dir == candle_dir == delta_dir),
            })
        rows.append(base)

    out = pd.DataFrame(rows)
    comparable = out[out.pair_status == "comparable"]
    candidates = comparable[comparable.candidate_for_manual_review]
    summary = {
        "instrument": instrument, "timeframe_minutes": timeframe, "bars": int(len(out)),
        "comparable_adjacent_pairs": int(len(comparable)),
        "excluded_cross_session_pairs": int((out.pair_status == "cross_session_boundary").sum()),
        "excluded_incomplete_pairs": int((out.pair_status == "incomplete_minute_coverage").sum()),
        "excluded_timestamp_gap_pairs": int((out.pair_status == "timestamp_gap").sum()),
        "value_candle_aligned_before_delta_check": int(comparable.value_candle_aligned.sum()),
        "value_candle_conflict_skip": int((comparable.source_alignment_state == "skip_value_candle_conflict").sum()),
        "delta_conflict_after_value_candle_alignment": int((comparable.source_alignment_state == "skip_delta_value_conflict").sum()),
        "delta_neutral_after_value_candle_alignment": int((comparable.source_alignment_state == "delta_neutral_manual_review_required").sum()),
        "unchanged_or_mixed_value_area": int(comparable.source_alignment_state.isin(
            ["no_value_area_migration", "mixed_value_area_migration"]).sum()),
        "manual_review_candidates_three_way": int(len(candidates)),
        "candidate_poc_opposed": int((candidates.poc_context == "opposed").sum()),
        "strict_area_candle_delta_alignment": int(comparable.strict_area_candle_delta_alignment.sum()),
        "trade_signals": 0, "backtest_trades": 0, "live_orders": 0,
    }
    return out, summary

def main():
    summaries = []
    for timeframe in TIMEFRAMES:
        source = DATA / f"NQZ6_2026-11-09_{timeframe}m_cvd_vwap.parquet"
        candles = pd.read_parquet(source)
        audited, summary = audit(candles, timeframe)
        output = ROOT / "reports" / f"fabio_candle_profile_scalp_review_2026-12-04_{timeframe}m.csv"
        audited.to_csv(output, index=False)
        summaries.append({"source_file": str(source.relative_to(ROOT)),
                          "output_file": str(output.relative_to(ROOT)), "summary": summary})
    report = {
        "status": "one_session_source_bounded_candle_profile_review_not_backtest",
        "source_video": "https://prepublish.ai/youtube-transcript/HUYBdYnXUNc",
        "instrument": "NQZ6", "session_date": "2026-11-09", "summaries": summaries,
        "source_interpretation": {
            "explicit_skip_rule": "Do not take a candle when value area shifts lower but the candle is green; wait for a red candle with lower value migration.",
            "candidate_scope": "Value-area migration, candle direction and executed-delta direction all align; candidate is for manual review only.",
            "operational_definition": "Area direction is an engineering proxy: VAL and VAH must both shift strictly in the same direction; mixed/flat shifts are unclassified and POC is reported separately.",
            "delta_and_absorption": "Delta direction must not conflict with value migration and candle direction; no universal numeric magnitude threshold is specified, and passive absorption remains separate manual/MBO evidence.",
            "poc": "POC migration is reported separately; the reviewed example does not establish that POC, VAL and VAH must all move together as a universal entry gate.",
            "model_separation": "Aggressive candle-profile scalping is distinct from the longer intraday drift model.",
            "management": "The source describes mostly 1:1 scalps and sometimes 1:2 with absorption, but exact entry, stop and target mechanics are not simulated.",
        },
        "limitations": [
            "Only one NQ session is available; multi-session validation remains open.",
            "Original chart-by-chart visual adjudication is still required.",
            "No proprietary NASDAQ Effort formula or passive absorption is inferred from executed prints.",
            "The same-sign VAL/VAH movement definition is a reproducible engineering proxy, not a confirmed proprietary Candle Profile formula or setting.",
            "No exact numeric profile migration threshold, entry timing, stop or target formula is source-specified here.",
            "No trade signals, entries, stops, targets, fills, P&L or expectancy are generated.",
        ],
        "live_authorized": False,
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

