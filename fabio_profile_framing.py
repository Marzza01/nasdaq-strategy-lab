"""Source-grounded cash-session profile framing descriptors for Fabio research.

Consumes actual dated-contract trade prints. It produces profile measurements and
manual-review context only: no automated bias, entries, exits, P&L or signals.
The 68% value-area target is stated in Fabio's own Orderflow Guide; the exact
price-expansion/tie-break algorithm remains an engineering convention.
"""
from __future__ import annotations

import json
from datetime import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import pandas as pd

from fabio_orderflow_features import NY, validate_ticks, value_area

ROOT = Path(__file__).resolve().parent
SAMPLE_DIR = ROOT / "data" / "sample" / "es-nq-tick-sample-2026-11-09"
REPORT = ROOT / "reports" / "fabio_profile_framing_2026-12-01.json"
DAILY_CSV = ROOT / "reports" / "fabio_profile_framing_daily_profiles_2026-12-01.csv"
RTH_START = time(9, 30)
RTH_END = time(16, 0)
RTH_MINUTES = 390
VALUE_AREA_FRACTION = 0.68


def _normalize_prints(frame: pd.DataFrame) -> pd.DataFrame:
    validate_ticks(frame)
    x = frame.copy()
    x["ts"] = pd.to_datetime(x["ts"], utc=True, errors="raise")
    x["local"] = x["ts"].dt.tz_convert(NY)
    x["session_date"] = x["local"].dt.date.astype(str)
    if x["symbol"].astype(str).nunique() != 1:
        raise ValueError("profile framing must not mix dated contracts")
    x["price"] = pd.to_numeric(x["price"], errors="raise").astype(float)
    x["volume"] = pd.to_numeric(x["volume"], errors="raise").astype("int64")
    return x


def build_daily_profiles(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, dict[float, int]]]:
    """Build one 09:30-16:00 ET executed-volume profile per date."""
    x = _normalize_prints(frame)
    local_time = x["local"].dt.time
    x = x.loc[(local_time >= RTH_START) & (local_time < RTH_END)].copy()
    if x.empty:
        raise ValueError("no cash-session prints in input")

    rows: list[dict[str, Any]] = []
    histograms: dict[str, dict[float, int]] = {}
    for session_date, group in x.groupby("session_date", sort=True):
        hist_series = group.groupby("price", sort=True)["volume"].sum()
        hist = {float(price): int(volume) for price, volume in hist_series.items()}
        poc, val, vah = value_area(hist, VALUE_AREA_FRACTION)
        minutes = int(group["local"].dt.floor("min").nunique())
        symbol_values = sorted(group["symbol"].astype(str).unique().tolist())
        if len(symbol_values) != 1:
            raise ValueError(f"multiple contracts in one daily profile: {session_date}")
        bid_executed = int(group["bid_sz"].sum())
        ask_executed = int(group["ask_sz"].sum())
        rows.append({
            "session_date": session_date,
            "symbol": symbol_values[0],
            "print_records": int(len(group)),
            "contracts": int(group["volume"].sum()),
            "bid_executed_volume": bid_executed,
            "ask_executed_volume": ask_executed,
            "net_delta": ask_executed - bid_executed,
            "rth_minutes_with_prints": minutes,
            "rth_minute_print_coverage_pct": round(100 * minutes / RTH_MINUTES, 2),
            "first_print_et": group["local"].min().isoformat(),
            "last_print_et": group["local"].max().isoformat(),
            "profile_available_at_et": pd.Timestamp(f"{session_date} 16:00", tz=NY).isoformat(),
            "profile_high": float(group["price"].max()),
            "profile_low": float(group["price"].min()),
            "poc": poc,
            "val": val,
            "vah": vah,
            "value_area_fraction": VALUE_AREA_FRACTION,
            "price_levels": len(hist),
        })
        histograms[session_date] = hist

    profiles = pd.DataFrame(rows).sort_values("session_date").reset_index(drop=True)
    return profiles, histograms


def build_composite_profile(
    histograms: Mapping[str, Mapping[float, int]],
    session_dates: Sequence[str],
) -> dict[str, Any]:
    """Aggregate explicitly selected completed cash sessions into one profile."""
    dates = list(session_dates)
    if not dates or len(dates) != len(set(dates)):
        raise ValueError("composite requires a non-empty list of unique session dates")
    missing = [date for date in dates if date not in histograms]
    if missing:
        raise ValueError(f"composite dates missing from profile inventory: {missing}")

    merged: dict[float, int] = {}
    for date in dates:
        for price, volume in histograms[date].items():
            merged[float(price)] = merged.get(float(price), 0) + int(volume)
    poc, val, vah = value_area(merged, VALUE_AREA_FRACTION)
    return {
        "session_dates": dates,
        "session_count": len(dates),
        "contracts": int(sum(merged.values())),
        "price_levels": len(merged),
        "poc": poc,
        "val": val,
        "vah": vah,
        "value_area_fraction": VALUE_AREA_FRACTION,
        "histogram": {str(price): volume for price, volume in sorted(merged.items())},
    }


