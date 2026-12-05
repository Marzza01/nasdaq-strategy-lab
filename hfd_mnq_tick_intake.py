"""Validation-only intake for Historical Futures Data MNQ tick Parquet files.

This module performs no network requests, authentication, purchases, or downloads.
It preserves vendor row order and nanosecond UTC timestamps.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


TICK_COLUMNS = (
    "ts", "price", "volume", "bid_sz", "ask_sz",
    "trade_count", "symbol", "exchange",
)
BAR_COLUMNS = ("ts", "open", "high", "low", "close", "volume", "trade_count")
TICK_SIZE = 0.25
DEFAULT_BATCH_SIZE = 250_000


def _utc_timestamp(value: str | pd.Timestamp) -> pd.Timestamp:
    result = pd.Timestamp(value)
    if result.tzinfo is None:
        result = result.tz_localize("UTC")
    else:
        result = result.tz_convert("UTC")
    return result


def _check_schema(schema: pa.Schema) -> None:
    missing = sorted(set(TICK_COLUMNS) - set(schema.names))
    if missing:
        raise ValueError(f"missing HFD tick columns: {missing}")
    if schema.field("ts").type != pa.timestamp("ns", tz="UTC"):
        raise ValueError("ts must be timestamp[ns, UTC]")
    if schema.field("price").type != pa.float64():
        raise ValueError("price must be float64")
    for name in ("volume", "bid_sz", "ask_sz", "trade_count"):
        if not pa.types.is_integer(schema.field(name).type):
            raise ValueError(f"{name} must be an integer field")
    for name in ("symbol", "exchange"):
        if not pa.types.is_string(schema.field(name).type):
            raise ValueError(f"{name} must be a string field")


def validate_frame(
    frame: pd.DataFrame,
    *,
    expected_symbol: str,
    expected_exchange: str = "CME",
) -> dict:
    """Validate one already-read batch without sorting or deduplicating it."""
    missing = sorted(set(TICK_COLUMNS) - set(frame.columns))
    if missing:
        raise ValueError(f"missing HFD tick columns: {missing}")
    if frame.empty:
        raise ValueError("empty tick batch")

    ts = pd.to_datetime(frame["ts"], utc=True, errors="raise", format="mixed")
    if ts.isna().any():
        raise ValueError("null timestamps")
    if not ts.is_monotonic_increasing:
        raise ValueError("tick timestamps are not nondecreasing")

    symbols = set(frame["symbol"].dropna().astype(str).unique())
    exchanges = set(frame["exchange"].dropna().astype(str).unique())
    if frame["symbol"].isna().any() or symbols != {expected_symbol}:
        raise ValueError(f"unexpected contract symbols: {sorted(symbols)}")
    if frame["exchange"].isna().any() or exchanges != {expected_exchange}:
        raise ValueError(f"unexpected exchanges: {sorted(exchanges)}")

    price = pd.to_numeric(frame["price"], errors="raise").to_numpy(dtype="float64")
    volume = pd.to_numeric(frame["volume"], errors="raise").to_numpy(dtype="int64")
    bid = pd.to_numeric(frame["bid_sz"], errors="raise").to_numpy(dtype="int64")
    ask = pd.to_numeric(frame["ask_sz"], errors="raise").to_numpy(dtype="int64")
    trade_count = pd.to_numeric(frame["trade_count"], errors="raise").to_numpy(dtype="int64")

    if not np.isfinite(price).all() or (price <= 0).any():
        raise ValueError("prices must be finite and positive")
    off_tick = np.abs(price / TICK_SIZE - np.rint(price / TICK_SIZE)) > 1e-7
    if off_tick.any():
        raise ValueError(f"prices outside the MNQ {TICK_SIZE} tick grid: {int(off_tick.sum())}")
    if (volume <= 0).any() or (trade_count <= 0).any():
        raise ValueError("volume and trade_count must be positive")
    if (bid < 0).any() or (ask < 0).any():
        raise ValueError("bid_sz and ask_sz cannot be negative")
    if (bid + ask > volume).any():
        raise ValueError("bid_sz + ask_sz exceeds volume")

    unclassified = volume - bid - ask
    return {
        "rows": int(len(frame)),
        "first_ts": ts.iloc[0].isoformat(),
        "last_ts": ts.iloc[-1].isoformat(),
        "price_min": float(price.min()),
        "price_max": float(price.max()),
        "volume_sum": int(volume.sum()),
        "trade_count_sum": int(trade_count.sum()),
        "bid_sz_sum": int(bid.sum()),
        "ask_sz_sum": int(ask.sum()),
        "unclassified_volume": int(unclassified.sum()),
        "unclassified_rows": int(np.count_nonzero(unclassified)),
        "duplicate_timestamp_rows": int(ts.duplicated(keep="first").sum()),
    }


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_file(
    path: str | Path,
    *,
    expected_symbol: str,
    expected_exchange: str = "CME",
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> dict:
    """Stream through a vendor Parquet file with bounded memory."""
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(source)
    parquet = pq.ParquetFile(source)
    _check_schema(parquet.schema_arrow)

    totals = {
        "rows": 0, "volume_sum": 0, "trade_count_sum": 0,
        "bid_sz_sum": 0, "ask_sz_sum": 0, "unclassified_volume": 0,
        "unclassified_rows": 0, "duplicate_timestamp_rows": 0,
    }
    first_ts = last_ts = None
    price_min = price_max = None

    for batch in parquet.iter_batches(
        batch_size=batch_size, columns=list(TICK_COLUMNS)
    ):
        frame = batch.to_pandas()
        stats = validate_frame(
            frame, expected_symbol=expected_symbol,
            expected_exchange=expected_exchange,
        )
        batch_first = pd.Timestamp(stats["first_ts"])
        batch_last = pd.Timestamp(stats["last_ts"])
        if last_ts is not None and batch_first < last_ts:
            raise ValueError("tick timestamps are not ordered across Parquet batches")
        if last_ts is not None and batch_first == last_ts:
            totals["duplicate_timestamp_rows"] += 1
        if first_ts is None:
            first_ts = batch_first
        last_ts = batch_last

        for key in (
            "rows", "volume_sum", "trade_count_sum", "bid_sz_sum",
            "ask_sz_sum", "unclassified_volume", "unclassified_rows",
            "duplicate_timestamp_rows",
        ):
            totals[key] += stats[key]
        price_min = stats["price_min"] if price_min is None else min(price_min, stats["price_min"])
        price_max = stats["price_max"] if price_max is None else max(price_max, stats["price_max"])

    if totals["rows"] == 0:
        raise ValueError("empty Parquet file")

    return {
        "status": "pass",
        "file": str(source),
        "bytes": int(source.stat().st_size),
        "sha256": _sha256(source),
        "expected_symbol": expected_symbol,
        "expected_exchange": expected_exchange,
        "rows": totals["rows"],
        "first_ts": first_ts.isoformat(),
        "last_ts": last_ts.isoformat(),
        "price_min": price_min,
        "price_max": price_max,
        "volume_sum": totals["volume_sum"],
        "trade_count_sum": totals["trade_count_sum"],
        "bid_sz_sum": totals["bid_sz_sum"],
        "ask_sz_sum": totals["ask_sz_sum"],
        "unclassified_volume": totals["unclassified_volume"],
        "unclassified_rows": totals["unclassified_rows"],
        "delta_classification_complete": totals["unclassified_volume"] == 0,
        "duplicate_timestamp_rows": totals["duplicate_timestamp_rows"],
        "timestamp_order": "nondecreasing; source row order retained",
        "row_semantics": "one record may represent multiple trades; use trade_count",
    }


def reconcile_10s(
    tick_path: str | Path,
    bars_path: str | Path,
    *,
    date: str,
    expected_symbol: str,
) -> dict:
    """Rebuild one UTC day's 10-second OHLCV from ticks and compare supplied bars."""
    start = _utc_timestamp(date).normalize()
    end = start + pd.Timedelta(days=1)
    ticks = pd.read_parquet(tick_path, columns=list(TICK_COLUMNS))
    ticks["ts"] = pd.to_datetime(ticks["ts"], utc=True, errors="raise", format="mixed")
    ticks = ticks.loc[(ticks["ts"] >= start) & (ticks["ts"] < end)].copy()
    if ticks.empty:
        raise ValueError(f"no ticks in UTC date {date}")
    validate_frame(ticks, expected_symbol=expected_symbol)

    bars = pd.read_parquet(bars_path, columns=list(BAR_COLUMNS))
    bars["ts"] = pd.to_datetime(bars["ts"], utc=True, errors="raise", format="mixed")
    bars = bars.loc[(bars["ts"] >= start) & (bars["ts"] < end)].copy()
    if bars.empty:
        raise ValueError(f"no supplied 10-second bars in UTC date {date}")
    if not bars["ts"].is_monotonic_increasing or bars["ts"].duplicated().any():
        raise ValueError("supplied 10-second bars must be ordered and unique")

    rebuilt = (
        ticks.set_index("ts")
        .resample("10s", origin="epoch", label="left", closed="left")
        .agg(
            open=("price", "first"), high=("price", "max"),
            low=("price", "min"), close=("price", "last"),
            volume=("volume", "sum"), trade_count=("trade_count", "sum"),
        )
        .dropna(subset=["open"])
        .reset_index()
    )
    merged = rebuilt.merge(
        bars, on="ts", how="outer", suffixes=("_ticks", "_bars"), indicator=True
    )
    missing = int((merged["_merge"] == "left_only").sum())
    extra = int((merged["_merge"] == "right_only").sum())
    both = merged.loc[merged["_merge"] == "both"]
    mismatches = {}
    max_abs_diff = {}
    for field in ("open", "high", "low", "close", "volume", "trade_count"):
        left = pd.to_numeric(both[f"{field}_ticks"], errors="raise")
        right = pd.to_numeric(both[f"{field}_bars"], errors="raise")
        diff = (left - right).abs()
        mismatches[field] = int((diff > 0).sum())
        max_abs_diff[field] = float(diff.max()) if len(diff) else None

    status = "pass" if missing == 0 and extra == 0 and not any(mismatches.values()) else "fail"
    return {
        "status": status,
        "date_utc": str(start.date()),
        "tick_rows_in_day": int(len(ticks)),
        "rebuilt_10s_bars": int(len(rebuilt)),
        "supplied_10s_bars": int(len(bars)),
        "matched_bars": int(len(both)),
        "missing_bars": missing,
        "extra_bars": extra,
        "field_mismatches": mismatches,
        "max_absolute_difference": max_abs_diff,
        "compared_fields": list(BAR_COLUMNS[1:]),
    }


