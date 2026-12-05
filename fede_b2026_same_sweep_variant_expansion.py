"""Expand the six Fede B-2026 sweep cases to every same-sweep IFVG variant.

Evidence triage only: validates source bars, causal HTF snapshots and chart coverage.
It does not adjudicate a Fede setup, create a signal, backtest or authorize trading.
"""
from __future__ import annotations

import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

from fede_b2026_priority_reclaim_latency_audit import audit_priority_candidates
from fede_b2026_priority_chronology_audit import audit_candidate
import fede_b2026_priority_event_time_context as event_context
from fede_b2026_priority_event_time_context import select_group_primary_candidates
from fede_b2026_manual_adjudication_packet import build_packet, MANUAL_DECISION_FIELDS
from fede_2026_ifvg import (
    IFVG_RULE_SOURCE_VERSION, IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026,
    IFVG_RULE_STATUS_FOR_DEFINITIVE_2026,
)
from fede_b2026_visual_review import (
    load_source_frames,
    _daily_weekly_bars_as_of,
    _htf_bars_as_of,
)
from fede_b2026_htf_context_coverage_audit import parse_svg_panel_counts

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
CANDIDATES = REPORTS / "fede_b2026_event_review_candidates_132.csv"
BASE_CHRONOLOGY = REPORTS / "fede_b2026_priority_chronology_audit_2026-11-30.csv"
BASE_TEMPLATE = REPORTS / "fede_b2026_manual_adjudication_template_7_v3.csv"
CHARTS = REPORTS / "fede_b2026_visual_review" / "charts"

OUT_CHRONOLOGY = REPORTS / "fede_b2026_same_sweep_chronology_11_variants_2026-12-05.csv"
OUT_CONTEXT = REPORTS / "fede_b2026_same_sweep_event_time_context_6_unique_2026-12-05.csv"
OUT_CHART_INDEX = REPORTS / "fede_b2026_same_sweep_variant_chart_index_11_2026-12-05.csv"
OUT_PRIORITY_INDEX = REPORTS / "fede_b2026_priority_chart_index_v3_11_variants_2026-12-05.csv"
OUT_TEMPLATE = REPORTS / "fede_b2026_manual_adjudication_template_6_unique_11_variants_2026-12-05.csv"
OUT_PACKET = REPORTS / "fede_b2026_manual_adjudication_packet_6_unique_11_variants_2026-12-05.csv"
OUT_JSON = REPORTS / "fede_b2026_same_sweep_variant_expansion_2026-12-05.json"
OUT_MD = ROOT / "FEDE_B2026_SAME_SWEEP_VARIANT_EXPANSION_2026-12-05.md"

VISUALLY_INSPECTED = {
    "2026-06-03|ny_am_0930_1100|prev_week_high|1m|954",
    "2026-07-31|ny_am_0930_1100|prev_week_low|5m|197",
    "2026-07-31|ny_am_0930_1100|prev_week_low|1m|995",
    "2026-08-07|ny_am_0930_1100|prev_day_high|5m|191",
    "2026-08-07|ny_am_0930_1100|prev_day_high|15m|63",
    "2026-08-07|ny_am_0930_1100|prev_day_high|1m|964",
    "2026-09-25|ny_am_0930_1100|prev_day_high|1m|930",
    "2026-09-25|ny_am_0930_1100|prev_day_high|5m|192",
    "2026-09-25|ny_am_0930_1100|prev_day_high|15m|64",
    "2026-10-07|ny_am_0930_1100|prev_week_high|1m|987",
    "2026-10-14|asia_0800_0930|prev_day_low|1m|886",
}
VISUAL_NOTES = {
    "2026-06-03|ny_am_0930_1100|prev_week_high|1m|954":
        "Reconstrucción MNQ 1m: sweep/reclaim del PWH 30,535.75 en la misma vela a las 09:50; FVG 30,585.75-30,593.75 disponible a las 09:54, después del reclaim, e IFVG a las 09:55. El panel semanal contiene una sola vela completa, insuficiente para leer tendencia semanal. No demuestra un POI preexistente que haya causado el sweep.",
    "2026-07-31|ny_am_0930_1100|prev_week_low|5m|197":
        "Reconstrucción MNQ 5m: mismo PWL 28,212.50; primera penetración 10:07, reclaim 10:21 e IFVG 5m 10:30. El FVG 28,192.25-28,240.50 queda disponible a las 10:15: después de la primera penetración y antes del reclaim. La vela de reclaim abre debajo del PWL y cierra encima; no es una vela que abra dentro y solo deje una mecha por debajo. Los paneles HTF muestran contexto mixto, sin etiqueta de Daily Bias.",
    "2026-07-31|ny_am_0930_1100|prev_week_low|1m|995":
        "Variante 1m del mismo PWL/reclaim: FVG 28,259.00-28,264.25 disponible a las 10:06; IFVG a las 10:36, seis minutos después del 5m 10:30. La zona 1m es distinta y está por encima de la zona 5m. No es un segundo barrido.",
    "2026-08-07|ny_am_0930_1100|prev_day_high|5m|191":
        "Reconstrucción MNQ 5m: mismo PDH 29,686.25; primera penetración 08:31 (fuera de NY AM), reclaim 09:58, FVG 29,685.50-29,738.00 disponible 08:40 e IFVG 10:00. El IFVG 15m también está disponible a las 10:00; no hay prioridad fuente demostrada entre ambos marcos.",
    "2026-08-07|ny_am_0930_1100|prev_day_high|15m|63":
        "Variante 15m del mismo PDH/reclaim: FVG 29,685.50-29,801.75 disponible a las 09:00 e IFVG 10:00, empatado con el 5m. La zona 15m es más amplia que la 5m; el empate temporal no demuestra equivalencia de POI ni preferencia metodológica.",
    "2026-08-07|ny_am_0930_1100|prev_day_high|1m|964":
        "Variante 1m del mismo PDH/reclaim: FVG 29,623.25-29,630.50 disponible 08:02 e IFVG 10:05, posterior a los IFVG 5m/15m de las 10:00. La zona 1m queda materialmente por debajo del PDH y no debe asumirse que es el mismo POI que las zonas 5m/15m.",
    "2026-09-25|ny_am_0930_1100|prev_day_high|1m|930":
        "Reconstrucción MNQ 1m: PDH 30,827.50; primera penetración 01:32, reclaim 09:30 e IFVG 09:31. El FVG 30,809.25-30,820.25 queda disponible a la 01:32 y tiene 478 minutos de antigüedad al reclaim. El precio vuelve desde arriba hacia la zona en la apertura; la penetración original queda fuera de NY AM y exige adjudicación manual, sin veto automático por edad.",
    "2026-09-25|ny_am_0930_1100|prev_day_high|5m|192":
        "Variante 5m del mismo PDH/reclaim: FVG 30,809.25-30,838.00 disponible 01:40 e IFVG 10:05; 470 minutos de edad al reclaim. Llega 34 minutos después del IFVG 1m 09:31 y no representa un nuevo sweep.",
    "2026-09-25|ny_am_0930_1100|prev_day_high|15m|64":
        "Variante 15m del mismo PDH/reclaim: FVG 30,813.00-30,846.25 disponible 02:00 e IFVG 10:15; 450 minutos de edad al reclaim. Es la variante IFVG más tardía del grupo, no un evento de liquidez adicional.",
    "2026-10-07|ny_am_0930_1100|prev_week_high|1m|987":
        "Reconstrucción MNQ 1m: PWH 31,282.75; penetración/reclaim en la misma vela a las 10:26; FVG 31,255.50-31,260.75 disponible 10:23 e IFVG 10:28. Los paneles semanales/diarios muestran avance reciente, mientras 4H/1H muestran retroceso o descenso hacia el evento; 15m es mixto. La alineación 1H/4H/15m debe seguir manual.",
    "2026-10-14|asia_0800_0930|prev_day_low|1m|886":
        "Reconstrucción MNQ 1m: PDL 30,591.25; penetración/reclaim a las 08:36; FVG 30,585.25-30,588.50 disponible 08:43, siete minutos después del reclaim, e IFVG 08:47. Ese FVG no puede tratarse como el POI que causó el sweep anterior. Los paneles muestran semanal al alza, debilidad diaria reciente y contexto 4H/15m más débil; sigue sin adjudicarse.",
}


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _group_id_from_candidate(row: pd.Series) -> str:
    price = str(float(row["level_price"]))
    reclaim = pd.Timestamp(row["sweep_available_at"]).isoformat()
    return "|".join((str(row["trading_date"]), str(row["level_name"]), price, reclaim))


