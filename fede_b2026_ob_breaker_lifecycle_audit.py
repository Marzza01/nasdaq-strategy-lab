"""Causal lifecycle audit of opposite-candle OB candidates; never labels OBs or Breakers."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

import pandas as pd

from fede_b2026_artifact_reconciliation import build_report

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
SOURCE = REPORTS / "fede_zone_anchor_review_2026-12-03.json"
CHRONOLOGY = REPORTS / "fede_b2026_priority_chronology_audit_2026-11-30.csv"
ZONE_CSV = REPORTS / "fede_b2026_ob_breaker_zone_lifecycle_2026-12-03.csv"
ANCHOR_CSV = REPORTS / "fede_b2026_ob_breaker_anchor_lifecycle_2026-12-03.csv"
SUMMARY_JSON = REPORTS / "fede_b2026_ob_breaker_lifecycle_2026-12-03.json"
SUMMARY_MD = ROOT / "FEDE_B2026_OB_BREAKER_LIFECYCLE_2026-12-03.md"

ZONE_TYPES = ("last_full", "last_body", "series_full")
ANCHOR_TYPES = (
    "last_opposite_close",
    "first_opposite_open",
    "last_opposite_open",
    "next_completed_candle_open",
)


def classify_zone_lifecycle(zone: dict) -> str:
    """Describe observed geometry without assigning a source-methodology label."""
    invalid = zone.get("first_strict_opposite_close_available")
    retest = zone.get("first_later_overlap_available")
    touch = zone.get("first_touch_available")
    if invalid is None:
        return "touched_no_strict_opposite_close" if touch else "untouched_through_decision"
    if retest is None:
        return "strict_opposite_close_no_later_overlap"
    if pd.Timestamp(retest) <= pd.Timestamp(invalid):
        return "same_bar_overlap_ambiguous"
    return "strict_opposite_close_then_later_overlap"


def _check_observed_time(value, available, decision, field, event_id):
    if value is None:
        return
    stamp = pd.Timestamp(value)
    if stamp.tzinfo is None:
        raise ValueError(f"{event_id}: {field} must be timezone-aware")
    if stamp < pd.Timestamp(available) or stamp > pd.Timestamp(decision):
        raise ValueError(f"{event_id}: {field} falls outside candidate-to-decision window")


def scan_bootcamp_breaker_mentions():
    """Scan all 50 recovered Bootcamp caption files; hits are mentions, not lifecycle rules."""
    manifest_path = REPORTS / "fede_extended_bootcamp_caption_audit_2026-12-03.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    cue_pattern = re.compile(
        r"(?m)^(\d{2}):(\d{2}):(\d{2}\.\d{3}) --> .*?\n(.*?)(?=\n\s*\n|\Z)",
        re.S,
    )
    breaker_pattern = re.compile(r"\bbreaker\b|breaker\s+block|bloque\s+breaker", re.I)
    hits = []
    for source in manifest["sources"]:
        path = ROOT / source["source_file"]
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        for match in cue_pattern.finditer(text):
            cue = " ".join(html.unescape(re.sub(r"<[^>]+>", "", match.group(4))).split())
            if not breaker_pattern.search(cue):
                continue
            seconds = int(match.group(1)) * 3600 + int(match.group(2)) * 60 + float(match.group(3))
            hits.append({
                "lesson_day": int(source["lesson_day"]),
                "title": source["title"],
                "timestamp": f"{int(seconds // 3600):02d}:{int(seconds % 3600 // 60):02d}:{seconds % 60:06.3f}",
                "text": cue,
            })
    days = sorted({x["lesson_day"] for x in hits})
    return {
        "bootcamp_caption_sources_scanned": len(manifest["sources"]),
        "total_caption_cues": int(manifest["total_caption_cues"]),
        "breaker_keyword_cue_hits": len(hits),
        "lessons_with_hits": days,
        "hits": hits,
    }


def build_audit():
    source_rows = json.loads(SOURCE.read_text(encoding="utf-8"))
    chronology = pd.read_csv(CHRONOLOGY)
    if chronology.event_id.duplicated().any():
        raise ValueError("duplicate event IDs in chronology")
    event_map = chronology.set_index("event_id").to_dict("index")
    primary, _ = build_report()
    primary_ids = set(primary.event_id.astype(str))

    zone_rows = []
    anchor_rows = []
    seen = set()
    for record in source_rows:
        event_id = str(record["event_id"])
        if event_id not in event_map:
            raise ValueError(f"unknown chronology event: {event_id}")
        key = (event_id, int(record["tf"]))
        if key in seen:
            raise ValueError(f"duplicate zone review row: {key}")
        seen.add(key)
        meta = event_map[event_id]
        decision = pd.Timestamp(record["decision"])
        expected_decision = pd.Timestamp(meta["ifvg_available_at_et"])
        freeze = pd.Timestamp(record["freeze"])
        expected_freeze = pd.Timestamp(meta["penetration_available_at_et"]) - pd.Timedelta(minutes=1)
        if decision != expected_decision or freeze != expected_freeze:
            raise ValueError(f"{event_id}: zone report decision/freeze disagrees with chronology")
        available = pd.Timestamp(record["candidate_available"])
        series_start = pd.Timestamp(record["candidate_series_start"])
        if any(x.tzinfo is None for x in (decision, freeze, available, series_start)):
            raise ValueError(f"{event_id}: timestamps must be timezone-aware")
        if not (series_start < available <= freeze <= decision):
            raise ValueError(f"{event_id}: candidate/freeze/decision order is invalid")
        if int(record["series_candles"]) < 1 or int(record["tf"]) not in (1, 5):
            raise ValueError(f"{event_id}: invalid opposite-candle series metadata")

        common = {
            "event_id": event_id,
            "sweep_group_id": str(meta["sweep_group_id"]),
            "is_primary_variant": event_id in primary_ids,
            "trading_date": str(meta["trading_date"]),
            "candidate_window": str(meta["candidate_window"]),
            "candidate_direction": str(meta["candidate_trade_direction"]),
            "ifvg_timeframe_minutes": int(meta["ifvg_timeframe_minutes"]),
            "review_timeframe_minutes": int(record["tf"]),
            "candidate_series_start_et": series_start.isoformat(),
            "candidate_available_et": available.isoformat(),
            "freeze_et": freeze.isoformat(),
            "decision_et": decision.isoformat(),
            "opposite_series_candles": int(record["series_candles"]),
        }

        for zone_name in ZONE_TYPES:
            zone = record["zones"][zone_name]
            lower, upper = float(zone["lower"]), float(zone["upper"])
            if lower > upper:
                raise ValueError(f"{event_id}: inverted {zone_name} bounds")
            for field in (
                "first_touch_available",
                "first_strict_opposite_close_available",
                "first_later_overlap_available",
                "first_postfreeze_touch_available",
            ):
                _check_observed_time(zone.get(field), available, decision, field, event_id)
            invalid = zone.get("first_strict_opposite_close_available")
            retest = zone.get("first_later_overlap_available")
            if retest is not None and invalid is None:
                raise ValueError(f"{event_id}: later overlap exists without an invalidation close")
            if retest is not None and invalid is not None and pd.Timestamp(retest) < pd.Timestamp(invalid):
                raise ValueError(f"{event_id}: later overlap precedes invalidation")
            zone_rows.append({
                **common,
                "zone_geometry": zone_name,
                "lower": lower,
                "upper": upper,
                "first_touch_available_et": zone.get("first_touch_available"),
                "first_strict_opposite_close_available_et": invalid,
                "first_later_overlap_available_et": retest,
                "first_postfreeze_touch_available_et": zone.get("first_postfreeze_touch_available"),
                "lifecycle_observation": classify_zone_lifecycle(zone),
                "source_ob_adjudication": None,
                "source_breaker_adjudication": None,
                "eligible_for_trade_signal": False,
            })

        for anchor_name in ANCHOR_TYPES:
            anchor = record["anchor_checks"].get(anchor_name)
            if anchor is None:
                anchor_rows.append({
                    **common,
                    "anchor_variant": anchor_name,
                    "anchor_level": None,
                    "first_close_beyond_available_et": None,
                    "first_postfreeze_close_beyond_available_et": None,
                    "anchor_status": "level_unavailable",
                    "source_cisd_anchor_adjudication": None,
                    "eligible_for_trade_signal": False,
                })
                continue
            for field in ("first_close_beyond_available", "first_postfreeze_close_beyond_available"):
                _check_observed_time(anchor.get(field), available, decision, field, event_id)
            anchor_rows.append({
                **common,
                "anchor_variant": anchor_name,
                "anchor_level": float(anchor["level"]),
                "first_close_beyond_available_et": anchor.get("first_close_beyond_available"),
                "first_postfreeze_close_beyond_available_et": anchor.get("first_postfreeze_close_beyond_available"),
                "anchor_status": (
                    "postfreeze_close_beyond"
                    if anchor.get("first_postfreeze_close_beyond_available")
                    else "no_postfreeze_close_beyond_by_decision"
                ),
                "source_cisd_anchor_adjudication": None,
                "eligible_for_trade_signal": False,
            })

    zones = pd.DataFrame(zone_rows)
    anchors = pd.DataFrame(anchor_rows)
    if len(source_rows) != 14 or len(zones) != 42 or len(anchors) != 56:
        raise ValueError("source zone-anchor inventory changed; review before accepting audit")
    primary_zones = zones.loc[zones.is_primary_variant]
    primary_anchors = anchors.loc[anchors.is_primary_variant]
    state_counts = {
        str(k): int(v)
        for k, v in primary_zones.lifecycle_observation.value_counts().sort_index().items()
    }
    anchor_counts = {
        str(k): int(v)
        for k, v in primary_anchors.anchor_status.value_counts().sort_index().items()
    }
    lifecycle_by_case = {}
    for (day, tf), group in primary_zones.groupby(["trading_date", "review_timeframe_minutes"]):
        counts = {str(k): int(v) for k, v in group.lifecycle_observation.value_counts().items()}
        lifecycle_by_case[f"{day}|{int(tf)}m"] = {
            "direction": str(group.candidate_direction.iloc[0]),
            "opposite_series_candles": int(group.opposite_series_candles.iloc[0]),
            "zone_geometry_count": int(len(group)),
            "lifecycle_counts": counts,
        }
    anchors_by_case = {}
    for (day, tf), group in primary_anchors.groupby(["trading_date", "review_timeframe_minutes"]):
        counts = {str(k): int(v) for k, v in group.anchor_status.value_counts().items()}
        anchors_by_case[f"{day}|{int(tf)}m"] = {
            "ifvg_timeframe_minutes": int(group.ifvg_timeframe_minutes.iloc[0]),
            "anchor_variant_count": int(len(group)),
            "anchor_status_counts": counts,
        }
    breaker_scan = scan_bootcamp_breaker_mentions()
    summary = {
        "status": "causal_ob_breaker_geometry_lifecycle_inventory_only",
        "source_zone_review_rows": int(len(source_rows)),
        "unique_event_variants": int(zones.event_id.nunique()),
        "unique_sweep_groups": int(zones.loc[zones.is_primary_variant, "sweep_group_id"].nunique()),
        "primary_event_variants": int(zones.loc[zones.is_primary_variant, "event_id"].nunique()),
        "primary_zone_geometry_rows": int(len(primary_zones)),
        "alternative_zone_geometry_rows": int((~zones.is_primary_variant).sum()),
        "zone_geometry_rows": int(len(zones)),
        "primary_zone_lifecycle_counts": state_counts,
        "primary_lifecycle_by_event_timeframe": lifecycle_by_case,
        "primary_anchor_variant_rows": int(len(primary_anchors)),
        "primary_anchor_status_counts": anchor_counts,
        "primary_anchor_status_by_event_timeframe": anchors_by_case,
        "anchor_variant_rows": int(len(anchors)),
        "opposite_series_length_counts": {
            str(k): int(v)
            for k, v in zones.loc[zones.is_primary_variant]
                .drop_duplicates(["event_id", "review_timeframe_minutes"])
                .opposite_series_candles.value_counts().sort_index().items()
        },
        "source_caption_scan": breaker_scan,
        "source_ob_rule_evidence": (
            "Day 34 transcript extraction relates the CISD anchor to the last opposite candle/series "
            "before displacement and calls it an Order Block. The exact anchor is ambiguous: last "
            "opposite close versus next candle open/zone extent."
        ),
        "source_breaker_rule_evidence": (
            f"A cross-caption scan of all {breaker_scan['bootcamp_caption_sources_scanned']} recovered Spanish Bootcamp VTT sources "
            f"found {breaker_scan['breaker_keyword_cue_hits']} Breaker/Breaker Block caption-cue hits in Days "
            f"{', '.join(str(x) for x in breaker_scan['lessons_with_hits'])}. Days 31 and 38 name it as a possible POI category; "
            "Day 44 shows a reaction example. No primary caption defines formation, close-vs-wick break, zone boundary, "
            "opposite-side retest, invalidation or expiry. These are mentions, not lifecycle adjudications."
        ),
        "engineering_proxy_definition": (
            "The source zone review inventories the last consecutive opposite-candle series before freeze, "
            "three geometric extents, first overlap, strict close beyond the full extent, and later overlap "
            "through the decision. This is not a source-defined OB or Breaker detector."
        ),
        "source_ob_adjudications": 0,
        "source_breaker_adjudications": 0,
        "source_cisd_anchor_adjudications": 0,
        "trade_signals": 0,
        "backtest_trades": 0,
        "live_orders": 0,
        "limitations": [
            "The original Day 34 chart/audio anchor selection remains unverified.",
            "The 50-lesson Breaker scan covers recovered Spanish auto-captions only; technical terms may be mistranscribed and original audio/chart context remains unreviewed.",
            "The current geometric inventory does not test a source-defined displacement or BOS condition.",
            "A strict close beyond a candidate zone followed by later overlap is only a lifecycle observation, not a Breaker label.",
            "Three candidate zone extents (last candle full range, last candle body, consecutive series full range) are sensitivities, not interchangeable source rules.",
            "The 2026-09-25 15m variant is an alternative within the same sweep group and is not a second independent event.",
            "No manual OB, Breaker, CISD anchor, external range, protected swing, Daily Bias, model, or trade decision is populated.",
        ],
    }
    return zones, anchors, summary


def write_report():
    zones, anchors, summary = build_audit()
    breaker_scan = summary["source_caption_scan"]
    REPORTS.mkdir(exist_ok=True)
    zones.to_csv(ZONE_CSV, index=False)
    anchors.to_csv(ANCHOR_CSV, index=False)
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    counts = summary["primary_zone_lifecycle_counts"]
    lines = [
        "# Fede B-2026 - Order Block / Breaker lifecycle audit",
        "",
        "Fecha: 2026-12-03",
        "",
        "## Alcance",
        "",
        "Auditoria causal de las series de velas opuestas y de su geometria, no detector ni adjudicacion de OB/Breaker.",
        "El inventario original se congela en el momento previo a la penetracion y se observa solo hasta la decision IFVG.",
        "",
        "## Resultado",
        "",
        f"- Grupos de barrido independientes: {summary['unique_sweep_groups']}",
        f"- Variantes de evento: {summary['unique_event_variants']} (una variante alternativa del mismo barrido)",
        f"- Filas geometricas de los seis eventos principales: {summary['primary_zone_geometry_rows']}",
        f"- Variantes geometricas alternativas: {summary['alternative_zone_geometry_rows']}",
        f"- Anclas candidatas evaluadas en eventos principales: {summary['primary_anchor_variant_rows']}",
        f"- Longitud de series opuestas: {summary['opposite_series_length_counts']}",
        "",
        "| Observacion geometrica en los eventos principales | Casos |",
        "|---|---:|",
        f"| Cierre estricto mas alla de la zona y posterior solapamiento | {counts.get('strict_opposite_close_then_later_overlap', 0)} |",
        f"| Zona tocada sin cierre estricto mas alla | {counts.get('touched_no_strict_opposite_close', 0)} |",
        f"| Zona sin contacto hasta la decision | {counts.get('untouched_through_decision', 0)} |",
        f"| Cierre estricto sin solapamiento posterior | {counts.get('strict_opposite_close_no_later_overlap', 0)} |",
        "",
        "### Desglose por evento y temporalidad de la serie opuesta",
        "",
        "| Fecha | Direccion | TF | Velas opuestas | Cierre + solapamiento | Tocada sin cierre | Sin contacto |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for key, item in summary["primary_lifecycle_by_event_timeframe"].items():
        day, tf = key.split("|")
        state = item["lifecycle_counts"]
        lines.append(
            f"| {day} | {item['direction']} | {tf} | {item['opposite_series_candles']} | "
            f"{state.get('strict_opposite_close_then_later_overlap', 0)} | "
            f"{state.get('touched_no_strict_opposite_close', 0)} | "
            f"{state.get('untouched_through_decision', 0)} |"
        )
    lines += [
        "",
        "## Diferencias de ancla CISD",
        "",
        "Se comparan cuatro niveles candidatos: cierre de la ultima vela opuesta, apertura de la primera, apertura de la ultima y apertura de la vela siguiente. No se selecciona uno.",
        "",
        "| Estado del nivel candidato | Casos |",
        "|---|---:|",
    ]
    for key, value in summary["primary_anchor_status_counts"].items():
        lines.append(f"| {key} | {value} |")
    lines += [
        "",
        "### Sensibilidad por evento y temporalidad",
        "",
        "| Fecha | TF de revisi?n | TF IFVG | Anclas cruzadas tras freeze | Sin cruce | Nivel no disponible |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for key, item in summary["primary_anchor_status_by_event_timeframe"].items():
        day, tf = key.split("|")
        state = item["anchor_status_counts"]
        lines.append(
            f"| {day} | {tf} | {item['ifvg_timeframe_minutes']}m | "
            f"{state.get('postfreeze_close_beyond', 0)} | "
            f"{state.get('no_postfreeze_close_beyond_by_decision', 0)} | "
            f"{state.get('level_unavailable', 0)} |"
        )
    lines += [
        "",
        "## Lectura metodologica",
        "",
        "- El rulebook primario (Día 34) relaciona el ancla CISD con la ultima vela/serie opuesta antes del desplazamiento y la denomina Order Block.",
        "- La extraccion no resuelve de forma uniforme si el nivel exacto es el cierre, la apertura de la vela siguiente o el rango de varias velas.",
        "- El Breaker aparece nombrado como categoria POI en el material del Bootcamp, pero no hay una regla fuente verificada de formacion, invalidacion y retesteo en el material recuperado.",
        "- Las observaciones de cierre mas alla de una zona y posterior solapamiento sirven para seleccionar ejemplos que merecen inspeccion; no demuestran que Fede los llame Breakers.",
        "",
        "## Archivos reproducibles",
        "",
        f"- {ZONE_CSV.relative_to(ROOT).as_posix()}",
        f"- {ANCHOR_CSV.relative_to(ROOT).as_posix()}",
        f"- {SUMMARY_JSON.relative_to(ROOT).as_posix()}",
        "- fede_b2026_ob_breaker_lifecycle_audit.py",
        "- test_fede_b2026_ob_breaker_lifecycle_audit.py",
        "",
        "## Estado",
        "",
        "Cero adjudicaciones manuales OB/Breaker/CISD; cero señales, operaciones de backtest u ordenes reales.",
        "La proxima validacion requiere evidencia visual/audio original del Día 34 y ejemplos del Día 38; no se rellenan las brechas por conocimiento generico.",
        "",
    ]
    lines += [
        "",
        "## New primary-caption evidence (Days 18, 31, 38 and 44, 2026-12-03)",
        "",
        "The recovered Day 18 Spanish captions (02:57-03:51; 05:58-06:55; 08:16-08:48) describe the historical OB model as the last opposite candle or candle series before the change in trend. Its older high-quality criteria include an associated inefficiency/FVG, a BOS that produces MSS, liquidity taken before price returns to the zone, and no prior mitigation. The lesson distinguishes an extreme OB before the full move from a decisional OB immediately before BOS. The speaker later says he no longer uses the old wait-for-HTF-OB approach as a mandatory entry model because it can leave too few opportunities. These are source-described historical criteria, not automatically imposed B-2026 filters. Exact body/wick boundaries remain visually dependent.",
        "",
        f"A cross-source keyword audit of all {breaker_scan['bootcamp_caption_sources_scanned']} recovered Spanish Bootcamp auto-caption VTTs finds {breaker_scan['breaker_keyword_cue_hits']} Breaker/Breaker Block caption-cue hits in Days {', '.join(str(x) for x in breaker_scan['lessons_with_hits'])}. Days 31 and 38 list Breaker as a possible POI category; Day 44 shows a reaction example. No primary caption defines the lifecycle (formation, close-vs-wick break, zone boundary, opposite-side retest, invalidation or expiry). These are mentions, not adjudications. The 24 close-then-overlap observations remain geometry candidates only and are not labelled Breakers.",
        "",
        "The Day 34 captions (03:43-05:31) add that Fede usually marks the close of the last opposite candle before the first candle in the new direction, while also mentioning opening/previous-close alternatives. Body close beyond the level is required. This narrows the source evidence but does not select one universal anchor; the four existing alternatives remain in the manual packet.",
        "",
        "## Additional IFVG and current-strategy source cross-check (Day 28 / definitive 2026)",
        "",
        "Day 28 confirms that a wick through an FVG does not itself invert it; a body close beyond the relevant boundary is required. It also requires one clear FVG on the path to the target and rejects forcing a choice when several appear. The definitive 2026 strategy makes IFVG part of the core three-element model (manipulation, IFVG, clear objective). Days 31/38/44 mention Breaker but do not add a lifecycle definition. Formation, invalidation, retest and expiry remain PENDING.",
        "",
    ]
    SUMMARY_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return zones, anchors, summary


if __name__ == "__main__":
    write_report()