def compare_daily_profiles(earlier: Mapping[str, Any], later: Mapping[str, Any]) -> dict[str, Any]:
    """Return raw migration/overlap descriptors; never convert them into bias."""
    val_shift = float(later["val"]) - float(earlier["val"])
    vah_shift = float(later["vah"]) - float(earlier["vah"])
    poc_shift = float(later["poc"]) - float(earlier["poc"])
    overlap = max(0.0, min(float(earlier["vah"]), float(later["vah"])) -
                  max(float(earlier["val"]), float(later["val"])))
    return {
        "earlier_session": str(earlier["session_date"]),
        "later_session": str(later["session_date"]),
        "val_shift_points": val_shift,
        "vah_shift_points": vah_shift,
        "poc_shift_points": poc_shift,
        "both_value_area_bounds_higher": val_shift > 0 and vah_shift > 0,
        "both_value_area_bounds_lower": val_shift < 0 and vah_shift < 0,
        "value_area_overlap_points": overlap,
        "value_areas_overlap": overlap > 0,
        "descriptor_only_not_automated_bias": True,
    }


def build_framing_context(
    frame: pd.DataFrame,
    target_session_date: str,
    *,
    composite_sessions: int | None = None,
) -> dict[str, Any]:
    """Build a pre-session context using only profiles dated before target date."""
    target = pd.Timestamp(target_session_date).date().isoformat()
    if composite_sessions is not None and (
        isinstance(composite_sessions, bool)
        or not isinstance(composite_sessions, int)
        or composite_sessions < 1
    ):
        raise ValueError("composite_sessions must be a positive integer or None")

    profiles, histograms = build_daily_profiles(frame)
    prior = profiles.loc[profiles["session_date"] < target].copy()
    prior_dates = prior["session_date"].tolist()
    selected_dates = prior_dates[-composite_sessions:] if composite_sessions else prior_dates
    latest = prior.iloc[-1].to_dict() if len(prior) else None
    previous = prior.iloc[-2].to_dict() if len(prior) >= 2 else None
    comparison = compare_daily_profiles(previous, latest) if previous and latest else None
    composite = build_composite_profile(histograms, selected_dates) if selected_dates else None

    return {
        "status": (
            "insufficient_prior_sessions_for_migration"
            if len(prior) < 2
            else "profile_descriptors_ready_for_manual_review"
        ),
        "target_session_date": target,
        "decision_cutoff_et": pd.Timestamp(f"{target} 09:30", tz=NY).isoformat(),
        "prior_completed_profile_count": int(len(prior)),
        "prior_profile_dates": prior_dates,
        "latest_completed_profile": latest,
        "prior_daily_comparison": comparison,
        "composite_profile": composite,
        "source_fidelity": {
            "cash_session": "09:30-16:00 America/New_York",
            "value_area_target_fraction": VALUE_AREA_FRACTION,
            "value_area_target_source_supported": True,
            "value_area_expansion_and_tie_break_exactly_source_verified": False,
            "profile_merge_dates_explicit": True,
            "regime_classification_is_manual": True,
            "p_shape_and_failed_auction_labels_are_manual": True,
            "lvn_significance_is_manual": True,
        },
        "trade_signal_generated": False,
        "automated_daily_bias": None,
        "pnl_generated": False,
        "live_authorized": False,
        "limitations": [
            "Only actual dated-contract executed prints are accepted; OHLCV is not substituted.",
            "The current local NQ tick inventory contains one session, insufficient for multi-day framing.",
            "The 68% target is stated in Fabio's video; exact value-area expansion/tie rules are not specified there.",
            "Composite-window selection and profile merging remain explicit/manual until the source rule is fully specified.",
            "This output is profile measurement and review context, not a strategy backtest or signal.",
        ],
    }


def main() -> None:
    files = sorted(SAMPLE_DIR.glob("NQ*_ticks.parquet"))
    if not files:
        raise FileNotFoundError(f"no NQ tick files in {SAMPLE_DIR}")
    frames = [pd.read_parquet(path) for path in files]
    symbols = sorted({str(symbol) for frame in frames for symbol in frame["symbol"].unique()})
    if len(symbols) != 1:
        raise ValueError(f"do not mix dated NQ contracts in one profile series: {symbols}")
    raw = pd.concat(frames, ignore_index=True).sort_values("ts").reset_index(drop=True)
    profiles, _ = build_daily_profiles(raw)
    last_date = pd.Timestamp(profiles["session_date"].max())
    target_date = (last_date + pd.Timedelta(days=1)).date().isoformat()
    context = build_framing_context(raw, target_date)
    DAILY_CSV.parent.mkdir(parents=True, exist_ok=True)
    profiles.to_csv(DAILY_CSV, index=False)
    report = {
        "instrument": symbols[0],
        "input_files": [path.name for path in files],
        "observed_sessions": int(len(profiles)),
        "observed_session_dates": profiles["session_date"].tolist(),
        "daily_profile_rows": profiles.to_dict(orient="records"),
        "next_session_context": context,
        "source_video": "https://www.youtube.com/watch?v=Pz8f0wWW12M",
        "source_transcript": "https://aivideotranscript.com/video/the-only-orderflow-guide-you-ll-ever-need-Pz8f0wWW12M",
        "source_transcript_quality": "YouTube auto-generated captions from Fabio's own video, retrieved via third-party transcript page",
    }
    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({
        "observed_sessions": len(profiles),
        "status": context["status"],
        "daily_csv": str(DAILY_CSV.relative_to(ROOT)),
        "report": str(REPORT.relative_to(ROOT)),
        "trade_signal_generated": False,
    }, indent=2))


if __name__ == "__main__":
    main()