def _chart_rel(event_id: str) -> str:
    parts = str(event_id).split("|")
    if len(parts) != 5:
        raise ValueError(f"unexpected event_id: {event_id}")
    date, window, level, timeframe, suffix = parts
    return str(Path("reports") / "fede_b2026_visual_review" / "charts" /
               f"{date}__{window}__{level}__{timeframe}__{suffix}.svg")


def _main_bar_count(svg_text: str) -> int:
    root = ET.fromstring(svg_text)
    texts = [(node.text or "").strip() for node in root.iter()
             if node.tag.rsplit("}", 1)[-1] == "text"]
    for value in texts:
        match = re.fullmatch(r"(\d+) bars", value)
        if match:
            return int(match.group(1))
    raise ValueError("chart SVG has no main-panel bar count")


def _chronology_rows(selected: pd.DataFrame, timing_report: dict) -> pd.DataFrame:
    timing_by_id = {str(row["event_id"]): row for row in timing_report["candidate_rows"]}
    rows = []
    for candidate in selected.to_dict("records"):
        event_id = str(candidate["event_id"])
        timing = timing_by_id.get(event_id)
        if timing is None:
            raise ValueError(f"source-bar timing audit omitted {event_id}")
        audit_input = {
            "event_id": event_id,
            "trading_date": str(candidate["trading_date"]),
            "candidate_trade_direction": timing["candidate_trade_direction"],
            "level_name": str(candidate["level_name"]),
            "level_price": float(candidate["level_price"]),
            "ifvg_timeframe_minutes": int(timing["ifvg_timeframe_minutes"]),
            "penetration_available_at_et": timing["penetration_available_at_et"],
            "penetration_bar_close_outside": timing["penetration_bar_close_outside"],
            "reclaim_available_at_et": timing["reclaim_available_at_et"],
            "penetration_to_reclaim_minutes": timing["penetration_to_reclaim_minutes"],
            "same_bar_penetration_reclaim": timing["same_bar_penetration_reclaim"],
            "ifvg_available_at_et": timing["ifvg_available_at_et"],
            "fvg_created_available_at_et": timing["fvg_created_available_at_et"],
            "fvg_age_minutes_at_reclaim": timing["fvg_age_minutes_at_reclaim"],
            "reclaim_to_ifvg_minutes": timing["reclaim_to_ifvg_minutes"],
            "ifvg_body_close_confirmed": timing["ifvg_body_close_confirmed"],
            "candidate_target_name_proxy": timing["candidate_target_name_proxy"],
            "candidate_target_price_proxy": timing["candidate_target_price_proxy"],
            "fvg_path_count_geometric": timing["fvg_path_count_geometric"],
            "fvg_path_count_untouched_proxy": timing["fvg_path_count_untouched_proxy"],
            "fvg_path_count_not_fully_filled_proxy": timing["fvg_path_count_not_fully_filled_proxy"],
        }
        audited = audit_candidate(audit_input)
        if audited["sweep_group_id"] != str(candidate["sweep_group_id"]):
            raise ValueError(f"{event_id}: source reclaim group does not reconcile to candidate inventory")
        audited.update({
            "fvg_created_bar_start_et": timing["fvg_created_bar_start_et"],
            "fvg_age_minutes_from_bar_start": timing["fvg_age_minutes_from_bar_start"],
            "fvg_lower": float(candidate["fvg_lower"]),
            "fvg_upper": float(candidate["fvg_upper"]),
            "ifvg_inversion_close": float(candidate["inversion_close"]),
            "penetration_bar_start_et": timing["penetration_bar_start_et"],
            "reclaim_bar_start_et": timing["reclaim_bar_start_et"],
            "penetration_to_reclaim_bars": timing["penetration_to_reclaim_bars"],
            "penetration_open": timing["penetration_open"],
            "penetration_high": timing["penetration_high"],
            "penetration_low": timing["penetration_low"],
            "penetration_close": timing["penetration_close"],
            "reclaim_open": timing["reclaim_open"],
            "reclaim_high": timing["reclaim_high"],
            "reclaim_low": timing["reclaim_low"],
            "reclaim_close": timing["reclaim_close"],
            "reclaim_close_back_inside": timing["reclaim_close_back_inside"],
            "reclaim_bar_itself_penetrates_level": timing["reclaim_bar_itself_penetrates_level"],
            "reclaim_bar_opened_inside": timing["reclaim_bar_opened_inside"],
            "reclaim_bar_is_same_candle_wick_and_close_inside": timing["reclaim_bar_is_same_candle_wick_and_close_inside"],
            "candidate_adjudication": timing["candidate_adjudication"],
            "candidate_window": str(candidate["window"]),
        })
        rows.append(audited)
    result = pd.DataFrame(rows)
    result = result.sort_values(
        ["trading_date", "penetration_available_at_et",
         "ifvg_available_at_et", "ifvg_timeframe_minutes"]
    ).reset_index(drop=True)
    return result


