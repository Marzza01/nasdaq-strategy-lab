from __future__ import annotations

import csv
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "reports" / "fede_b2026_same_sweep_chronology_11_variants_2026-12-05.csv"
OUTPUT_JSON = ROOT / "reports" / "fede_b2026_cross_timeframe_poi_overlap_2026-12-05.json"
OUTPUT_MD = ROOT / "FEDE_B2026_CROSS_TIMEFRAME_POI_OVERLAP_AUDIT_2026-12-05.md"


def _number(row: dict[str, str], key: str) -> float:
    value = row.get(key, "")
    if value == "":
        raise ValueError(f"Missing numeric field {key!r} in {row.get('event_id')}")
    return float(value)


def _pairwise(a: dict[str, str], b: dict[str, str]) -> dict[str, Any]:
    alo, ahi = _number(a, "fvg_lower"), _number(a, "fvg_upper")
    blo, bhi = _number(b, "fvg_lower"), _number(b, "fvg_upper")
    lo, hi = max(alo, blo), min(ahi, bhi)
    overlap = max(0.0, hi - lo)
    gap = max(0.0, max(alo, blo) - min(ahi, bhi))
    aw, bw = ahi - alo, bhi - blo
    if overlap <= 0:
        relation = "disjoint"
        intersection = None
    elif abs(alo - blo) < 1e-9 and abs(ahi - bhi) < 1e-9:
        relation = "identical"
        intersection = {"lower": round(lo, 4), "upper": round(hi, 4), "width": round(overlap, 4)}
    elif alo >= blo and ahi <= bhi:
        relation = "a_contained_in_b"
        intersection = {"lower": round(lo, 4), "upper": round(hi, 4), "width": round(overlap, 4)}
    elif blo >= alo and bhi <= ahi:
        relation = "b_contained_in_a"
        intersection = {"lower": round(lo, 4), "upper": round(hi, 4), "width": round(overlap, 4)}
    else:
        relation = "partial_overlap"
        intersection = {"lower": round(lo, 4), "upper": round(hi, 4), "width": round(overlap, 4)}
    smaller = min(aw, bw)
    return {
        "timeframe_a_minutes": int(a["ifvg_timeframe_minutes"]),
        "timeframe_b_minutes": int(b["ifvg_timeframe_minutes"]),
        "zone_a": {"lower": round(alo, 4), "upper": round(ahi, 4), "width": round(aw, 4)},
        "zone_b": {"lower": round(blo, 4), "upper": round(bhi, 4), "width": round(bw, 4)},
        "relation": relation,
        "overlap_points": round(overlap, 4),
        "gap_points": round(gap, 4) if relation == "disjoint" else 0.0,
        "overlap_fraction_of_smaller_zone": round(overlap / smaller, 6) if smaller > 0 else None,
        "intersection": intersection,
    }


