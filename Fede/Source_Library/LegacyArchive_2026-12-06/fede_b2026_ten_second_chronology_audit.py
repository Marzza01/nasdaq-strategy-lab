from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent
ET = ZoneInfo("America/New_York")
TEN_SECOND_DIR = ROOT / "data" / "mnq"
MINUTE_FILE = ROOT / "data" / "derived" / "fede_full_session" / "MNQ_2026_window_bars.parquet"
JSON_OUT = ROOT / "reports" / "fede_b2026_ten_second_chronology_audit_2026-12-05.json"
CSV_OUT = ROOT / "reports" / "fede_b2026_ten_second_event_bars_2026-12-05.csv"
MD_OUT = ROOT / "FEDE_B2026_TEN_SECOND_CHRONOLOGY_RECHECK_2026-12-05.md"

CASES = [
    {
        "date": "2026-10-07",
        "minute_start_et": "10:25:00",
        "logged_event_available_et": "10:26:00",
        "level_name": "prev_week_high",
        "level": 31282.75,
        "side": "high",
        "direction": "short",
        "window": "ny_am_0930_1100",
    },
    {
        "date": "2026-10-14",
        "minute_start_et": "08:35:00",
        "logged_event_available_et": "08:36:00",
        "level_name": "prev_day_low",
        "level": 30591.25,
        "side": "low",
        "direction": "long",
        "window": "asia_0800_0930",
    },
]

SIX_EVENT_DATES = [
    "2026-06-03",
    "2026-07-31",
    "2026-08-07",
    "2026-09-25",
    "2026-10-07",
    "2026-10-14",
]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _file_metadata(path: Path) -> dict[str, Any]:
    pf = pq.ParquetFile(path)
    md = pf.metadata
    return {
        "filename": path.name,
        "rows": md.num_rows,
        "created_by": md.created_by,
        "embedded_key_value_metadata_present": bool(md.metadata),
        "embedded_key_value_metadata": md.metadata,
        "sha256": _sha256(path),
    }


def _iso(value: pd.Timestamp) -> str:
    return value.isoformat()


def _inside_close(close: float, level: float, side: str) -> bool:
    return close < level if side == "high" else close > level


def _crossed_level(row: pd.Series, level: float, side: str) -> bool:
    return float(row["high"]) > level if side == "high" else float(row["low"]) < level


