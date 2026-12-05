"""Build event-time, no-lookahead HTF context for Fede B-2026 priority sweeps.

The output is a causal evidence packet only. It does not infer Daily Bias,
validate a POI, create a signal, execute a trade or authorize backtesting.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "derived" / "fede_full_session"
REPORTS = ROOT / "reports"
CHRONOLOGY = REPORTS / "fede_b2026_priority_chronology_audit_2026-11-30.csv"
DAILY_CONTEXT = DATA / "MNQ_daily_context.parquet"
TIMEFRAME_FILES = {
    15: DATA / "MNQ_15m.parquet",
    60: DATA / "MNQ_60m.parquet",
    240: DATA / "MNQ_240m.parquet",
}
CHART_INDEX = REPORTS / "fede_b2026_priority_chart_index_v2.csv"
OUT_CSV = REPORTS / "fede_b2026_priority_event_time_context_2026-11-30.csv"
OUT_JSON = REPORTS / "fede_b2026_priority_event_time_context_summary_2026-11-30.json"
OUT_MD = ROOT / "FEDE_B2026_PRIORITY_EVENT_TIME_CONTEXT_2026-11-30.md"

LEVEL_FIELDS = {
    "prev_day_high": "prev_day_high",
    "prev_day_low": "prev_day_low",
    "prev_week_high": "prev_week_high",
    "prev_week_low": "prev_week_low",
}


def as_utc(value: Any) -> pd.Timestamp:
    stamp = pd.Timestamp(value)
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise ValueError(f"timestamp must be timezone-aware: {value}")
    return stamp.tz_convert("UTC")


def truthy(value: Any) -> bool:
    if value is None or pd.isna(value):
        return False
    if isinstance(value, str):
        return value.strip().lower() in {"true", "1", "yes"}
    return bool(value)


def numeric_match(left: Any, right: Any, tolerance: float = 1e-6) -> bool | None:
    try:
        if pd.isna(left) or pd.isna(right):
            return None
        return math.isclose(float(left), float(right), rel_tol=0.0, abs_tol=tolerance)
    except (TypeError, ValueError):
        return None


def select_latest_completed_bar(frame: pd.DataFrame, event_time: Any) -> dict[str, Any] | None:
    """Return the latest fully closed bar whose end and last constituent precede event."""
    event_utc = as_utc(event_time)
    required = {"bucket_end", "actual_last_timestamp", "complete"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"bar frame missing required columns: {sorted(missing)}")

    bars = frame.copy()
    bars["_bucket_end_utc"] = pd.to_datetime(bars["bucket_end"], utc=True, errors="coerce")
    bars["_actual_last_utc"] = pd.to_datetime(
        bars["actual_last_timestamp"], utc=True, errors="coerce"
    )
    bars["_complete_bool"] = bars["complete"].map(truthy)
    eligible = bars[
        bars["_complete_bool"]
        & bars["_bucket_end_utc"].notna()
        & bars["_actual_last_utc"].notna()
        & (bars["_bucket_end_utc"] <= event_utc)
        & (bars["_actual_last_utc"] < event_utc)
    ]
    if eligible.empty:
        return None
    row = eligible.sort_values("_bucket_end_utc").iloc[-1]
    result = row.drop(labels=["_bucket_end_utc", "_actual_last_utc", "_complete_bool"]).to_dict()
    result["age_minutes_at_event"] = round(
        (event_utc - as_utc(row["bucket_end"])).total_seconds() / 60.0, 3
    )
    return result


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _context_row(daily: pd.DataFrame, trading_date: str) -> dict[str, Any] | None:
    matches = daily[daily["trading_date"].astype(str) == trading_date]
    if len(matches) != 1:
        return None
    return matches.iloc[0].to_dict()


def build_event_record(
    candidate: dict[str, Any],
    alternative_timeframes: str,
    daily_context: dict[str, Any] | None,
    bars_by_tf: dict[int, pd.DataFrame],
    chart_path: str | None,
) -> dict[str, Any]:
    event_time = as_utc(candidate["penetration_available_at_et"])
    entry_time = as_utc(candidate["ifvg_available_at_et"])
    if entry_time <= event_time:
        raise ValueError(f"{candidate['event_id']}: IFVG availability must follow penetration availability")
    date = str(candidate["trading_date"])
    context = daily_context or {}
    input_only = truthy(context.get("context_is_input_only"))
    prior_day_complete = truthy(context.get("prev_day_complete"))
    prior_week_complete = truthy(context.get("prev_week_complete"))

    record: dict[str, Any] = {
        "event_id": candidate["event_id"],
        "sweep_group_id": candidate["sweep_group_id"],
        "trading_date": date,
        "candidate_window": candidate["candidate_window"],
        "penetration_available_at_et": candidate["penetration_available_at_et"],
        "ifvg_available_at_et": candidate["ifvg_available_at_et"],
        "minutes_from_penetration_to_ifvg": round((entry_time - event_time).total_seconds() / 60.0, 3),
        "penetration_window": candidate["penetration_window"],
        "chronology_class": candidate["chronology_class"],
        "same_window_sequence": truthy(candidate["same_window_sequence"]),
        "level_name": candidate["level_name"],
        "level_price": float(candidate["level_price"]),
        "candidate_trade_direction": candidate["candidate_trade_direction"],
        "ifvg_timeframe_minutes": int(candidate["ifvg_timeframe_minutes"]),
        "alternative_ifvg_timeframes_minutes": alternative_timeframes,
        "candidate_target_name_proxy": candidate["candidate_target_name_proxy"],
        "candidate_target_price_proxy": float(candidate["candidate_target_price_proxy"]),
        "chart_path": chart_path,
        "daily_context_row_available": daily_context is not None,
        "context_is_input_only": input_only,
        "prev_day_complete": prior_day_complete,
        "prev_week_complete": prior_week_complete,
        "manual_daily_bias_annotation": None,
        "manual_htf_structure_annotation": None,
        "manual_poi_annotation": None,
        "manual_order_flow_annotation": None,
        "manual_review_required": True,
        "automatic_daily_bias_label": None,
        "eligible_for_trade_signal": False,
        "eligible_for_backtest": False,
    }

    for field in [
        "prev_day_open", "prev_day_high", "prev_day_low", "prev_day_close",
        "prev_week_open", "prev_week_high", "prev_week_low", "prev_week_close",
        "prev_week_sessions", "prev_day_close_position", "prev_day_direction",
        "prev_week_direction",
    ]:
        record[field] = context.get(field)

    sweep_field = LEVEL_FIELDS.get(str(candidate["level_name"]))
    target_field = LEVEL_FIELDS.get(str(candidate["candidate_target_name_proxy"]))
    record["sweep_level_context_value"] = context.get(sweep_field) if sweep_field else None
    record["target_level_context_value"] = context.get(target_field) if target_field else None
    record["sweep_level_matches_prior_context"] = (
        numeric_match(record["sweep_level_context_value"], candidate["level_price"])
        if sweep_field else None
    )
    record["target_level_matches_prior_context"] = (
        numeric_match(record["target_level_context_value"], candidate["candidate_target_price_proxy"])
        if target_field else None
    )

    all_bars_present = True
    for timeframe, frame in bars_by_tf.items():
        bar = select_latest_completed_bar(frame, event_time)
        prefix = f"tf_{timeframe}m"
        if bar is None:
            all_bars_present = False
            for field in [
                "timestamp", "bucket_end", "actual_last_timestamp", "open", "high",
                "low", "close", "volume", "bar_count", "expected_bar_count",
                "age_minutes_at_event",
            ]:
                record[f"{prefix}_{field}"] = None
            record[f"{prefix}_complete"] = False
            continue

        for source, destination in [
            ("timestamp", "timestamp"),
            ("bucket_end", "bucket_end"),
            ("actual_last_timestamp", "actual_last_timestamp"),
            ("open", "open"), ("high", "high"), ("low", "low"),
            ("close", "close"), ("volume", "volume"),
            ("bar_count", "bar_count"), ("expected_bar_count", "expected_bar_count"),
            ("age_minutes_at_event", "age_minutes_at_event"),
        ]:
            record[f"{prefix}_{destination}"] = bar.get(source)
        record[f"{prefix}_complete"] = truthy(bar.get("complete"))
        if as_utc(bar["bucket_end"]) > event_time or as_utc(bar["actual_last_timestamp"]) >= event_time:
            raise ValueError(f"future or contemporaneous constituent data selected: {date} {timeframe}m")

    all_entry_bars_present = True
    for timeframe, frame in bars_by_tf.items():
        entry_bar = select_latest_completed_bar(frame, entry_time)
        prefix = f"tf_{timeframe}m_entry"
        if entry_bar is None:
            all_entry_bars_present = False
            for field in [
                "timestamp", "bucket_end", "actual_last_timestamp", "open", "high",
                "low", "close", "volume", "bar_count", "expected_bar_count",
                "age_minutes_at_event",
            ]:
                record[f"{prefix}_{field}"] = None
            record[f"{prefix}_complete"] = False
            continue
        for source, destination in [
            ("timestamp", "timestamp"),
            ("bucket_end", "bucket_end"),
            ("actual_last_timestamp", "actual_last_timestamp"),
            ("open", "open"), ("high", "high"), ("low", "low"),
            ("close", "close"), ("volume", "volume"),
            ("bar_count", "bar_count"), ("expected_bar_count", "expected_bar_count"),
            ("age_minutes_at_event", "age_minutes_at_event"),
        ]:
            record[f"{prefix}_{destination}"] = entry_bar.get(source)
        record[f"{prefix}_complete"] = truthy(entry_bar.get("complete"))
        if as_utc(entry_bar["bucket_end"]) > entry_time or as_utc(entry_bar["actual_last_timestamp"]) >= entry_time:
            raise ValueError(f"future or contemporaneous entry-time constituent data selected: {date} {timeframe}m")

    complete = (
        input_only and prior_day_complete and prior_week_complete
        and all_bars_present
        and record["sweep_level_matches_prior_context"] is True
        and record["target_level_matches_prior_context"] is True
    )
    record["event_time_context_status"] = (
        "causal_context_and_level_mapping_complete" if complete
        else "incomplete_or_mismatched_context_requires_review"
    )
    record["all_selected_bars_precede_event"] = all_bars_present
    record["all_entry_time_bars_precede_ifvg"] = all_entry_bars_present
    record["context_does_not_adjudicate_daily_bias"] = True
    return record


def select_group_primary_candidates(chronology: pd.DataFrame) -> pd.DataFrame:
    """Select each group's earliest IFVG availability; timeframe is only a tie-breaker."""
    required = {"sweep_group_id", "ifvg_available_at_et", "ifvg_timeframe_minutes"}
    missing = required - set(chronology.columns)
    if missing:
        raise ValueError(f"chronology missing primary-selection fields: {sorted(missing)}")
    ordered = chronology.sort_values(
        ["sweep_group_id", "ifvg_available_at_et", "ifvg_timeframe_minutes"]
    )
    return ordered.groupby("sweep_group_id", sort=False, as_index=False).head(1).reset_index(drop=True)