def build_audit() -> dict[str, Any]:
    with INPUT.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 11:
        raise AssertionError(f"Expected 11 same-sweep variants, found {len(rows)}")

    grouped: dict[tuple[str, str, str], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        key = (row["trading_date"], row["level_name"], row["level_price"])
        grouped[key].append(row)

    events = []
    for (date, level_name, level_price), group in sorted(grouped.items()):
        group.sort(key=lambda r: (int(r["ifvg_timeframe_minutes"]), r["ifvg_available_at_et"]))
        pairs = [_pairwise(a, b) for a, b in combinations(group, 2)]
        common = None
        if len(group) > 1:
            common_low = max(_number(r, "fvg_lower") for r in group)
            common_high = min(_number(r, "fvg_upper") for r in group)
            if common_high > common_low:
                common = {
                    "has_positive_width": True,
                    "lower": round(common_low, 4),
                    "upper": round(common_high, 4),
                    "width": round(common_high - common_low, 4),
                }
            else:
                common = {"has_positive_width": False, "lower": None, "upper": None, "width": 0.0}

        first_time = min(r["ifvg_available_at_et"] for r in group)
        first_rows = [r for r in group if r["ifvg_available_at_et"] == first_time]
        variants = []
        for r in group:
            variants.append({
                "timeframe_minutes": int(r["ifvg_timeframe_minutes"]),
                "fvg_lower": _number(r, "fvg_lower"),
                "fvg_upper": _number(r, "fvg_upper"),
                "fvg_available_at_et": r["fvg_created_available_at_et"],
                "ifvg_available_at_et": r["ifvg_available_at_et"],
                "reclaim_available_at_et": r["reclaim_available_at_et"],
                "fvg_relation_to_reclaim": r["fvg_relation_to_reclaim"],
                "fvg_age_minutes_at_reclaim": float(r["fvg_age_minutes_at_reclaim"]),
                "candidate_adjudication": r["candidate_adjudication"],
            })
        events.append({
            "trading_date": date,
            "level_name": level_name,
            "level_price": float(level_price),
            "candidate_trade_direction": group[0]["candidate_trade_direction"],
            "variant_count": len(group),
            "variants": variants,
            "pairwise_geometry": pairs,
            "common_intersection": common,
            "earliest_ifvg_available_at_et": first_time,
            "earliest_ifvg_timeframes_minutes": sorted(int(r["ifvg_timeframe_minutes"]) for r in first_rows),
            "earliest_ifvg_tie_count": len(first_rows),
            "penetration_available_at_et": group[0]["penetration_available_at_et"],
            "penetration_window": group[0]["penetration_window"],
            "reclaim_available_at_et": group[0]["reclaim_available_at_et"],
            "candidate_window": group[0]["candidate_window"],
        })

    pair_rows = [p for event in events for p in event["pairwise_geometry"]]
    summary = {
        "variant_count": len(rows),
        "unique_event_count": len(events),
        "multi_variant_event_count": sum(e["variant_count"] > 1 for e in events),
        "single_variant_event_count": sum(e["variant_count"] == 1 for e in events),
        "pairwise_comparison_count": len(pair_rows),
        "overlap_pair_count": sum(p["relation"] != "disjoint" for p in pair_rows),
        "disjoint_pair_count": sum(p["relation"] == "disjoint" for p in pair_rows),
        "events_with_common_positive_intersection": sum(bool(e["common_intersection"] and e["common_intersection"]["has_positive_width"]) for e in events),
        "source_video_matched_events": 0,
        "manual_decisions_filled": 0,
        "signals_created": 0,
        "backtest_trades_created": 0,
        "live_execution_enabled": False,
    }
    return {
        "audit": "fede_b2026_cross_timeframe_poi_overlap",
        "date": "2026-12-05",
        "input": "reports/fede_b2026_same_sweep_chronology_11_variants_2026-12-05.csv",
        "summary": summary,
        "events": events,
        "methodology_boundary": {
            "definitive_2026_example": "One reviewed example shows a 5m FVG POI followed by a 1m IFVG sell reference.",
            "not_established": [
                "A universal geometric-overlap requirement between POI and IFVG zones",
                "A universal ranking rule for overlapping 5m and 15m FVGs",
                "A maximum FVG age",
                "Whether 2026 IFVG invalidation requires a body close or permits wick-only invalidation",
                "Whether any of these independent MNQ reconstructions would have been accepted by Fede",
            ],
            "candidate_detector": "The existing candidate timestamps use the historical Bootcamp Day 28 strict body-close detector; this audit does not promote it to a definitive-2026 rule.",
            "source_provenance": "The six MNQ events are independent local reconstructions; none is matched to a replay in the reviewed definitive-2026 Fede video.",
            "interpretation": "Zone overlap is geometric confluence only. It does not prove POI relevance, mitigation, reaction, direction, entry validity, target selection, or trade eligibility.",
        },
    }


def render_markdown(data: dict[str, Any]) -> str:
    lines = [
        "# Fede B-2026  auditoria geometrica de POI entre temporalidades",
        "",
        "Fecha: 2026-12-05",
        "Tarea: F01-03 / F01-07  seleccion de POI y contexto HTF",
        "",
        "## Alcance y limites",
        "",
        "Se comparan exclusivamente los limites geometricos de los 11 FVG candidatos ya registrados en los seis grupos de barrido. El analisis calcula solapamiento, contencion y separacion entre zonas de distintas temporalidades.",
        "",
        "La estrategia definitiva 2026 contiene un ejemplo concreto de 5m FVG como POI seguido de 1m IFVG como referencia de entrada. La fuente no establece que el solapamiento geometrico sea un requisito universal, ni un ranking entre zonas 5m/15m. Por ello, los resultados siguientes son candidatos de revision, no POI validados.",
        "",
        "Los candidatos IFVG conservan el limite de procedencia ya documentado: el detector usa el cierre corporal estricto de Day 28 / 2025; la fuente definitiva 2026 no resuelve cuerpo frente a mecha. Los seis eventos son reconstrucciones independientes de MNQ y no tienen replay emparejado en el video revisado de Fede (0/6).",
        "",
        "## Resumen",
        "",
        f"- Variantes: {data['summary']['variant_count']} en {data['summary']['unique_event_count']} eventos unicos.",
        f"- Grupos con mas de una temporalidad: {data['summary']['multi_variant_event_count']}; grupos de una sola temporalidad: {data['summary']['single_variant_event_count']}.",
        f"- Comparaciones geometricas por pares: {data['summary']['pairwise_comparison_count']}; solapadas: {data['summary']['overlap_pair_count']}; disjuntas: {data['summary']['disjoint_pair_count']}.",
        f"- Eventos con interseccion positiva comun entre todas sus variantes: {data['summary']['events_with_common_positive_intersection']}.",
        "",
        "## Zonas y cronologia por evento",
        "",
        "| Fecha | TF | FVG [inferior, superior] | FVG disponible ET | IFVG disponible ET | Edad al reclaim (min) |",
        "|---|---:|---:|---|---|---:|",
    ]
    for event in data["events"]:
        for v in event["variants"]:
            lines.append(
                f"| {event['trading_date']} | {v['timeframe_minutes']}m | "
                f"[{v['fvg_lower']:.2f}, {v['fvg_upper']:.2f}] | "
                f"{v['fvg_available_at_et'][11:16]} | {v['ifvg_available_at_et'][11:16]} | "
                f"{v['fvg_age_minutes_at_reclaim']:.0f} |"
            )
    lines += [
        "",
        "## Comparaciones entre temporalidades",
        "",
        "| Fecha | Par TF | Relacion geometrica | Solapamiento (puntos) | Separacion (puntos) |",
        "|---|---|---|---:|---:|",
    ]
    for event in data["events"]:
        for p in event["pairwise_geometry"]:
            rel = p["relation"]
            lines.append(
                f"| {event['trading_date']} | {p['timeframe_a_minutes']}m / {p['timeframe_b_minutes']}m | "
                f"{rel} | {p['overlap_points']:.2f} | {p['gap_points']:.2f} |"
            )
    lines += [
        "",
        "## Hallazgos relevantes",
        "",
        "### 31 de julio  5m y 1m no comparten zona",
        "",
        "El FVG 5m [28,192.25, 28,240.50] y el FVG 1m [28,259.00, 28,264.25] estan separados por 18.50 puntos. El IFVG 5m esta disponible a las 10:30 y el IFVG 1m a las 10:36. Por geometria, la zona 1m no es una subzona del FVG 5m de esta variante. Esto no descarta que hubiera otro POI relevante: solo impide afirmar que estas dos zonas son la misma zona o que se solapan.",
        "",
        "### 7 de agosto  solapamiento 5m/15m y empate temporal",
        "",
        "El FVG 5m [29,685.50, 29,738.00] queda contenido en el FVG 15m [29,685.50, 29,801.75], con 52.50 puntos de solapamiento. Ambos IFVG estan disponibles a las 10:00 ET. El FVG 1m [29,623.25, 29,630.50] esta separado de ambos por 55.00 puntos. La geometria respalda una confluencia 5m/15m, pero no decide cual temporalidad debe prevalecer ni convierte el 1m en trigger de esas zonas.",
        "",
        "### 25 de septiembre  interseccion comun 1m/5m/15m",
        "",
        "El FVG 1m [30,809.25, 30,820.25] queda contenido en el FVG 5m [30,809.25, 30,838.00]. El FVG 15m [30,813.00, 30,846.25] se solapa parcialmente con ambos. La interseccion comun de las tres zonas es [30,813.00, 30,820.25], de 7.25 puntos. El IFVG 1m aparece a las 09:31 ET, antes que el 5m (10:05) y el 15m (10:15).",
        "",
        "La posible secuencia 5m FVG POI -> 1m IFVG merece inspeccion prioritaria por su solapamiento geometrico. Sin embargo, el FVG 5m estaba disponible desde las 01:40 ET y tenia 470 minutos al reclaim de las 09:30; el FVG 1m estaba disponible desde la 01:32 y tenia 478 minutos. La penetracion inicial tambien fue a la 01:32, fuera de las ventanas de estrategia revisadas. La fuente no define un maximo universal de antiguedad del FVG, por lo que no corresponde descartarlo por edad ni aceptarlo automaticamente.",
        "",
        "### 3 de junio, 7 de octubre y 14 de octubre  comparacion multi-TF no disponible",
        "",
        "Cada uno de estos eventos tiene una sola variante IFVG en el paquete actual. No puede afirmarse con este conjunto si existe una zona FVG coincidente en otra temporalidad.",
        "",
        "## Orden de revision POI recomendado",
        "",
        "1. **25 de septiembre:** comprobar visualmente si el precio reacciona desde la interseccion 1m/5m/15m antes del IFVG 1m de las 09:31; conservar explicitamente el problema de antiguedad y el barrido fuera de ventana.",
        "2. **7 de agosto:** revisar el empate 5m/15m de las 10:00 y la confluencia de zonas; no introducir un desempate metodologico no documentado.",
        "3. **31 de julio:** revisar la reaccion real en la zona 5m y la variante IFVG 1m posterior; las zonas de los dos candidatos no se solapan.",
        "4. **3 de junio, 7 de octubre y 14 de octubre:** requieren evidencia de otra temporalidad antes de cualquier comparacion multi-TF.",
        "",
        "Este orden es una prioridad de investigacion geometrica, no un ranking de entradas ni una recomendacion de trading.",
        "",
        "## Decision de ingenieria",
        "",
        "- No se modifica el paquete manual ni se rellena ninguno de los 35 campos de decision por evento.",
        "- No se cambia la seleccion de variantes ni se declara valido un POI.",
        "- Daily Bias, alineacion HTF, modelo M1/M2/M3, entry, stop, BE y TP permanecen manuales o sin adjudicar.",
        "- Senales: 0; operaciones de backtest: 0; ejecucion real: deshabilitada.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    data = build_audit()
    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUTPUT_MD.write_text(render_markdown(data), encoding="utf-8")
    print(json.dumps(data["summary"], ensure_ascii=False, sort_keys=True))
    for event in data["events"]:
        if event["variant_count"] > 1:
            print(event["trading_date"], json.dumps(event["pairwise_geometry"], ensure_ascii=False), "common=", event["common_intersection"])


if __name__ == "__main__":
    main()