def _audit_case(case: dict[str, Any], ten_second: pd.DataFrame, minute: pd.DataFrame) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    start = pd.Timestamp(f"{case['date']} {case['minute_start_et']}", tz=ET)
    event_available = pd.Timestamp(f"{case['date']} {case['logged_event_available_et']}", tz=ET)
    prior_start = start - pd.Timedelta(seconds=10)
    end = start + pd.Timedelta(minutes=1)

    local_rows = ten_second[(ten_second["ts_local"] >= prior_start) & (ten_second["ts_local"] < end)].copy()
    local_rows = local_rows.sort_values("ts_local").reset_index(drop=True)
    if len(local_rows) != 7:
        raise AssertionError(f"{case['date']} expected 7 ten-second rows including the prior bar, found {len(local_rows)}")
    diffs = local_rows["ts_local"].diff().dropna().dt.total_seconds().tolist()
    if diffs != [10.0] * 6:
        raise AssertionError(f"{case['date']} ten-second timestamps are not contiguous: {diffs}")

    event_rows = local_rows[local_rows["ts_local"] >= start].copy().reset_index(drop=True)
    if len(event_rows) != 6:
        raise AssertionError(f"{case['date']} expected six ten-second bars in the minute, found {len(event_rows)}")

    minute_rows = minute[minute["timestamp_local"] == start]
    if len(minute_rows) != 1:
        raise AssertionError(f"{case['date']} expected exactly one matching one-minute bar, found {len(minute_rows)}")
    minute_row = minute_rows.iloc[0]

    aggregate = {
        "open": float(event_rows.iloc[0]["open"]),
        "high": float(event_rows["high"].max()),
        "low": float(event_rows["low"].min()),
        "close": float(event_rows.iloc[-1]["close"]),
        "volume": int(event_rows["volume"].sum()),
    }
    minute_ohlcv = {
        "open": float(minute_row["open"]),
        "high": float(minute_row["high"]),
        "low": float(minute_row["low"]),
        "close": float(minute_row["close"]),
        "volume": int(minute_row["volume"]),
    }
    aggregate_match = all(
        abs(aggregate[k] - minute_ohlcv[k]) < 1e-9
        for k in ("open", "high", "low", "close", "volume")
    )
    if not aggregate_match:
        raise AssertionError(f"{case['date']} ten-second OHLCV does not aggregate to the one-minute source bar")

    previous_close = float(local_rows.iloc[0]["close"])
    first_sweep = None
    first_reclaim = None
    prior_close = previous_close
    for _, row in event_rows.iterrows():
        level_cross = _crossed_level(row, case["level"], case["side"])
        prior_was_inside = prior_close <= case["level"] if case["side"] == "high" else prior_close >= case["level"]
        if first_sweep is None and prior_was_inside and level_cross:
            first_sweep = row
        if first_sweep is not None and first_reclaim is None and _inside_close(float(row["close"]), case["level"], case["side"]):
            first_reclaim = row
        prior_close = float(row["close"])

    if first_sweep is None:
        status = "no_sweep_crossing_detected"
    elif first_reclaim is None:
        status = "no_reclaim_close_within_minute"
    elif first_sweep["ts_local"] == first_reclaim["ts_local"]:
        status = "same_10s_bar_ambiguous"
    else:
        status = "distinct_10s_bar_sequence_observed"

    def bar_record(row: pd.Series | None) -> dict[str, Any] | None:
        if row is None:
            return None
        bar_start = row["ts_local"]
        bar_end = bar_start + pd.Timedelta(seconds=10)
        return {
            "bar_start_et": _iso(bar_start),
            "bar_end_et": _iso(bar_end),
            "open": float(row["open"]),
            "high": float(row["high"]),
            "low": float(row["low"]),
            "close": float(row["close"]),
            "volume": int(row["volume"]),
            "trade_count": int(row["trade_count"]),
        }

    result = {
        **case,
        "one_minute_bar_start_et": _iso(start),
        "one_minute_bar_close_available_et": _iso(start + pd.Timedelta(minutes=1)),
        "logged_event_available_timestamp_matches_minute_close": _iso(start + pd.Timedelta(minutes=1)) == _iso(event_available),
        "prior_10s_close": previous_close,
        "prior_close_was_inside": previous_close <= case["level"] if case["side"] == "high" else previous_close >= case["level"],
        "one_minute_ohlcv": minute_ohlcv,
        "aggregated_ten_second_ohlcv": aggregate,
        "ten_second_ohlcv_matches_one_minute": aggregate_match,
        "ten_second_bar_count": len(event_rows),
        "ten_second_timestamps_contiguous": diffs == [10.0] * 6,
        "first_sweep_bar": bar_record(first_sweep),
        "first_reclaim_close_bar": bar_record(first_reclaim),
        "sequence_status": status,
        "sweep_and_reclaim_same_ten_second_bar": bool(first_sweep is not None and first_reclaim is not None and first_sweep["ts_local"] == first_reclaim["ts_local"]),
        "exact_trade_order_within_ten_second_bar_known": False,
        "tick_tape_available": False,
        "manual_model_adjudication": False,
        "trade_signal": False,
    }

    csv_rows = []
    for _, row in local_rows.iterrows():
        role = "prior_context_bar" if row["ts_local"] < start else "event_minute_bar"
        csv_rows.append({
            "date": case["date"],
            "minute_start_et": _iso(start),
            "role": role,
            "bar_start_et": _iso(row["ts_local"]),
            "bar_end_et": _iso(row["ts_local"] + pd.Timedelta(seconds=10)),
            "open": float(row["open"]),
            "high": float(row["high"]),
            "low": float(row["low"]),
            "close": float(row["close"]),
            "volume": int(row["volume"]),
            "trade_count": int(row["trade_count"]),
            "level_name": case["level_name"],
            "level": case["level"],
            "side": case["side"],
            "crossed_level": _crossed_level(row, case["level"], case["side"]),
            "close_back_inside": _inside_close(float(row["close"]), case["level"], case["side"]),
        })
    return result, csv_rows