def _build_chart_index(chronology: pd.DataFrame) -> tuple[pd.DataFrame, dict, dict]:
    raw, candidate_frames, htf_frames, daily = load_source_frames()
    records, visual_context = [], {}
    for row in chronology.to_dict("records"):
        event_id = str(row["event_id"])
        rel = _chart_rel(event_id)
        path = ROOT / rel
        if not path.is_file():
            raise FileNotFoundError(f"missing candidate chart: {rel}")
        svg = path.read_text(encoding="utf-8")
        panel_counts = parse_svg_panel_counts(svg)
        event = pd.Series({
            "event_id": event_id,
            "trading_date": str(row["trading_date"]),
            "ifvg_available_at": row["ifvg_available_at_et"],
        })
        as_of = pd.Timestamp(row["ifvg_available_at_et"])
        higher = _daily_weekly_bars_as_of(event, daily)
        panels = {
            "weekly": higher["weekly"],
            "daily": higher["daily"],
            "4h": _htf_bars_as_of(event, htf_frames, 240, 12),
            "1h": _htf_bars_as_of(event, htf_frames, 60, 12),
            "15m": _htf_bars_as_of(event, htf_frames, 15, 12),
        }
        computed = {name: len(bars) for name, bars in panels.items()}
        observed = {name: int(value["bar_count"]) for name, value in panel_counts.items()}
        if computed != observed:
            raise ValueError(f"{event_id}: chart panel counts differ from source bars: {computed} != {observed}")
        all_pre_event = all(
            pd.Timestamp(bar["bucket_end"]) <= as_of
            for bars in panels.values() for bar in bars
        )
        if not all_pre_event:
            raise ValueError(f"{event_id}: a chart HTF panel contains a future bar")
        latest = {
            name: (str(bars[-1]["bucket_end"]) if bars else None)
            for name, bars in panels.items()
        }
        note = VISUAL_NOTES.get(event_id, "")
        records.append({
            "event_id": event_id,
            "trading_date": str(row["trading_date"]),
            "ifvg_available_at_et": row["ifvg_available_at_et"],
            "ifvg_timeframe_minutes": int(row["ifvg_timeframe_minutes"]),
            "chart_path": rel.replace("\\", "/"),
            "chart_exists": True,
            "chart_sha256": _sha(path),
            "main_chart_bar_count": _main_bar_count(svg),
            "panel_counts_match_source": True,
            "panel_counts": computed,
            "latest_complete_panel_bucket_end": latest,
            "all_panel_bars_pre_ifvg": True,
            "manually_inspected_this_run": event_id in VISUALLY_INSPECTED,
            "visual_inspection_basis": "rendered_local_reconstructed_mnq_chart; not original Fede source video",
            "source_video_matched": False,
            "visual_inspection_note": note,
        })
        visual_context[event_id] = {
            "panel_counts": computed,
            "latest_complete_panel_bucket_end": latest,
            "all_panel_bars_pre_ifvg": True,
        }
    return pd.DataFrame(records), visual_context, (raw, candidate_frames, htf_frames, daily)