def extract_window(
    source_path: str | Path,
    destination: str | Path,
    *,
    expected_symbol: str,
    start: str,
    end: str,
    expected_exchange: str = "CME",
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> dict:
    """Stream a UTC window from a full contract file without reordering rows."""
    source = Path(source_path)
    dest = Path(destination)
    start_ts, end_ts = _utc_timestamp(start), _utc_timestamp(end)
    if start_ts >= end_ts:
        raise ValueError("window start must be earlier than end")
    if dest.exists():
        raise FileExistsError(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)

    parquet = pq.ParquetFile(source)
    _check_schema(parquet.schema_arrow)
    output_schema = pa.schema([parquet.schema_arrow.field(name) for name in TICK_COLUMNS])
    temporary = dest.with_suffix(dest.suffix + ".tmp")
    if temporary.exists():
        raise FileExistsError(temporary)

    selected_rows = scanned_rows = 0
    previous_ts = None
    writer = None
    try:
        for batch in parquet.iter_batches(
            batch_size=batch_size, columns=list(TICK_COLUMNS)
        ):
            frame = batch.to_pandas()
            stats = validate_frame(
                frame, expected_symbol=expected_symbol,
                expected_exchange=expected_exchange,
            )
            first, last = pd.Timestamp(stats["first_ts"]), pd.Timestamp(stats["last_ts"])
            if previous_ts is not None and first < previous_ts:
                raise ValueError("tick timestamps are not ordered across Parquet batches")
            previous_ts = last
            scanned_rows += len(frame)
            mask = (frame["ts"] >= start_ts) & (frame["ts"] < end_ts)
            if not mask.any():
                continue
            chosen = batch.filter(pa.array(mask.to_numpy(dtype=bool)))
            if writer is None:
                writer = pq.ParquetWriter(temporary, output_schema)
            writer.write_batch(chosen)
            selected_rows += chosen.num_rows
        if writer is not None:
            writer.close()
            writer = None
        if selected_rows == 0:
            raise ValueError("no rows found in requested UTC window")
        os.replace(temporary, dest)
    except BaseException:
        if writer is not None:
            writer.close()
        temporary.unlink(missing_ok=True)
        raise

    return {
        "status": "pass",
        "source": str(source),
        "destination": str(dest),
        "symbol": expected_symbol,
        "start_utc": start_ts.isoformat(),
        "end_utc_exclusive": end_ts.isoformat(),
        "source_rows_scanned": scanned_rows,
        "selected_rows": selected_rows,
        "bytes": int(dest.stat().st_size),
        "sha256": _sha256(dest),
        "row_order": "preserved; no sort or deduplication",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate", help="stream-validate a full tick Parquet file")
    validate.add_argument("--ticks", required=True, type=Path)
    validate.add_argument("--symbol", required=True)
    validate.add_argument("--output", type=Path)

    sample = sub.add_parser("sample-audit", help="validate ticks and reconcile one UTC day to 10s bars")
    sample.add_argument("--ticks", required=True, type=Path)
    sample.add_argument("--symbol", required=True)
    sample.add_argument("--bars-10s", required=True, type=Path)
    sample.add_argument("--date", required=True, help="UTC date, YYYY-MM-DD")
    sample.add_argument("--output", type=Path)

    extract = sub.add_parser("extract", help="extract one UTC window from a full contract file")
    extract.add_argument("--ticks", required=True, type=Path)
    extract.add_argument("--symbol", required=True)
    extract.add_argument("--start", required=True, help="inclusive ISO-8601 UTC timestamp")
    extract.add_argument("--end", required=True, help="exclusive ISO-8601 UTC timestamp")
    extract.add_argument("--destination", required=True, type=Path)

    args = parser.parse_args()
    if args.command == "validate":
        result = validate_file(args.ticks, expected_symbol=args.symbol)
    elif args.command == "sample-audit":
        validation = validate_file(args.ticks, expected_symbol=args.symbol)
        reconciliation = reconcile_10s(
            args.ticks, args.bars_10s, date=args.date,
            expected_symbol=args.symbol,
        )
        result = {
            "status": "pass" if validation["status"] == "pass" and reconciliation["status"] == "pass" else "fail",
            "validation": validation,
            "reconciliation": reconciliation,
            "limitations": [
                "A free sample validates the file schema and internal bar consistency, not exchange completeness.",
                "This sample date is not one of the six Fede candidate events.",
                "No manual model adjudication or trading signal is produced.",
            ],
        }
    else:
        result = extract_window(
            args.ticks, args.destination, expected_symbol=args.symbol,
            start=args.start, end=args.end,
        )

    rendered = json.dumps(result, indent=2)
    print(rendered)
    output = getattr(args, "output", None)
    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered + "\n", encoding="utf-8")
    if result["status"] != "pass":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