def build_report() -> tuple[pd.DataFrame, dict[str, Any]]:
    chronology = pd.read_csv(CHRONOLOGY)
    daily = pd.read_parquet(DAILY_CONTEXT)
    bars_by_tf = {tf: pd.read_parquet(path) for tf, path in TIMEFRAME_FILES.items()}
    chart_index = pd.read_csv(CHART_INDEX) if CHART_INDEX.exists() else pd.DataFrame()

    chart_lookup = {}
    if not chart_index.empty and {"event_id", "chart_path"}.issubset(chart_index.columns):
        chart_lookup = dict(zip(chart_index["event_id"], chart_index["chart_path"]))

    primary_rows = select_group_primary_candidates(chronology)
    records = []
    for _, primary_row in primary_rows.iterrows():
        candidate = primary_row.to_dict()
        group_id = str(candidate["sweep_group_id"])
        group = chronology.loc[chronology["sweep_group_id"].astype(str) == group_id]
        alternatives = ";".join(
            str(int(value)) for value in sorted(group["ifvg_timeframe_minutes"].unique())
        )
        context = _context_row(daily, str(candidate["trading_date"]))
        records.append(build_event_record(
            candidate, alternatives, context, bars_by_tf,
            chart_lookup.get(candidate["event_id"]),
        ))

    result = pd.DataFrame(records).sort_values(
        ["trading_date", "penetration_available_at_et"]
    ).reset_index(drop=True)

    inputs = {
        "priority_chronology_csv": CHRONOLOGY,
        "daily_context_parquet": DAILY_CONTEXT,
        "15m_bars_parquet": TIMEFRAME_FILES[15],
        "60m_bars_parquet": TIMEFRAME_FILES[60],
        "240m_bars_parquet": TIMEFRAME_FILES[240],
    }
    summary = {
        "status": "event_time_context_audit_complete_manual_adjudication_only",
        "unique_sweep_events": int(len(result)),
        "source_candidate_rows": int(len(chronology)),
        "events_with_causal_context_complete": int(
            (result["event_time_context_status"] == "causal_context_and_level_mapping_complete").sum()
        ),
        "events_with_incomplete_context": int(
            (result["event_time_context_status"] != "causal_context_and_level_mapping_complete").sum()
        ),
        "sweep_level_exact_matches": int(result["sweep_level_matches_prior_context"].eq(True).sum()),
        "target_level_exact_matches": int(result["target_level_matches_prior_context"].eq(True).sum()),
        "events_with_all_pre_event_htf_bars": int(result["all_selected_bars_precede_event"].sum()),
        "events_with_all_ifvg_entry_time_htf_bars": int(result["all_entry_time_bars_precede_ifvg"].sum()),
        "entry_time_htf_snapshot_added": True,
        "entry_time_snapshot_is_not_daily_bias_adjudication": True,
        "manual_daily_bias_adjudications": 0,
        "automatic_daily_bias_labels": 0,
        "trade_signals": 0,
        "backtest_trades": 0,
        "live_trading_authorized": False,
        "important_limits": [
            "The snapshot uses only prior-day/prior-week levels and fully completed 15m, 60m and 240m bars available before penetration.",
            "The event-time OHLC snapshot is not a Daily Bias or HTF structure adjudication.",
            "A matching PDH/PDL/PWH/PWL level confirms data mapping only, not that the sweep is valid under Fede's visual rules.",
            "Cross-window and outside-window penetrations remain flagged by the chronology audit; context reconstruction does not make them in-window setups.",
            "Order Flow, POI reaction, entry trigger, stop, break-even and take-profit still require source-backed manual adjudication.",
            "No signals, backtest trades, P&L or profitability claims are produced.",
        ],
        "source_sha256": {name: file_hash(path) for name, path in inputs.items()},
        "outputs": [
            str(OUT_CSV.relative_to(ROOT)),
            str(OUT_JSON.relative_to(ROOT)),
            str(OUT_MD.relative_to(ROOT)),
        ],
    }
    return result, summary