def _build_context(chronology: pd.DataFrame, chart_lookup: dict) -> pd.DataFrame:
    daily = pd.read_parquet(event_context.DAILY_CONTEXT)
    bars_by_tf = {
        timeframe: pd.read_parquet(path)
        for timeframe, path in event_context.TIMEFRAME_FILES.items()
    }
    primary_rows = select_group_primary_candidates(chronology)
    records = []
    for _, primary in primary_rows.iterrows():
        candidate = primary.to_dict()
        group = chronology.loc[chronology["sweep_group_id"].astype(str) == str(candidate["sweep_group_id"])]
        alternatives = ";".join(
            str(int(value)) for value in sorted(group["ifvg_timeframe_minutes"].unique())
        )
        context_row = event_context._context_row(daily, str(candidate["trading_date"]))
        record = event_context.build_event_record(
            candidate,
            alternatives,
            context_row,
            bars_by_tf,
            chart_lookup[str(candidate["event_id"])],
        )
        records.append(record)
    result = pd.DataFrame(records).sort_values(
        ["trading_date", "penetration_available_at_et"]
    ).reset_index(drop=True)
    if not (result["event_time_context_status"] == "causal_context_and_level_mapping_complete").all():
        raise ValueError("one or more unique sweep groups lack complete causal event-time context")
    if not result["all_selected_bars_precede_event"].all():
        raise ValueError("one or more penetration-time snapshots include future HTF data")
    if not result["all_entry_time_bars_precede_ifvg"].all():
        raise ValueError("one or more entry-time snapshots include future HTF data")
    return result


def _build_template(
    chronology: pd.DataFrame,
    chart_lookup: dict,
    chart_index: pd.DataFrame,
) -> pd.DataFrame:
    base = pd.read_csv(BASE_TEMPLATE, dtype=str, keep_default_na=False)
    old_chronology = pd.read_csv(BASE_CHRONOLOGY, dtype=str, keep_default_na=False)
    records = []
    primary_rows = select_group_primary_candidates(chronology)
    bar_counts = dict(zip(chart_index["event_id"], chart_index["main_chart_bar_count"]))
    for _, primary in primary_rows.iterrows():
        event_id = str(primary["event_id"])
        if event_id in set(base["event_id"].astype(str)):
            template_row = base.loc[base["event_id"].astype(str) == event_id].iloc[0].to_dict()
        else:
            group_id = str(primary["sweep_group_id"])
            old_ids = old_chronology.loc[
                old_chronology["sweep_group_id"].astype(str) == group_id, "event_id"
            ].astype(str).tolist()
            fallback = base.loc[base["event_id"].astype(str).isin(old_ids)]
            if fallback.empty:
                raise ValueError(f"no existing manual template row to clone for {event_id}")
            template_row = fallback.iloc[0].to_dict()
        template_row["event_id"] = event_id
        template_row["candidate_timestamp"] = str(primary["ifvg_available_at_et"])
        template_row["chart_path"] = chart_lookup[event_id]
        template_row["bar_count"] = str(bar_counts[event_id])
        template_row["status"] = "created"
        template_row["manual_review_required"] = "True"
        for field in MANUAL_DECISION_FIELDS:
            if field in template_row:
                template_row[field] = ""
        records.append(template_row)
    result = pd.DataFrame(records)
    if result["event_id"].duplicated().any() or len(result) != 6:
        raise ValueError("expanded manual template must contain six unique primary event rows")
    return result


