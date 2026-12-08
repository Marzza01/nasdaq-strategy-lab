"""Compare the Sep 25 F01 evidence at fixed UTC bar-open timestamps."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from fede_b2026_ten_second_provenance_reconciliation import file_hash

ROOT = Path(__file__).resolve().parent
HFD = Path("data/mnq/cme.mnq.bars.10s.2026-09.parquet")
WINDOW = Path("data/derived/fede_full_session/MNQ_2026_window_bars.parquet")
FULL = Path("data/multialphas_sample/MNQ_1m_sample.csv")
OUT = Path("reports/fede_f01_sep25_bar_reconciliation_2026-12-06.json")
DAY = "2026-09-25"
OHLCV = ("open", "high", "low", "close", "volume")
LANDMARKS = (
    "05:31", "05:32", "05:33", "13:29", "13:30", "13:31",
    "14:04", "14:05", "14:14", "14:15",
)


def validate(frame, stamp, fields):
    if frame[stamp].isna().any() or frame[stamp].duplicated().any():
        raise ValueError("missing or duplicate times")
    if not np.isfinite(frame[list(fields)].to_numpy(dtype=float)).all():
        raise ValueError("non-finite or missing bar field")


def aggregate_minute(bars, minute):
    expected = list(pd.date_range(minute, periods=6, freq="10s"))
    if list(bars.index) != expected:
        raise ValueError("unaligned or incomplete 10s minute")
    validate(bars.reset_index(), bars.index.name, (*OHLCV, "trade_count"))
    return dict(open=float(bars.open.iloc[0]), high=float(bars.high.max()),
                low=float(bars.low.min()), close=float(bars.close.iloc[-1]),
                volume=int(bars.volume.sum()))


def build(root=ROOT):
    sub = pd.read_parquet(root / HFD).set_index("ts")
    window = pd.read_parquet(root / WINDOW).set_index("timestamp_utc")
    full = pd.read_csv(root / FULL)
    full["timestamp"] = pd.to_datetime(full.timestamp, utc=True, errors="raise")
    full = full.set_index("timestamp")
    rows = []
    for landmark in LANDMARKS:
        start = pd.Timestamp(f"{DAY} {landmark}", tz="UTC")
        raw = sub.loc[(sub.index >= start) & (sub.index < start + pd.Timedelta(minutes=1))]
        aggregate = aggregate_minute(raw, start)
        compared = {}
        for name, reference in (("window_1m", window), ("sample_1m", full)):
            selection = reference.loc[reference.index == start]
            if selection.empty:
                compared[name] = {"present": False}
                continue
            validate(selection.reset_index(), selection.index.name, OHLCV)
            other = {k: float(selection.iloc[0][k]) for k in OHLCV}
            compared[name] = {
                "present": True,
                "bar": other,
                "mismatch_fields": [k for k in OHLCV if other[k] != aggregate[k]],
            }
        rows.append({
            "bar_start_utc": start.isoformat(),
            "bar_start_et": start.tz_convert("America/New_York").isoformat(),
            "bar_10s_aggregate": aggregate,
            "references": compared,
        })
    return {
        "date": DAY,
        "purpose": "F01 observation only; the two minute references are not asserted independent",
        "sources": [{"path": p.as_posix(), "sha256": file_hash(root / p)} for p in (HFD, WINDOW, FULL)],
        "rows": rows,
        "interpretation": {
            "scope": "Ten selected comparison minutes, not an all-session audit or raw trades.",
            "time_basis": "UTC bar opens; comparison labels do not shift candidate confirmation times.",
            "original_fede_replay_matched": False, "manual_adjudication": False,
            "trade_signals": 0, "backtest_trades": 0,
        },
    }


if __name__ == "__main__":
    result = build()
    (ROOT / OUT).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for row in result["rows"]:
        print(row["bar_start_et"], {k: x.get("mismatch_fields", "outside/absent")
                                   for k, x in row["references"].items()})