def build_audit() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    minute = pd.read_parquet(MINUTE_FILE)
    if "timestamp_local" not in minute.columns:
        raise AssertionError("Minute context file is missing timestamp_local")

    ten_second_files = {}
    for month in ("2026-09", "2026-10", "2026-11"):
        path = TEN_SECOND_DIR / f"cme.mnq.bars.10s.{month}.parquet"
        if path.exists():
            ten_second_files[month] = path
    if "2026-10" not in ten_second_files:
        raise FileNotFoundError("October 2026 MNQ ten-second Parquet file is missing")

    ten_second = pd.read_parquet(ten_second_files["2026-10"])
    if "ts" not in ten_second.columns:
        raise AssertionError("Ten-second data is missing ts")
    ten_second["ts_local"] = ten_second["ts"].dt.tz_convert(ET)

    cases = []
    csv_rows: list[dict[str, Any]] = []
    for case in CASES:
        result, rows = _audit_case(case, ten_second, minute)
        cases.append(result)
        csv_rows.extend(rows)

    file_metadata = [_file_metadata(path) for _, path in sorted(ten_second_files.items())]
    file_months = set(ten_second_files)
    coverage = []
    for date in SIX_EVENT_DATES:
        month = date[:7]
        coverage.append({
            "date": date,
            "monthly_ten_second_file_present": month in file_months,
            "same_bar_ambiguity_in_previous_audit": date in {"2026-06-03", "2026-10-07", "2026-10-14"},
            "note": (
                "same-bar ambiguity not resolvable from this workspace's available monthly 10-second files"
                if date == "2026-06-03"
                else "ten-second case audited below"
                if date in {"2026-10-07", "2026-10-14"}
                else "no ten-second monthly file for this month"
                if month not in file_months
                else "monthly file exists; this event was already outside the candidate window and is not reclassified"
            ),
        })

    summary = {
        "previous_same_one_minute_bar_ambiguities": 3,
        "same_bar_ambiguities_with_ten_second_monthly_data": 2,
        "distinct_ten_second_bar_sequences_observed": sum(x["sequence_status"] == "distinct_10s_bar_sequence_observed" for x in cases),
        "same_ten_second_bar_ambiguities_remaining": sum(x["sequence_status"] == "same_10s_bar_ambiguous" for x in cases),
        "one_minute_ambiguities_without_ten_second_file": 1,
        "one_minute_ohlcv_aggregate_matches": sum(x["ten_second_ohlcv_matches_one_minute"] for x in cases),
        "ten_second_events_reviewed": len(cases),
        "manual_model_adjudications": 0,
        "trade_signals": 0,
        "backtest_trades": 0,
        "live_orders": 0,
    }
    data = {
        "audit": "fede_b2026_ten_second_chronology_recheck",
        "date": "2026-12-05",
        "previous_audit": "FEDE_B2026_SUBMINUTE_DATA_AVAILABILITY_AUDIT_2026-12-04.md",
        "minute_reference_file": "data/derived/fede_full_session/MNQ_2026_window_bars.parquet",
        "ten_second_data_files": file_metadata,
        "source_provenance": {
            "provider_verified": False,
            "contract_or_roll_definition_verified": False,
            "parquet_embedded_key_value_metadata_present": any(x["embedded_key_value_metadata_present"] for x in file_metadata),
            "created_by": sorted({x["created_by"] for x in file_metadata}),
            "source_lineage_note": "The local files have OHLCV and trade_count fields and reconcile to the existing one-minute OHLCV for the two audited event minutes. Their provider, contract/roll definition and acquisition lineage are not independently documented in Parquet metadata or a matching repository provenance record.",
            "interpretation": "Use as supplementary ten-second bar evidence only; not a tick tape and not proof of trade-by-trade order within a ten-second bar.",
        },
        "summary": summary,
        "six_event_monthly_coverage": coverage,
        "audited_events": cases,
        "methodology_boundary": [
            "A ten-second bar timestamp identifies the start of its ten-second interval; the exact high/low trade time inside that interval is unknown.",
            "A sweep and reclaim in different ten-second bars establishes their order at ten-second bar resolution, not exact tick timestamps.",
            "A sweep and close back inside in the same ten-second bar remains intrabar ambiguous.",
            "One-minute aggregate matching validates internal OHLCV consistency but does not independently verify the ten-second data provider or contract.",
            "This audit does not fill any manual adjudication fields or establish model, POI, Daily Bias, entry, stop, target or trade eligibility.",
        ],
    }
    return data, csv_rows