def build_report() -> dict:
    manifest = pd.read_csv(CANDIDATES, dtype={"event_id": str})
    base_chronology = pd.read_csv(BASE_CHRONOLOGY, dtype={"event_id": str}, keep_default_na=False)
    base_groups = set(base_chronology["sweep_group_id"].astype(str))
    manifest["sweep_group_id"] = manifest.apply(_group_id_from_candidate, axis=1)
    selected = manifest.loc[manifest["sweep_group_id"].isin(base_groups)].copy()
    if len(selected) != 11 or selected["event_id"].astype(str).nunique() != 11:
        raise ValueError(f"expected 11 same-sweep variants across the six existing groups; got {len(selected)}")
    if set(selected["sweep_group_id"].astype(str)) != base_groups or len(base_groups) != 6:
        raise ValueError("selected candidate rows do not reconcile to the six original sweep groups")

    selected = selected.sort_values(
        ["trading_date", "ifvg_available_at", "ifvg_timeframe_minutes"]
    ).reset_index(drop=True)
    event_ids = selected["event_id"].astype(str).tolist()
    timing_report = audit_priority_candidates(write_outputs=False, event_ids=event_ids)
    if timing_report["priority_candidates"] != 11:
        raise ValueError("source-bar penetration/reclaim/IFVG audit did not return all 11 variants")

    chronology = _chronology_rows(selected, timing_report)
    if chronology["event_id"].nunique() != 11 or chronology["sweep_group_id"].nunique() != 6:
        raise ValueError("expanded chronology must contain 11 variants in six unique liquidity groups")

    chart_index, visual_context, _ = _build_chart_index(chronology)
    chart_lookup = dict(zip(chart_index["event_id"], chart_index["chart_path"]))
    context = _build_context(chronology, chart_lookup)
    template = _build_template(chronology, chart_lookup, chart_index)
    packet = build_packet(chronology, context, template)

    packet = packet.copy()
    for index, packet_row in packet.iterrows():
        group = chronology.loc[
            chronology["sweep_group_id"].astype(str) == str(packet_row["sweep_group_id"])
        ].sort_values(["ifvg_available_at_et", "ifvg_timeframe_minutes"])
        earliest_time = str(group.iloc[0]["ifvg_available_at_et"])
        tie = group.loc[group["ifvg_available_at_et"].astype(str) == earliest_time]
        tie_ids = tie["event_id"].astype(str).tolist()
        packet.loc[index, "earliest_ifvg_available_at_et"] = earliest_time
        packet.loc[index, "earliest_ifvg_tie_count"] = int(len(tie))
        packet.loc[index, "earliest_ifvg_tie_event_ids"] = ";".join(tie_ids)
        packet.loc[index, "primary_selection_basis"] = (
            "unique_earliest_ifvg_availability"
            if len(tie) == 1
            else "earliest_ifvg_availability_tie_all_tied_variants_require_review"
        )
        packet.loc[index, "primary_event_is_tie_representative_only"] = bool(len(tie) > 1)

    packet_variant_ids = {
        event_id
        for value in packet["source_event_ids"].astype(str)
        for event_id in value.split(";") if event_id
    }
    if packet_variant_ids != set(event_ids):
        raise ValueError("manual packet does not preserve all 11 source variant IDs")
    populated = int(
        packet[MANUAL_DECISION_FIELDS].fillna("").astype(str).apply(
            lambda col: col.str.strip().ne("")
        ).sum().sum()
    )
    if populated:
        raise ValueError("expanded packet unexpectedly contains manual adjudication values")

    sep_id = "2026-09-25|ny_am_0930_1100|prev_day_high|1m|930"
    sep = chronology.loc[chronology["event_id"].astype(str) == sep_id]
    if len(sep) != 1:
        raise ValueError("September 25 1m earliest candidate missing or duplicated")
    sep_row = sep.iloc[0]
    sep_context = context.loc[context["event_id"].astype(str) == sep_id]
    if len(sep_context) != 1:
        raise ValueError("September 25 1m causal HTF snapshot missing")
    sep_context_row = sep_context.iloc[0]
    if str(sep_row["ifvg_available_at_et"]) != "2026-09-25T09:31:00-04:00":
        raise ValueError("September 25 1m IFVG availability changed from source bar")
    if str(sep_row["fvg_created_bar_start_et"]) != "2026-09-25T01:31:00-04:00":
        raise ValueError("September 25 1m FVG creation bar start changed from source bar")
    if str(sep_row["fvg_created_available_at_et"]) != "2026-09-25T01:32:00-04:00":
        raise ValueError("September 25 1m FVG availability changed from source bar")
    if float(sep_row["fvg_age_minutes_from_bar_start"]) != 479.0:
        raise ValueError("September 25 1m visual FVG age should be 479 minutes from candle start")
    if float(sep_row["fvg_age_minutes_at_reclaim"]) != 478.0:
        raise ValueError("September 25 1m causal FVG age should be 478 minutes from candle availability")
    if str(sep_row["penetration_available_at_et"]) != "2026-09-25T01:32:00-04:00":
        raise ValueError("September 25 1m first penetration availability changed")
    if str(sep_row["reclaim_available_at_et"]) != "2026-09-25T09:30:00-04:00":
        raise ValueError("September 25 1m reclaim availability changed")
    if float(sep_row["penetration_to_reclaim_minutes"]) != 478.0:
        raise ValueError("September 25 1m penetration-to-reclaim delay changed")
    if float(sep_row["reclaim_to_ifvg_minutes"]) != 1.0:
        raise ValueError("September 25 1m reclaim-to-IFVG delay changed")
    if str(sep_row["chronology_class"]) != "cross_window_or_outside_penetration":
        raise ValueError("September 25 1m candidate must remain cross-window/manual")

    aug_group = chronology.loc[
        chronology["trading_date"].astype(str).eq("2026-08-07")
        & chronology["level_name"].astype(str).eq("prev_day_high")
    ]
    aug_earliest = aug_group.loc[aug_group["ifvg_available_at_et"].astype(str).eq("2026-08-07T10:00:00-04:00")]
    if set(aug_earliest["ifvg_timeframe_minutes"].astype(int)) != {5, 15}:
        raise ValueError("August 7 5m and 15m IFVGs must remain an equal-time tie")

    jul_group = chronology.loc[
        chronology["trading_date"].astype(str).eq("2026-07-31")
        & chronology["level_name"].astype(str).eq("prev_week_low")
    ]
    if set(jul_group["ifvg_available_at_et"].astype(str)) != {
        "2026-07-31T10:30:00-04:00", "2026-07-31T10:36:00-04:00"
    }:
        raise ValueError("July 31 primary/later IFVG timing does not reconcile")

    context_complete = int(
        (context["event_time_context_status"] == "causal_context_and_level_mapping_complete").sum()
    )
    summary = {
        "status": "all_same_sweep_variants_reconciled_ready_for_manual_source_adjudication",
        "source_candidate_inventory_rows": int(len(manifest)),
        "selected_same_sweep_variant_rows": int(len(chronology)),
        "unique_sweep_groups": int(chronology["sweep_group_id"].nunique()),
        "manual_packet_unique_events": int(len(packet)),
        "manual_packet_variant_ids": int(len(packet_variant_ids)),
        "source_video_matched_events": int(packet["source_video_match_status"].eq("matched").sum()),
        "source_video_unmatched_events": int(packet["source_video_match_status"].eq(
            "not_matched_in_reviewed_definitive_2026_video"
        ).sum()),
        "ifvg_detector_source_version": IFVG_RULE_SOURCE_VERSION,
        "ifvg_rule_confirmed_for_definitive_2026": IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026,
        "ifvg_rule_status_for_definitive_2026": IFVG_RULE_STATUS_FOR_DEFINITIVE_2026,
        "unselected_same_sweep_variants": int(len(set(event_ids) - packet_variant_ids)),
        "earliest_ifvg_tie_groups": int((packet["earliest_ifvg_tie_count"].astype(int) > 1).sum()),
        "same_window_candidate_rows": int(chronology["same_window_sequence"].sum()),
        "cross_window_or_outside_penetration_rows": int((~chronology["same_window_sequence"]).sum()),
        "ifvg_body_close_cross_boundary_rows": int(chronology["ifvg_body_close_confirmed"].sum()),
        "fvg_over_60m_at_reclaim_rows": int((chronology["fvg_age_minutes_at_reclaim"] > 60).sum()),
        "fvg_created_after_reclaim_rows": int((chronology["fvg_age_minutes_at_reclaim"] < 0).sum()),
        "causal_event_time_context_complete_groups": context_complete,
        "entry_time_htf_snapshots_causal": int(context["all_entry_time_bars_precede_ifvg"].sum()),
        "chart_files_present": int(chart_index["chart_exists"].sum()),
        "chart_htf_panels_match_source": int(chart_index["panel_counts_match_source"].sum()),
        "chart_panels_all_pre_ifvg": int(chart_index["all_panel_bars_pre_ifvg"].sum()),
        "charts_visually_inspected_this_run": int(chart_index["manually_inspected_this_run"].sum()),
        "charts_source_video_matched": int(chart_index["source_video_matched"].sum()),
        "charts_with_written_visual_notes": int(chart_index["visual_inspection_note"].fillna("").astype(str).str.strip().ne("").sum()),
        "manual_decision_fields_per_event": int(len(MANUAL_DECISION_FIELDS)),
        "manual_decision_fields_populated": populated,
        "manual_adjudications_completed": 0,
        "trade_signals": 0,
        "backtest_trades": 0,
        "live_trading_authorized": False,
        "september_25_1m": {
            "event_id": sep_id,
            "first_penetration_available_at_et": str(sep_row["penetration_available_at_et"]),
            "fvg_created_bar_start_et": str(sep_row["fvg_created_bar_start_et"]),
            "fvg_created_available_at_et": str(sep_row["fvg_created_available_at_et"]),
            "fvg_age_minutes_from_bar_start_to_reclaim": float(sep_row["fvg_age_minutes_from_bar_start"]),
            "fvg_age_minutes_from_availability_to_reclaim": float(sep_row["fvg_age_minutes_at_reclaim"]),
            "reclaim_available_at_et": str(sep_row["reclaim_available_at_et"]),
            "ifvg_available_at_et": str(sep_row["ifvg_available_at_et"]),
            "penetration_to_reclaim_minutes": float(sep_row["penetration_to_reclaim_minutes"]),
            "reclaim_to_ifvg_minutes": float(sep_row["reclaim_to_ifvg_minutes"]),
            "chronology_class": str(sep_row["chronology_class"]),
            "penetration_time_15m_bucket_end": str(sep_context_row["tf_15m_bucket_end"]),
            "penetration_time_60m_bucket_end": str(sep_context_row["tf_60m_bucket_end"]),
            "penetration_time_240m_bucket_end": str(sep_context_row["tf_240m_bucket_end"]),
            "entry_time_15m_bucket_end": str(sep_context_row["tf_15m_entry_bucket_end"]),
            "entry_time_60m_bucket_end": str(sep_context_row["tf_60m_entry_bucket_end"]),
            "entry_time_240m_bucket_end": str(sep_context_row["tf_240m_entry_bucket_end"]),
            "event_time_context_status": str(sep_context_row["event_time_context_status"]),
            "all_penetration_time_bars_pre_event": bool(sep_context_row["all_selected_bars_precede_event"]),
            "all_entry_time_bars_pre_ifvg": bool(sep_context_row["all_entry_time_bars_precede_ifvg"]),
        },
        "source_boundary": {
            "fvg_age_limit": "No universal maximum FVG age is defined in the reviewed definitive-2026 source; old FVGs are flagged for manual relevance review, not auto-rejected.",
            "ifvg_body_close": "The candidate timestamps use the strict body-close detector from the historical Fede Bootcamp Day 28 / 2025 IFVG source. The definitive-2026 video says the FVG is invalidated but does not specify body-close versus wick-only invalidation. This is an engineering proxy, not a confirmed 2026 rule; manual adjudication remains required.",
            "htf_context": "The definitive-2026 source requires understanding 1H, 4H and 15m context before low-timeframe execution; these OHLC snapshots are causal inputs, not Daily Bias or structure adjudications.",
        },
    }
    source_hashes = {
        "candidate_manifest": _sha(CANDIDATES),
        "base_priority_chronology": _sha(BASE_CHRONOLOGY),
        "base_manual_template": _sha(BASE_TEMPLATE),
        "daily_context": _sha(event_context.DAILY_CONTEXT),
        "15m_bars": _sha(event_context.TIMEFRAME_FILES[15]),
        "60m_bars": _sha(event_context.TIMEFRAME_FILES[60]),
        "240m_bars": _sha(event_context.TIMEFRAME_FILES[240]),
    }
    return {
        "summary": summary,
        "source_hashes": source_hashes,
        "chronology": chronology,
        "context": context,
        "chart_index": chart_index,
        "template": template,
        "packet": packet,
        "visual_context": visual_context,
        "timing_audit": timing_report,
    }