def render_markdown(result: pd.DataFrame, summary: dict[str, Any]) -> str:
    lines = [
        "# B-2026 — contexto HTF causal en el momento del barrido",
        "",
        "Fecha: 2026-11-30",
        "",
        "## Resultado",
        "",
        f"- Eventos únicos: {summary['unique_sweep_events']}",
        f"- Eventos con contexto causal y mapeo de niveles completo: {summary['events_with_causal_context_complete']}",
        f"- Eventos con contexto incompleto: {summary['events_with_incomplete_context']}",
        f"- Barridos que coinciden con su nivel previo: {summary['sweep_level_exact_matches']}",
        f"- Objetivos proxy que coinciden con el nivel previo: {summary['target_level_exact_matches']}",
        f"- Eventos con velas HTF completas anteriores al barrido: {summary['events_with_all_pre_event_htf_bars']}",
        "",
        "## Matriz por evento",
        "",
        "| Fecha | Penetración ET | Ventana real | 15m cerrado | 60m cerrado | 240m cerrado | Sweep/target | Estado |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for row in result.to_dict(orient="records"):
        def clock(value):
            return str(value)[11:16] if value is not None and not pd.isna(value) else "n/d"
        match = (
            "ambos coinciden"
            if row["sweep_level_matches_prior_context"] is True and row["target_level_matches_prior_context"] is True
            else "revisar"
        )
        lines.append(
            f"| {row['trading_date']} | {clock(row['penetration_available_at_et'])} | "
            f"{row['penetration_window']} | {clock(row['tf_15m_bucket_end'])} | "
            f"{clock(row['tf_60m_bucket_end'])} | {clock(row['tf_240m_bucket_end'])} | "
            f"{match} | {row['event_time_context_status']} |"
        )
    lines.extend([
        "",
        "",
        "## Contexto HTF disponible al cierre del IFVG (entrada candidata)",
        "",
        "| Fecha | IFVG disponible ET | 15m cerrado | Edad 15m min | 60m cerrado | Edad 60m min | 240m cerrado | Edad 240m min |",
        "|---|---|---|---:|---|---:|---|---:|",
    ])
    for row in result.to_dict(orient="records"):
        def clock(value):
            return str(value)[11:16] if value is not None and not pd.isna(value) else "n/d"
        lines.append(
            f"| {row['trading_date']} | {clock(row['ifvg_available_at_et'])} | "
            f"{clock(row['tf_15m_entry_bucket_end'])} | {row['tf_15m_entry_age_minutes_at_event']} | "
            f"{clock(row['tf_60m_entry_bucket_end'])} | {row['tf_60m_entry_age_minutes_at_event']} | "
            f"{clock(row['tf_240m_entry_bucket_end'])} | {row['tf_240m_entry_age_minutes_at_event']} |"
        )
    lines.extend([
        "",
        "Estos snapshots son datos OHLC completos disponibles al cierre del IFVG. No interpretan estructura ni producen Daily Bias; se presentan para evitar reutilizar como si fuera actual un snapshot tomado al momento de la penetración.",
        "",
        "## Reglas de causalidad",
        "",
        "- Se selecciona la última vela 15m, 60m y 240m completamente cerrada antes del timestamp de disponibilidad del barrido.",
        "- Se excluyen velas cuyo bucket_end sea posterior al evento, velas incompletas y velas con actual_last_timestamp igual o posterior al evento.",
        "- El contexto diario/semanal procede de la fila de MNQ_daily_context de esa fecha, usando exclusivamente los campos previos y marcados como input-only.",
        "- Los eventos con varias temporalidades IFVG se agrupan por evento de barrido; no se multiplican las oportunidades.",
        "- No se deduce Daily Bias del color de las velas ni de PDCC.",
        "",
        "## Limitaciones",
        "",
        "- El snapshot entrega datos disponibles, no interpretación de estructura, protected swings, Order Flow ni reacción en POI.",
        "- Un nivel coincidente no valida el setup ni corrige la clasificación de ventana.",
        "- La adjudicación visual y el registro del revisor siguen pendientes para los seis eventos.",
        "- No se habilita señal, backtest ni dinero real.",
        "",
        "## Archivos",
        "",
        f"- {OUT_CSV.relative_to(ROOT)}",
        f"- {OUT_JSON.relative_to(ROOT)}",
        "- fede_b2026_priority_event_time_context.py",
        "- test_fede_b2026_priority_event_time_context.py",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    result, summary = build_report()
    REPORTS.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUT_CSV, index=False)
    OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(result, summary), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    cols = [
        "trading_date", "penetration_available_at_et", "penetration_window",
        "chronology_class", "tf_15m_bucket_end", "tf_60m_bucket_end",
        "tf_240m_bucket_end", "sweep_level_matches_prior_context",
        "target_level_matches_prior_context", "event_time_context_status",
    ]
    print(result[cols].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