def render_markdown(data: dict[str, Any]) -> str:
    lines = [
        "# Fede B-2026 - recheck de cronologia con velas MNQ de 10 segundos",
        "",
        "Fecha: 2026-12-05",
        "",
        "## Resultado principal",
        "",
        "La auditoria del 4-dic-2026 no tenia inventariados archivos MNQ de 10 segundos. En la revision actual se encontraron archivos Parquet mensuales para septiembre, octubre y noviembre de 2026. Dos de las tres ambiguedades que antes estaban registradas como penetracion/reclaim en una misma vela de 1m tienen ahora datos de 10s para inspeccion.",
        "",
        f"- Casos de ambiguedad 1m con archivo mensual 10s: {data['summary']['same_bar_ambiguities_with_ten_second_monthly_data']}/3.",
        f"- Secuencias observadas en velas 10s distintas: {data['summary']['distinct_ten_second_bar_sequences_observed']}.",
        f"- Casos que siguen dentro de una sola vela 10s: {data['summary']['same_ten_second_bar_ambiguities_remaining']}.",
        f"- Caso sin archivo mensual 10s: {data['summary']['one_minute_ambiguities_without_ten_second_file']}.",
        "",
        "## 7 de octubre - secuencia separada en velas de 10s",
        "",
        "Nivel: PWH 31,282.75; direccion del candidato: short; ventana: NY AM. La vela de 1m comienza a las 10:25 ET y su cierre queda disponible a las 10:26 ET, que coincide con la marca de disponibilidad registrada en la auditoria anterior.",
        "",
        "| Intervalo ET | Open | High | Low | Close | Lectura frente al PWH |",
        "|---|---:|---:|---:|---:|---|",
        "| 10:25:10-10:25:20 | 31,272.50 | 31,279.75 | 31,271.25 | 31,277.25 | cierre previo debajo del nivel |",
        "| 10:25:20-10:25:30 | 31,277.75 | 31,286.00 | 31,276.25 | 31,284.00 | primera barra cuyo high supera el nivel; cierra arriba |",
        "| 10:25:30-10:25:40 | 31,283.75 | 31,286.00 | 31,273.00 | 31,274.50 | primera barra posterior que cierra debajo del nivel |",
        "",
        "La penetracion queda localizada dentro del intervalo 10:25:20-10:25:30 y el primer cierre de regreso debajo del PWH se conoce al cierre del intervalo 10:25:30-10:25:40. Son velas 10s distintas: la ambiguedad de orden dentro de la vela de 1m queda reducida a una secuencia observada a resolucion de 10s. No se conocen los timestamps exactos de los trades dentro de cada barra.",
        "",
        "## 14 de octubre - la ambiguedad persiste dentro de una vela 10s",
        "",
        "Nivel: PDL 30,591.25; direccion del candidato: long; ventana: Asia. La vela de 1m comienza a las 08:35 ET y su cierre queda disponible a las 08:36 ET.",
        "",
        "| Intervalo ET | Open | High | Low | Close | Lectura frente al PDL |",
        "|---|---:|---:|---:|---:|---|",
        "| 08:35:30-08:35:40 | 30,614.00 | 30,615.25 | 30,594.75 | 30,594.75 | cierre previo encima del nivel |",
        "| 08:35:40-08:35:50 | 30,594.75 | 30,605.25 | 30,586.25 | 30,602.25 | perfora el PDL y cierra de vuelta encima en la misma barra |",
        "",
        "La primera barra 10s que perfora el PDL tambien cierra por encima. OHLC de 10s no permite saber si el minimo ocurrio antes o despues de la recuperacion dentro de esos diez segundos. El orden intrabar sigue sin resolverse.",
        "",
        "## 3 de junio - sin cobertura 10s local",
        "",
        "No hay archivo mensual para junio de 2026 en la carpeta local de MNQ. La ambiguedad de la vela 1m del 3-jun permanece sin resolver.",
        "",
        "## Cobertura de los seis eventos",
        "",
        "| Fecha | Archivo mensual 10s | Estado para esta revision |",
        "|---|---|---|",
    ]
    for item in data["six_event_monthly_coverage"]:
        status = "disponible" if item["monthly_ten_second_file_present"] else "no disponible"
        lines.append(f"| {item['date']} | {status} | {item['note']} |")
    lines += [
        "",
        "## Integridad y procedencia",
        "",
        "Para ambos minutos auditados se encontraron exactamente seis barras 10s contiguas, separadas por diez segundos. La agregacion de sus OHLCV coincide exactamente con la vela 1m de MNQ_2026_window_bars.parquet (incluido el volumen). Esto comprueba consistencia interna de las dos muestras.",
        "",
        "Los Parquet no contienen metadatos key-value de procedencia. created_by identifica PyArrow, no el proveedor de mercado. No se pudo verificar proveedor, contrato/roll ni linaje de adquisicion. Por ello, los resultados son evidencia suplementaria local, no evidencia tick-by-tick ni una fuente independiente ya autenticada.",
        "",
        "## Decision",
        "",
        "- El 7-oct pasa de same_1m_bar_ambiguous a distinct_10s_bar_sequence_observed, sujeto a la limitacion de procedencia.",
        "- El 14-oct queda como same_10s_bar_ambiguous.",
        "- El 3-jun permanece sin datos subminuto locales.",
        "- El 31-jul sigue siendo el caso previamente documentado con penetracion/reclaim en barras 1m distintas.",
        "- El 7-ago y el 25-sep conservan su condicion de barridos fuera de la ventana candidata; esta revision no los reclasifica.",
        "- No se completa ningun campo manual, no se selecciona modelo, POI, Daily Bias, entry, stop o TP.",
        "- Senales: 0; operaciones de backtest: 0; ordenes reales: 0.",
        "",
        "## Archivos de datos",
        "",
    ]
    for item in data["ten_second_data_files"]:
        lines.append(f"- {item['filename']} - {item['rows']} filas; SHA-256 {item['sha256']}; metadatos de procedencia embebidos: {item['embedded_key_value_metadata_present']}.")
    lines += [
        "",
        "El nombre del archivo y la coincidencia OHLCV no bastan para atribuir proveedor o contrato. Se conserva esa limitacion abierta.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    data, csv_rows = build_audit()
    JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(data, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")
    with CSV_OUT.open("w", encoding="utf-8", newline="") as f:
        fields = list(csv_rows[0])
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(csv_rows)
    MD_OUT.write_text(render_markdown(data), encoding="utf-8")
    print(json.dumps(data["summary"], sort_keys=True))
    for event in data["audited_events"]:
        print(event["date"], event["sequence_status"], "sweep=", event["first_sweep_bar"], "reclaim=", event["first_reclaim_close_bar"])


if __name__ == "__main__":
    main()