def render_markdown(report: dict) -> str:
    s = report["summary"]
    chronology = report["chronology"]
    packet = report["packet"]
    lines = [
        "# Fede B-2026 — expansión de variantes del mismo barrido",
        "",
        "Fecha: 2026-12-05",
        "",
        "## Resultado",
        "",
        f"- Inventario visual de candidatos: {s['source_candidate_inventory_rows']} filas.",
        f"- Variantes reconciliadas en los seis grupos: {s['selected_same_sweep_variant_rows']}.",
        f"- Eventos de liquidez únicos en el paquete: {s['manual_packet_unique_events']}.",
        f"- Eventos con replay cotejado contra el video original de Fede: {s['source_video_matched_events']}/6.",
        f"- Eventos sin replay emparejado en el video original: {s['source_video_unmatched_events']}/6.",
        f"- Base del detector IFVG usado para generar candidatos: {s['ifvg_detector_source_version']}.",
        f"- Regla de cierre corporal confirmada como regla definitiva 2026: {s['ifvg_rule_confirmed_for_definitive_2026']}.",
        f"- Estado de invalidación IFVG 2026: {s['ifvg_rule_status_for_definitive_2026']}.",
        f"- Variantes preservadas en el paquete: {s['manual_packet_variant_ids']}.",
        f"- Variantes del mismo barrido aún omitidas: {s['unselected_same_sweep_variants']}.",
        f"- Grupos con empate de disponibilidad IFVG más temprana: {s['earliest_ifvg_tie_groups']}.",
        f"- Snapshots causales completos: {s['causal_event_time_context_complete_groups']}/6.",
        f"- Gráficos con paneles HTF cotejados contra las velas fuente: {s['chart_htf_panels_match_source']}/11.",
        f"- Gráficos inspeccionados visualmente en esta ejecución: {s['charts_visually_inspected_this_run']}/11.",
        f"- Gráficos cotejados contra el video original de Fede: {s['charts_source_video_matched']}/11.",
        f"- Gráficos con nota visual escrita: {s['charts_with_written_visual_notes']}/11.",
        f"- Campos de decisión manual completados: {s['manual_decision_fields_populated']}.",
        "",
        "El paquete conserva seis eventos de liquidez, no once operaciones. Las once filas son variantes IFVG asociadas a esos seis barridos/reclaims.",
        "",
        "## Procedencia de los eventos y cotejo con el video",
        "",
        "Los seis eventos son una muestra independiente reconstruida localmente a partir de datos MNQ y snapshots OHLC causales. El video definitivo 2026 revisado (publicado el 27-ago-2026) se usa como fuente metodológica, pero sus ejemplos visuales revisados corresponden a otros gráficos/fechas (17, 19 y 20-ago-2026); ninguno de estos seis eventos tiene replay emparejado con el video. Por eso source_video_timestamp permanece vacío deliberadamente y source_video_match_status queda como not_matched_in_reviewed_definitive_2026_video. No atribuir estos seis ejemplos a Fede.",
        "",
        "",
        "## Cronología completa de las once variantes",
        "",
        "| Fecha | TF | IFVG ET | Penetración ET | Reclaim ET | FVG disponible ET | Edad FVG al reclaim (min) | Reclaim→IFVG (min) | FVG camino/sin tocar | Clase |",
        "|---|---:|---|---|---|---|---:|---:|---:|---|",
    ]
    for row in chronology.to_dict("records"):
        lines.append(
            f"| {row['trading_date']} | {row['ifvg_timeframe_minutes']}m | "
            f"{str(row['ifvg_available_at_et'])[11:16]} | "
            f"{str(row['penetration_available_at_et'])[11:16]} | "
            f"{str(row['reclaim_available_at_et'])[11:16]} | "
            f"{str(row['fvg_created_available_at_et'])[11:16]} | "
            f"{float(row['fvg_age_minutes_at_reclaim']):.0f} | "
            f"{float(row['reclaim_to_ifvg_minutes']):.0f} | "
            f"{row['fvg_path_count_geometric']}/{row['fvg_path_count_untouched_proxy']} | "
            f"{row['chronology_class']} |"
        )
    lines += [
        "",
        "## Representante cronológico y empates por grupo",
        "",
        "| Fecha | Representante de revisión | Primera disponibilidad IFVG | Variantes empatadas en el primer instante | Variantes del grupo |",
        "|---|---|---|---|---|",
    ]
    for row in sorted(packet.to_dict("records"), key=lambda item: str(item["trading_date"])):
        tie_ids = str(row.get("earliest_ifvg_tie_event_ids", "")).replace(";", ", ")
        lines.append(
            f"| {row['trading_date']} | {row['event_id']} | "
            f"{str(row['earliest_ifvg_available_at_et'])[11:16]} | "
            f"{tie_ids or 'ninguna'} | {row['source_event_ids']} |"
        )
    sep = s["september_25_1m"]
    lines += [
        "",
        "### 25 de septiembre — el orden del grupo cambia",
        "",
        "El representante cronológico correcto pasa a ser el IFVG 1m 930, disponible a las 09:31 ET. El 5m 192 llega a las 10:05 y el 15m 64 a las 10:15. Los tres pertenecen al mismo PDH 30,827.50 y al mismo reclaim de las 09:30; no son tres barridos.",
        "",
        "El FVG usado por el candidato 1m comienza a formarse a las 01:31 ET y queda disponible a las 01:32 ET, coincidiendo con la disponibilidad de la primera penetración. La recuperación no se confirma hasta las 09:30. Por eso el FVG tiene 479 minutos desde el inicio de la vela hasta el reclaim y 478 minutos desde su disponibilidad hasta el reclaim. El IFVG 1m se confirma a las 09:31, un minuto después del reclaim.",
        "",
        "La revisión de la estrategia definitiva 2026 no encuentra un límite universal de antigüedad del FVG. Por tanto, los 478 minutos no son un veto automático: se registra la antigüedad y se exige adjudicar manualmente si esa zona seguía siendo el POI relevante. El evento continúa marcado como penetración fuera de la ventana NY AM: la primera penetración fue a la 01:32 y el reclaim a las 09:30. No se declara válido ni inválido por un umbral inventado.",
        "",
        f"Contexto HTF causal al IFVG 09:31: 15m cerrado {sep['entry_time_15m_bucket_end'][11:16]}, 1H cerrado {sep['entry_time_60m_bucket_end'][11:16]}, 4H cerrado {sep['entry_time_240m_bucket_end'][11:16]}. Para la primera penetración 01:32: 15m {sep['penetration_time_15m_bucket_end'][11:16]}, 1H {sep['penetration_time_60m_bucket_end'][11:16]}, 4H {sep['penetration_time_240m_bucket_end'][11:16]} (la última vela 4H corresponde al día anterior).",
        "",
        "### 7 de agosto — empate real entre 5m y 15m",
        "",
        "Los IFVG 5m 191 y 15m 63 quedan disponibles ambos a las 10:00 ET. El 1m 964 aparece a las 10:05. El 5m se conserva como representante técnico por desempate estable de temporalidad, pero no existe una prioridad fuente demostrada entre 5m y 15m: ambos deben compararse visualmente dentro del mismo evento.",
        "",
        "### 31 de julio — alternativa posterior",
        "",
        "El 5m 197 está disponible a las 10:30 ET; el 1m 995 a las 10:36. El segundo queda registrado como variante posterior del mismo PWL/reclaim, no como operación adicional.",
        "",
        "### FVG disponibles después del reclaim",
        "",
        "Los candidatos del 3 de junio y 14 de octubre tienen FVG disponibles cuatro y siete minutos después del reclaim, respectivamente. No se deben presentar como FVG preexistentes al reclaim; siguen como secuencias para revisión manual de POI y reacción. La auditoría no los invalida automáticamente ni los convierte en reglas.",
        "",
        "## Inspección visual de las once variantes",
        "",
    ]
    for event_id in sorted(VISUALLY_INSPECTED):
        row = report["chart_index"].loc[report["chart_index"]["event_id"] == event_id].iloc[0]
        lines.append(f"- {event_id}: {row['visual_inspection_note']}")
    lines += [
        "",
        "Los once gráficos tienen cinco paneles de contexto (semanal, diario, 4H, 1H y 15m) con recuentos cotejados contra las velas completas disponibles al IFVG. Las once inspecciones de esta sección se realizaron sobre reconstrucciones locales de MNQ, no sobre capturas del video original de Fede; por eso no se consideran once cotejos de fuente. El panel semanal del 3 de junio solo tiene una vela completa y no permite adjudicar tendencia semanal. Los paneles OHLC no contienen etiquetas de Daily Bias, swing externo, estructura ni POI; las notas describen lo visible sin completar esos campos discrecionales.",
        "",
        "## Límite metodológico de la fuente",
        "",
        "La estrategia definitiva 2026 exige comprender el contexto de 1H, 4H y 15m y usar un FVG/POI relevante seguido de un IFVG como referencia de entrada. La fuente revisada no define una antigüedad máxima universal para un FVG. El detector que generó los IFVG candidatos usa el cierre corporal estricto de la lección histórica Bootcamp Day 28 / 2025. El video definitivo 2026 dice que el FVG se invalida, pero no especifica en el pasaje revisado si exige cierre de cuerpo o si basta una penetración por mecha. Por tanto, el cierre corporal es un proxy de ingeniería heredado, no una regla 2026 confirmada. El chequeo OHLC solo verifica geometría y cronología.",
        "",
        "Los conteos de FVG geométricos y sin tocar son diagnósticos, no etiquetas de claridad ni filtros de Fede. El Daily Bias, la estructura HTF, el POI relevante, el modelo M1/M2/M3, el objetivo real, la entrada, el stop, BE y TP siguen sin adjudicarse.",
        "",
        "## Integridad y estado operativo",
        "",
        f"- Variantes de cronología: {OUT_CHRONOLOGY.relative_to(ROOT)}.",
        f"- Contexto causal de seis eventos: {OUT_CONTEXT.relative_to(ROOT)}.",
        f"- Índice de once gráficos: {OUT_CHART_INDEX.relative_to(ROOT)}.",
        f"- Paquete manual de seis eventos/once variantes: {OUT_PACKET.relative_to(ROOT)}.",
        "- Los 35 campos manuales por evento permanecen vacíos.",
        "- Señales: 0; operaciones de backtest: 0; trading real: deshabilitado.",
        "",
    ]
    return "\n".join(lines)


