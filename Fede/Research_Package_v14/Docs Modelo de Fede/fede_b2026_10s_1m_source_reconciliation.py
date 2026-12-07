#!/usr/bin/env python3
"""Reconcile HFD 10-second MNQ bars against the project's 1-minute MNQ source.

Place this file in the NASDAQ Strategy Lab repository root and run:
    python fede_b2026_10s_1m_source_reconciliation.py

The script does not adjudicate a trade or alter strategy rules. It only compares
OHLCV for the same minute timestamps and reports missing/incomplete/mismatched
bars. All timestamps are normalized to UTC for joining and shown in New York time.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ET = ZoneInfo("America/New_York")
DEFAULT_DATE = "2026-09-25"
TEN_SECOND_RELATIVE = Path("data/mnq/cme.mnq.bars.10s.2026-09.parquet")
ONE_MINUTE_RELATIVE = Path(
    "data/derived/fede_full_session/MNQ_2026_window_bars.parquet"
)
REPORT_DIR = Path("reports")
REPORT_STEM = "fede_b2026_20260925_10s_vs_1m_source_reconciliation_2026-12-05"
PRICE_FIELDS = ("open", "high", "low", "close")
OHLCV_FIELDS = (*PRICE_FIELDS, "volume")
PRICE_ATOL = 1e-9


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _parse_explicit_timezone_to_utc(
    values: pd.Series,
    *,
    source_label: str,
    column_name: str,
) -> pd.Series:
    """Parse timestamps only when each source value declares a timezone.

    `pd.to_datetime(..., utc=True)` silently treats timezone-naive values as
    UTC. That is unsafe for market data because naive New York timestamps can
    be shifted into the wrong minute. Reject ambiguity instead of guessing.
    """
    if isinstance(values.dtype, pd.DatetimeTZDtype):
        parsed = values
        if parsed.isna().any():
            raise ValueError(f"{source_label} contains invalid timestamps")
        return parsed.dt.tz_convert("UTC")

    if pd.api.types.is_datetime64_dtype(values.dtype):
        if values.isna().any():
            raise ValueError(f"{source_label} contains invalid timestamps")
        raise ValueError(
            f"{source_label} source {column_name} timestamps are timezone-naive; "
            "an explicit timezone is required"
        )

    normalized: list[pd.Timestamp] = []
    for index, value in values.items():
        if pd.isna(value):
            raise ValueError(
                f"{source_label} contains invalid timestamps at rows {[index]}"
            )
        try:
            stamp = pd.Timestamp(value)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(
                f"{source_label} source contains invalid {column_name} timestamps "
                f"at rows {[index]}"
            ) from exc
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError(
                f"{source_label} source {column_name} timestamps are timezone-naive; "
                "an explicit timezone is required"
            )
        normalized.append(stamp.tz_convert("UTC"))

    return pd.Series(
        pd.to_datetime(normalized, utc=True),
        index=values.index,
        name=values.name,
    )


def _timestamp_grid_is_complete(values: pd.Series) -> bool:
    stamps = pd.to_datetime(values, utc=True).sort_values().tolist()
    if len(stamps) != 6:
        return False
    # Pandas Timestamp stores sub-microsecond precision separately from
    # ``microsecond``.  Check ``nanosecond`` too, otherwise a grid such as
    # 00:00:00.000000001, 00:00:10.000000001, ... could be accepted as a
    # complete minute even though every bar is off the canonical boundary.
    if (
        stamps[0].second != 0
        or stamps[0].microsecond != 0
        or stamps[0].nanosecond != 0
    ):
        return False
    return all(
        (stamps[index + 1] - stamps[index]) == pd.Timedelta(seconds=10)
        for index in range(5)
    )


def _validate_ohlcv_values(
    frame: pd.DataFrame,
    *,
    source_label: str,
    require_trade_count: bool,
) -> pd.DataFrame:
    """Return a numeric copy after rejecting malformed or impossible OHLCV rows.

    This checks data integrity only. It does not repair bars, infer missing
    values, or impose any trading signal/market-structure rule.
    """
    required = [*OHLCV_FIELDS]
    if require_trade_count:
        required.append("trade_count")
    missing = set(required) - set(frame.columns)
    if missing:
        raise ValueError(f"{source_label} source is missing numeric columns: {sorted(missing)}")

    result = frame.copy()
    numeric: dict[str, pd.Series] = {}
    for column in required:
        values = pd.to_numeric(result[column], errors="coerce")
        array = values.to_numpy(dtype=float, na_value=np.nan)
        invalid = ~np.isfinite(array)
        if invalid.any():
            rows = result.index[invalid].tolist()[:5]
            raise ValueError(
                f"{source_label} source contains null, non-numeric, or non-finite "
                f"{column} values at rows {rows}"
            )
        numeric[column] = values
        result[column] = values

    high = numeric["high"]
    low = numeric["low"]
    upper_bound = pd.concat(
        [numeric["open"], numeric["close"], low], axis=1
    ).max(axis=1)
    lower_bound = pd.concat(
        [numeric["open"], numeric["close"], high], axis=1
    ).min(axis=1)
    invalid_ohlc = (high < upper_bound) | (low > lower_bound) | (high < low)
    if invalid_ohlc.any():
        rows = result.index[invalid_ohlc].tolist()[:5]
        raise ValueError(
            f"{source_label} source contains inconsistent OHLC relationships at rows {rows}"
        )

    if (numeric["volume"] < 0).any():
        rows = result.index[numeric["volume"] < 0].tolist()[:5]
        raise ValueError(f"{source_label} source contains negative volume at rows {rows}")

    if require_trade_count:
        trade_count = numeric["trade_count"]
        invalid_trade_count = (trade_count < 0) | (trade_count % 1 != 0)
        if invalid_trade_count.any():
            rows = result.index[invalid_trade_count].tolist()[:5]
            raise ValueError(
                f"{source_label} source contains negative or non-integer trade_count at rows {rows}"
            )

    return result


def aggregate_10s_bars(ten_second: pd.DataFrame) -> pd.DataFrame:
    """Aggregate six 10-second bars into each minute; never fill missing bars."""
    required = {
        "ts", "open", "high", "low", "close", "volume", "trade_count"
    }
    missing = required - set(ten_second.columns)
    if missing:
        raise ValueError(f"10-second source is missing columns: {sorted(missing)}")

    frame = _validate_ohlcv_values(
        ten_second, source_label="10-second", require_trade_count=True
    )
    frame["ts"] = _parse_explicit_timezone_to_utc(
        frame["ts"], source_label="10-second", column_name="ts"
    )

    frame = frame.sort_values("ts").reset_index(drop=True)
    if frame["ts"].duplicated().any():
        raise ValueError("10-second source contains duplicate timestamps")

    frame["minute_utc"] = frame["ts"].dt.floor("min")
    grouped = frame.groupby("minute_utc", sort=True)

    result = grouped.agg(
        ten_second_rows=("ts", "size"),
        open=("open", "first"),
        high=("high", "max"),
        low=("low", "min"),
        close=("close", "last"),
        volume=("volume", "sum"),
        trade_count=("trade_count", "sum"),
        first_10s_utc=("ts", "min"),
        last_10s_utc=("ts", "max"),
    ).reset_index()

    grid = grouped["ts"].apply(_timestamp_grid_is_complete)
    result["ten_second_grid_complete"] = result["minute_utc"].map(grid).fillna(False)
    result["ten_second_grid_complete"] = result[
        "ten_second_grid_complete"
    ].astype(bool)
    return result


def reconcile_frames(
    ten_second_minutes: pd.DataFrame,
    one_minute: pd.DataFrame,
) -> pd.DataFrame:
    """Join by UTC minute start and classify each source pair."""
    required = {"timestamp_utc", *OHLCV_FIELDS}
    missing = required - set(one_minute.columns)
    if missing:
        raise ValueError(f"1-minute source is missing columns: {sorted(missing)}")

    ten = _validate_ohlcv_values(
        ten_second_minutes, source_label="aggregated 10-second", require_trade_count=True
    )
    one = _validate_ohlcv_values(
        one_minute, source_label="1-minute", require_trade_count=False
    )

    ten["minute_utc"] = _parse_explicit_timezone_to_utc(
        ten["minute_utc"],
        source_label="aggregated 10-second",
        column_name="minute_utc",
    )
    one["timestamp_utc"] = _parse_explicit_timezone_to_utc(
        one["timestamp_utc"],
        source_label="1-minute",
        column_name="timestamp_utc",
    )
    ten_not_minute_start = (
        ten["minute_utc"].dt.second.ne(0)
        | ten["minute_utc"].dt.microsecond.ne(0)
        | ten["minute_utc"].dt.nanosecond.ne(0)
    )
    one_not_minute_start = (
        one["timestamp_utc"].dt.second.ne(0)
        | one["timestamp_utc"].dt.microsecond.ne(0)
        | one["timestamp_utc"].dt.nanosecond.ne(0)
    )
    if ten_not_minute_start.any():
        rows = ten.index[ten_not_minute_start].tolist()[:5]
        raise ValueError(f"Aggregated 10-second source has timestamps not aligned to UTC minute starts at rows {rows}")
    if one_not_minute_start.any():
        rows = one.index[one_not_minute_start].tolist()[:5]
        raise ValueError(f"1-minute source has timestamps not aligned to UTC minute starts at rows {rows}")
    if ten["minute_utc"].duplicated().any():
        raise ValueError("Aggregated 10-second data has duplicate minute timestamps")
    if one["timestamp_utc"].duplicated().any():
        raise ValueError("1-minute source has duplicate timestamps")

    one = one.rename(columns={"timestamp_utc": "minute_utc"})
    merged = ten.merge(
        one[["minute_utc", *OHLCV_FIELDS]],
        on="minute_utc",
        how="outer",
        suffixes=("_10s", "_1m"),
        indicator=True,
        validate="one_to_one",
    )
    merged["minute_et"] = merged["minute_utc"].dt.tz_convert(ET)
    both = merged["_merge"].eq("both")
    complete = merged["ten_second_grid_complete"].astype("boolean").fillna(False).astype(bool)
    comparable = both & complete

    mismatch_fields: list[list[str]] = [[] for _ in range(len(merged))]
    for field in OHLCV_FIELDS:
        left = pd.to_numeric(merged[f"{field}_10s"], errors="coerce")
        right = pd.to_numeric(merged[f"{field}_1m"], errors="coerce")
        delta = left - right
        merged[f"delta_{field}"] = delta

        if field in PRICE_FIELDS:
            equal = np.isclose(
                left.to_numpy(dtype=float),
                right.to_numpy(dtype=float),
                rtol=0.0,
                atol=PRICE_ATOL,
                equal_nan=False,
            )
        else:
            equal = left.eq(right).fillna(False).to_numpy(dtype=bool)

        merged[f"{field}_match"] = comparable.to_numpy() & equal
        for index, is_equal in enumerate(equal):
            if comparable.iloc[index] and not bool(is_equal):
                mismatch_fields[index].append(field)

    merged["mismatch_fields"] = [
        ",".join(fields) for fields in mismatch_fields
    ]
    merged["match_all_ohlcv"] = (
        comparable
        & merged[[f"{field}_match" for field in OHLCV_FIELDS]].all(axis=1)
    )

    def classify(row: pd.Series) -> str:
        if row["_merge"] == "left_only":
            return "missing_1m_source_bar"
        if row["_merge"] == "right_only":
            return "missing_10s_source_minute"
        if not bool(row["ten_second_grid_complete"]):
            return "incomplete_10s_minute"
        if bool(row["match_all_ohlcv"]):
            return "exact_ohlcv_match"
        return "ohlcv_mismatch"

    merged["reconciliation_status"] = merged.apply(classify, axis=1)
    return merged.sort_values("minute_utc").reset_index(drop=True)


def _focus_mask(frame: pd.DataFrame) -> pd.Series:
    et = frame["minute_et"]
    hm = et.dt.hour * 60 + et.dt.minute
    # Inclusive minute-start windows: 01:30–01:34, 02:05–02:10,
    # and 09:00–09:35 ET.
    sweep = (hm >= 90) & (hm < 95)
    poi = (hm >= 125) & (hm < 131)
    open_sequence = (hm >= 9 * 60) & (hm < 9 * 60 + 36)
    return sweep | poi | open_sequence


def _source_metadata(path: Path, rows: int, timestamp_range: list[str]) -> dict[str, Any]:
    return {
        "path": str(path),
        "rows_read": int(rows),
        "sha256": sha256_file(path),
        "timestamp_range_utc": timestamp_range,
    }


def run(root: Path, trading_date: str = DEFAULT_DATE) -> dict[str, Any]:
    ten_path = root / TEN_SECOND_RELATIVE
    one_path = root / ONE_MINUTE_RELATIVE
    if not ten_path.is_file():
        raise FileNotFoundError(f"Missing 10-second source: {ten_path}")
    if not one_path.is_file():
        raise FileNotFoundError(f"Missing 1-minute source: {one_path}")

    day_start_et = pd.Timestamp(f"{trading_date} 00:00:00", tz=ET)
    day_end_et = day_start_et + pd.Timedelta(days=1)
    day_start_utc = day_start_et.tz_convert("UTC")
    day_end_utc = day_end_et.tz_convert("UTC")

    ten_all = pd.read_parquet(ten_path)
    one_all = pd.read_parquet(one_path)

    if "ts" not in ten_all.columns:
        raise ValueError("10-second Parquet is missing ts")
    if "timestamp_utc" not in one_all.columns:
        raise ValueError("1-minute Parquet is missing timestamp_utc")

    ten_all["ts"] = _parse_explicit_timezone_to_utc(
        ten_all["ts"], source_label="10-second Parquet", column_name="ts"
    )
    one_all["timestamp_utc"] = _parse_explicit_timezone_to_utc(
        one_all["timestamp_utc"],
        source_label="1-minute Parquet",
        column_name="timestamp_utc",
    )

    ten_day = ten_all[
        (ten_all["ts"] >= day_start_utc) & (ten_all["ts"] < day_end_utc)
    ].copy()
    one_day = one_all[
        (one_all["timestamp_utc"] >= day_start_utc)
        & (one_all["timestamp_utc"] < day_end_utc)
    ].copy()

    ten_minutes = aggregate_10s_bars(ten_day)
    reconciled = reconcile_frames(ten_minutes, one_day)

    report_dir = root / REPORT_DIR
    report_dir.mkdir(parents=True, exist_ok=True)
    date_slug = trading_date.replace("-", "")
    stem = REPORT_STEM.replace("20260925", date_slug)
    full_csv = report_dir / f"{stem}_full_day.csv"
    focus_csv = report_dir / f"{stem}_focus_windows.csv"
    json_path = report_dir / f"{stem}.json"
    md_path = root / f"FEDE_B2026_{date_slug}_SOURCE_RECONCILIATION_2026-12-05.md"

    output_columns = [
        "minute_utc", "minute_et", "ten_second_rows",
        "ten_second_grid_complete", "open_10s", "high_10s", "low_10s",
        "close_10s", "volume_10s", "trade_count", "open_1m", "high_1m",
        "low_1m", "close_1m", "volume_1m", "delta_open", "delta_high",
        "delta_low", "delta_close", "delta_volume", "mismatch_fields",
        "reconciliation_status",
    ]
    for column in output_columns:
        if column not in reconciled.columns:
            reconciled[column] = pd.NA

    reconciled[output_columns].to_csv(full_csv, index=False)
    focus = reconciled.loc[_focus_mask(reconciled)].copy()
    focus[output_columns].to_csv(focus_csv, index=False)

    status_counts = (
        reconciled["reconciliation_status"].value_counts(dropna=False).to_dict()
    )
    exact = int(status_counts.get("exact_ohlcv_match", 0))
    mismatches = int(status_counts.get("ohlcv_mismatch", 0))
    incomplete = int(status_counts.get("incomplete_10s_minute", 0))
    missing_1m = int(status_counts.get("missing_1m_source_bar", 0))
    missing_10s = int(status_counts.get("missing_10s_source_minute", 0))
    common = exact + mismatches + incomplete
    comparable = exact + mismatches

    if comparable == 0:
        overall_status = "NOT_COMPARABLE"
    elif mismatches or incomplete or missing_1m or missing_10s:
        overall_status = "DISCREPANCIES_OR_COVERAGE_GAPS"
    else:
        overall_status = "OHLCV_MATCH_ON_ALL_COMMON_COMPLETE_MINUTES"

    ten_range = (
        [ten_all["ts"].min().isoformat(), ten_all["ts"].max().isoformat()]
        if not ten_all.empty else []
    )
    one_range = (
        [
            one_all["timestamp_utc"].min().isoformat(),
            one_all["timestamp_utc"].max().isoformat(),
        ]
        if not one_all.empty else []
    )
    summary = {
        "status": overall_status,
        "trading_date": trading_date,
        "timezone_display": "America/New_York",
        "join_key": "UTC minute start",
        "aggregation_rule": (
            "10-second open=first; high=max; low=min; close=last; "
            "volume=sum; no interpolation or forward-fill"
        ),
        "price_tolerance": PRICE_ATOL,
        "source_10s": {
            **_source_metadata(ten_path, len(ten_all), ten_range),
            "dataset_description": "HFD monthly MNQ 10-second continuous-contract Parquet",
        },
        "source_1m": {
            **_source_metadata(one_path, len(one_all), one_range),
            "dataset_description": (
                "MNQ 1-minute sample derived by fede_full_session_data.py "
                "from data/multialphas_sample/MNQ_1m_sample.csv"
            ),
        },
        "rows_for_date": {
            "10s_bars": int(len(ten_day)),
            "10s_aggregated_minutes": int(len(ten_minutes)),
            "1m_source_bars": int(len(one_day)),
            "joined_minutes": int(len(reconciled)),
            "common_minutes": common,
            "comparable_complete_minutes": comparable,
        },
        "minute_status_counts": {
            str(key): int(value) for key, value in status_counts.items()
        },
        "focus_window_status_counts": {
            str(key): int(value)
            for key, value in focus["reconciliation_status"]
            .value_counts(dropna=False).to_dict().items()
        },
        "decision_guard": (
            "Do not mix the two sources for event adjudication until every "
            "minute used by the event has an explained comparison result. "
            "An OHLCV match does not authenticate the source contract or "
            "prove that the original trader took the trade."
        ),
        "outputs": {
            "full_day_csv": str(full_csv.relative_to(root)),
            "focus_windows_csv": str(focus_csv.relative_to(root)),
            "json": str(json_path.relative_to(root)),
            "markdown": str(md_path.relative_to(root)),
        },
    }
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    lines = [
        f"# Fede B-2026 — reconciliación HFD 10s vs fuente MNQ 1m ({trading_date})",
        "",
        f"**Estado:** `{overall_status}`",
        "",
        "## Alcance",
        "",
        "Comparación independiente de las barras MNQ de 10 segundos de HFD "
        "con las barras de un minuto del expediente derivado de la muestra "
        "MultiAlphas. Se unen por inicio de minuto UTC; ET se utiliza solo "
        "para presentar los horarios.",
        "",
        "La agregación 10s usa open inicial, high máximo, low mínimo, close "
        "final y suma de volumen. No rellena minutos incompletos.",
        "",
        "## Cobertura y resultados",
        "",
        f"- Barras 10s del día: {len(ten_day)}",
        f"- Minutos agregados desde 10s: {len(ten_minutes)}",
        f"- Barras 1m de la fuente independiente: {len(one_day)}",
        f"- Minutos unidos: {len(reconciled)}",
        f"- Minutos comparables y completos: {comparable}",
        f"- Coincidencias OHLCV exactas: {exact}",
        f"- Discrepancias OHLCV: {mismatches}",
        f"- Minutos 10s incompletos: {incomplete}",
        f"- Minutos sin barra 1m: {missing_1m}",
        f"- Minutos sin agregado 10s: {missing_10s}",
        "",
        "## Huellas de las fuentes",
        "",
        f"- HFD 10s SHA-256: `{summary['source_10s']['sha256']}`",
        f"- Fuente 1m SHA-256: `{summary['source_1m']['sha256']}`",
        "",
        "## Guardrail",
        "",
        summary["decision_guard"],
        "",
        "Este informe no adjudica M1/M2/M3, no valida un POI, no crea una "
        "señal ni modifica reglas de la estrategia.",
        "",
        "## Archivos generados",
        "",
        f"- `{full_csv.relative_to(root)}`",
        f"- `{focus_csv.relative_to(root)}`",
        f"- `{json_path.relative_to(root)}`",
        "",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parent,
        help="Repository root (defaults to the folder containing this script).",
    )
    parser.add_argument("--date", default=DEFAULT_DATE, help="Trading date in YYYY-MM-DD.")
    args = parser.parse_args()
    result = run(args.root.resolve(), args.date)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