def write_outputs(report: dict) -> None:
    report["chronology"].to_csv(OUT_CHRONOLOGY, index=False, encoding="utf-8-sig")
    report["context"].to_csv(OUT_CONTEXT, index=False, encoding="utf-8-sig")
    report["chart_index"].to_csv(OUT_CHART_INDEX, index=False, encoding="utf-8-sig")
    report["template"].to_csv(OUT_TEMPLATE, index=False, encoding="utf-8-sig")
    report["packet"].to_csv(OUT_PACKET, index=False, encoding="utf-8-sig")
    priority = report["chronology"][[
        "event_id", "reclaim_available_at_et", "ifvg_available_at_et",
        "ifvg_timeframe_minutes", "sweep_group_id", "review_rank", "chronology_class",
    ]].merge(
        report["chart_index"][["event_id", "chart_path", "chart_sha256"]],
        on="event_id", how="left", validate="one_to_one",
    )
    priority.to_csv(OUT_PRIORITY_INDEX, index=False, encoding="utf-8-sig")

    json_report = {
        "summary": report["summary"],
        "source_hashes": report["source_hashes"],
        "chronology": report["chronology"].to_dict("records"),
        "context": report["context"].to_dict("records"),
        "chart_index": report["chart_index"].to_dict("records"),
        "packet": report["packet"].to_dict("records"),
    }
    OUT_JSON.write_text(json.dumps(json_report, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(report), encoding="utf-8")


if __name__ == "__main__":
    result = build_report()
    write_outputs(result)
    print(json.dumps(result["summary"], ensure_ascii=False, default=str))
    for row in result["packet"].to_dict("records"):
        print(row["trading_date"], row["event_id"], row["source_event_ids"],
              row["earliest_ifvg_tie_count"], row["primary_selection_basis"])
