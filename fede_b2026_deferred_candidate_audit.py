"""Register later same-sweep IFVG candidates without promoting them to trades.

This audit compares the broader visual-review candidate set with the seven-row
priority index and six-event manual packet. It is evidence triage only.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from fede_b2026_manual_adjudication_packet import MANUAL_DECISION_FIELDS

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
CANDIDATES = REPORTS / "fede_b2026_event_review_candidates_132.csv"
PRIORITY = REPORTS / "fede_b2026_priority_chart_index_v2.csv"
PACKET = REPORTS / "fede_b2026_manual_adjudication_packet_6_unique_2026-11-30.csv"
TARGETS = REPORTS / "fede_b2026_target_inventory_2026-12-03.csv"
HTF = REPORTS / "fede_b2026_htf_context_coverage_2026-12-03.json"
OUT_JSON = REPORTS / "fede_b2026_deferred_candidate_audit_2026-12-05.json"
OUT_MD = ROOT / "FEDE_B2026_DEFERRED_CANDIDATE_AUDIT_2026-12-05.md"


def _stamp(value: str) -> pd.Timestamp:
    ts = pd.Timestamp(value)
    if ts.tzinfo is None:
        raise ValueError(f"timestamp must be timezone-aware: {value}")
    return ts


def _key(row: dict, reclaim_field: str) -> tuple:
    return (
        str(row["trading_date"]),
        str(row["level_name"]),
        round(float(row["level_price"]), 8),
        _stamp(str(row[reclaim_field])).isoformat(),
    )


def _group_id(key: tuple) -> str:
    return "|".join((key[0], key[1], str(key[2]), key[3]))


def _chart_rel(event_id: str) -> str:
    parts = event_id.split("|")
    if len(parts) != 5:
        raise ValueError(f"unexpected event_id: {event_id}")
    trading_date, window, level, timeframe, suffix = parts
    return str(Path("reports") / "fede_b2026_visual_review" / "charts" /
               f"{trading_date}__{window}__{level}__{timeframe}__{suffix}.svg")


def _sha(path: Path) -> str | None:
    if not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_report(candidates=None, priority=None, packet=None, targets=None, htf=None, root: Path = ROOT) -> dict:
    candidates = pd.read_csv(CANDIDATES if candidates is None else candidates, dtype={"event_id": str}) if not isinstance(candidates, pd.DataFrame) else candidates.copy()
    priority = pd.read_csv(PRIORITY if priority is None else priority, dtype={"event_id": str}) if not isinstance(priority, pd.DataFrame) else priority.copy()
    packet = pd.read_csv(PACKET if packet is None else packet, dtype={"event_id": str}, keep_default_na=False) if not isinstance(packet, pd.DataFrame) else packet.copy()
    targets = pd.read_csv(TARGETS if targets is None else targets, dtype={"event_id": str}) if not isinstance(targets, pd.DataFrame) else targets.copy()
    htf = json.loads((HTF if htf is None else htf).read_text(encoding="utf-8")) if not isinstance(htf, dict) else htf

    required_candidates = {
        "event_id", "trading_date", "level_name", "level_price", "sweep_available_at",
        "ifvg_available_at", "ifvg_timeframe_minutes", "fvg_lower", "fvg_upper",
        "inversion_close", "candidate_target_name", "candidate_target_price",
        "fvg_path_count", "fvg_path_count_untouched", "fvg_path_count_not_fully_filled",
        "visual_review_priority",
    }
    required_priority = {
        "event_id", "reclaim_available_at_et", "ifvg_available_at_et",
        "ifvg_timeframe_minutes",
    }
    if required_candidates - set(candidates.columns):
        raise ValueError(f"candidate manifest missing {sorted(required_candidates-set(candidates.columns))}")
    if required_priority - set(priority.columns):
        raise ValueError(f"priority index missing {sorted(required_priority-set(priority.columns))}")
    for name, frame in (("candidates", candidates), ("priority", priority), ("packet", packet)):
        if frame.event_id.duplicated().any():
            raise ValueError(f"duplicate event_id in {name}")

    candidate_ids = set(candidates.event_id.astype(str))
    priority_ids = set(priority.event_id.astype(str))
    if not priority_ids.issubset(candidate_ids):
        raise ValueError(f"priority IDs missing from candidate inventory: {sorted(priority_ids-candidate_ids)}")

    packet_variants = set()
    for row in packet.to_dict("records"):
        variants = [x for x in str(row.get("source_event_ids", "")).split(";") if x]
        if row["event_id"] not in variants:
            raise ValueError(f"{row['event_id']}: packet primary absent from source_event_ids")
        packet_variants.update(variants)
    if packet_variants != priority_ids:
        raise ValueError("manual packet variants do not reconcile exactly to the seven-row priority index")
    if not set(packet.event_id.astype(str)).issubset(priority_ids):
        raise ValueError("manual packet primary is not in the priority index")

    candidate_groups = {}
    for row in candidates.to_dict("records"):
        candidate_groups.setdefault(_key(row, "sweep_available_at"), []).append(row)
    candidate_by_id = {str(row["event_id"]): row for row in candidates.to_dict("records")}
    priority_groups = {}
    for row in priority.to_dict("records"):
        candidate = candidate_by_id[str(row["event_id"])]
        if _stamp(candidate["sweep_available_at"]) != _stamp(row["reclaim_available_at_et"]):
            raise ValueError(f"{row['event_id']}: priority reclaim does not match candidate sweep/reclaim")
        priority_groups.setdefault(_key(candidate, "sweep_available_at"), []).append(row)

    packet_by_group = {str(row["sweep_group_id"]): row for row in packet.to_dict("records")}
    deferred, conflicts, ties, group_records = [], [], [], []

    for key, p_rows in priority_groups.items():
        p_rows = sorted(p_rows, key=lambda x: (_stamp(x["ifvg_available_at_et"]), int(x["ifvg_timeframe_minutes"])))
        primary = p_rows[0]
        group_rows = candidate_groups.get(key, [])
        if not group_rows:
            raise ValueError(f"priority group has no broader candidate rows: {key}")
        ordered = sorted(group_rows, key=lambda x: (_stamp(x["ifvg_available_at"]), int(x["ifvg_timeframe_minutes"])))
        primary_time = _stamp(primary["ifvg_available_at_et"])
        gid = _group_id(key)
        packet_row = packet_by_group.get(gid)
        if packet_row is None:
            raise ValueError(f"priority group missing from six-event packet: {gid}")
        if str(packet_row["event_id"]) != str(primary["event_id"]):
            raise ValueError(f"{gid}: packet primary is not the earliest priority IFVG")
        expected_priority_variants = {str(x["event_id"]) for x in p_rows}
        actual_packet_variants = {x for x in str(packet_row["source_event_ids"]).split(";") if x}
        if expected_priority_variants != actual_packet_variants:
            raise ValueError(f"{gid}: packet variants differ from priority index")

        for row in ordered:
            event_id = str(row["event_id"])
            if event_id in priority_ids:
                continue
            available = _stamp(row["ifvg_available_at"])
            delta = (available - primary_time).total_seconds() / 60.0
            chart_rel = _chart_rel(event_id)
            chart_path = root / chart_rel
            item = {
                "primary_event_id": str(primary["event_id"]),
                "primary_ifvg_timeframe_minutes": int(primary["ifvg_timeframe_minutes"]),
                "primary_ifvg_available_at_et": primary_time.isoformat(),
                "candidate_event_id": event_id,
                "candidate_ifvg_timeframe_minutes": int(row["ifvg_timeframe_minutes"]),
                "candidate_ifvg_available_at_et": available.isoformat(),
                "minutes_after_primary": delta,
                "same_sweep_group": True,
                "candidate_is_in_priority_index": False,
                "candidate_visual_review_priority": str(row.get("visual_review_priority", "")),
                "candidate_target_name_proxy": str(row.get("candidate_target_name", "")),
                "candidate_target_price_proxy": float(row["candidate_target_price"]),
                "candidate_fvg_lower": float(row["fvg_lower"]),
                "candidate_fvg_upper": float(row["fvg_upper"]),
                "candidate_inversion_close": float(row["inversion_close"]),
                "candidate_fvg_path_count_geometric": int(row["fvg_path_count"]),
                "candidate_fvg_path_count_untouched": int(row["fvg_path_count_untouched"]),
                "candidate_fvg_path_count_not_fully_filled": int(row["fvg_path_count_not_fully_filled"]),
                "candidate_chart_path": chart_rel,
                "candidate_chart_exists": chart_path.is_file(),
                "candidate_chart_sha256": _sha(chart_path),
            }
            if delta < 0:
                conflicts.append(item)
            elif delta == 0:
                ties.append(item)
            else:
                deferred.append(item)

        earliest_broader = ordered[0]
        group_records.append({
            "sweep_group_id": gid,
            "primary_event_id": str(primary["event_id"]),
            "priority_variant_ids": [str(x["event_id"]) for x in p_rows],
            "broader_candidate_ids": [str(x["event_id"]) for x in ordered],
            "earliest_priority_ifvg_available_at_et": primary_time.isoformat(),
            "earliest_broader_candidate_id": str(earliest_broader["event_id"]),
            "packet_primary_matches_earliest_priority": True,
            "packet_primary_matches_earliest_broader_candidate": str(packet_row["event_id"]) == str(earliest_broader["event_id"]),
        })

    if packet[MANUAL_DECISION_FIELDS].fillna("").astype(str).apply(
        lambda col: col.str.strip().ne("")
    ).any().any():
        raise ValueError("manual decision fields were populated by the deferred-candidate audit")

    target_event = "2026-07-31|ny_am_0930_1100|prev_week_low|5m|197"
    target_row = targets[
        (targets["event_id"].astype(str) == target_event)
        & (targets["target_name"].astype(str) == "prev_day_high")
    ]
    alt_row = targets[
        (targets["event_id"].astype(str) == target_event)
        & (targets["target_name"].astype(str) == "prev_week_high")
    ]
    if len(target_row) != 1 or len(alt_row) != 1:
        raise ValueError("July 31 primary/alternative target audit rows missing or duplicated")
    target = target_row.iloc[0].to_dict()
    alt_target = alt_row.iloc[0].to_dict()
    htf_row = next((x for x in htf.get("rows", []) if str(x.get("trading_date")) == "2026-07-31"), None)
    if htf_row is None:
        raise ValueError("July 31 HTF context coverage row missing")

    july_primary = candidates.loc[candidates.event_id.astype(str) == target_event]
    july_later = candidates.loc[
        candidates.event_id.astype(str) == "2026-07-31|ny_am_0930_1100|prev_week_low|1m|995"
    ]
    if len(july_primary) != 1 or len(july_later) != 1:
        raise ValueError("July 31 primary/deferred candidate pair missing or duplicated")
    jp, jl = july_primary.iloc[0].to_dict(), july_later.iloc[0].to_dict()
    if _key(jp, "sweep_available_at") != _key(jl, "sweep_available_at"):
        raise ValueError("July 31 1m candidate does not share the same sweep/reclaim key")
    if _stamp(jl["ifvg_available_at"]) <= _stamp(jp["ifvg_available_at"]):
        raise ValueError("July 31 1m candidate must remain later than the 5m priority IFVG")
    if not any(x["candidate_event_id"] == str(jl["event_id"]) for x in deferred):
        raise ValueError("July 31 1m candidate was not registered as deferred")

    summary = {
        "status": "priority_order_consistent_deferred_candidates_registered" if not conflicts and not ties else "needs_priority_order_review",
        "broader_candidate_rows": int(len(candidates)),
        "priority_index_rows": int(len(priority)),
        "priority_unique_sweep_groups": int(len(priority_groups)),
        "manual_packet_unique_events": int(len(packet)),
        "manual_packet_priority_variants": int(len(packet_variants)),
        "deferred_same_sweep_candidates": int(len(deferred)),
        "earlier_unselected_candidates": int(len(conflicts)),
        "same_time_unselected_candidates": int(len(ties)),
        "unselected_same_sweep_candidates": int(len(deferred) + len(conflicts) + len(ties)),
        "packet_primary_mismatches_vs_broader_earliest": int(sum(not x["packet_primary_matches_earliest_broader_candidate"] for x in group_records)),
        "manual_packet_variants_needed_for_full_same_sweep_coverage": int(len(packet_variants) + len(deferred) + len(conflicts) + len(ties)),
        "manual_decision_fields_filled": 0,
        "trade_signals": 0,
        "backtest_trades": 0,
        "live_trading_authorized": False,
    }

    return {
        "summary": summary,
        "groups": group_records,
        "deferred_candidates": deferred,
        "earlier_unselected_candidates": conflicts,
        "same_time_unselected_candidates": ties,
        "july_31_primary_target_proxy": {
            "target_name": str(target["target_name"]),
            "target_price": float(target["target_price"]),
            "touched_before_ifvg": str(target["target_touched_before_ifvg"]).lower() == "true",
            "minutes_before_ifvg": int(target["target_touched_minutes_before_ifvg"]),
            "first_touch_available_at_et": str(target["first_target_touch_available_at"]),
            "alternative_prev_week_high": float(alt_target["target_price"]),
            "alternative_distance_points": float(alt_target["distance_points"]),
        },
        "july_31_htf_coverage": {
            "weekly_bars": int(htf_row["weekly_bar_count"]),
            "daily_bars": int(htf_row["daily_bar_count"]),
            "four_hour_bars": int(htf_row["four_hour_bar_count"]),
            "one_hour_bars": int(htf_row["one_hour_bar_count"]),
            "fifteen_minute_bars": int(htf_row["fifteen_minute_bar_count"]),
            "all_selected_bars_pre_event": bool(htf_row["all_selected_bars_pre_event"]),
        },
        "visual_review": {
            "primary_chart_path": _chart_rel(str(jp["event_id"])),
            "primary_chart_sha256": _sha(root / _chart_rel(str(jp["event_id"]))),
            "primary_chart_manually_inspected": True,
            "deferred_chart_path": _chart_rel(str(jl["event_id"])),
            "deferred_chart_sha256": _sha(root / _chart_rel(str(jl["event_id"]))),
            "deferred_chart_manually_inspected": False,
            "note": "Generated local MNQ review charts; not an original Fede source-video chart.",
        },
    }


def write_outputs(report: dict) -> None:
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    s = report["summary"]
    all_unselected = (
        report["earlier_unselected_candidates"]
        + report["same_time_unselected_candidates"]
        + report["deferred_candidates"]
    )
    all_unselected = sorted(all_unselected, key=lambda x: (x["primary_event_id"], x["candidate_ifvg_available_at_et"]))
    lines = [
        "# Fede B-2026 - cobertura de variantes del mismo barrido",
        "",
        "Fecha: 2026-12-05",
        "",
        "## Resultado de reconciliación",
        "",
        f"- Inventario visual amplio: {s['broader_candidate_rows']} candidatos.",
        f"- Índice prioritario: {s['priority_index_rows']} filas en {s['priority_unique_sweep_groups']} barridos únicos.",
        f"- Paquete manual actual: {s['manual_packet_unique_events']} eventos únicos y {s['manual_packet_priority_variants']} variantes.",
        f"- Variantes adicionales del mismo barrido fuera del índice: {s['unselected_same_sweep_candidates']}.",
        f"- Variantes anteriores al representante prioritario: {s['earlier_unselected_candidates']}.",
        f"- Variantes disponibles al mismo instante: {s['same_time_unselected_candidates']}.",
        f"- Variantes posteriores: {s['deferred_same_sweep_candidates']}.",
        f"- Grupos donde el representante del paquete no es el candidato más temprano del inventario amplio: {s['packet_primary_mismatches_vs_broader_earliest']}.",
        "",
        "Estado: requiere reconciliar la prioridad cronológica antes de adjudicar los seis eventos. El índice de siete filas es una selección prioritaria, no el inventario completo de IFVG del mismo barrido.",
        "",
        "## Variantes no incluidas en el paquete prioritario",
        "",
        "| Relación | Representante actual | IFVG | Variante no incluida | IFVG | Diferencia | FVG geométricos / sin tocar | Prioridad de investigación |",
        "|---|---|---|---|---|---:|---:|---|",
    ]
    for x in all_unselected:
        delta = x["minutes_after_primary"]
        relation = "anterior" if delta < 0 else ("mismo instante" if delta == 0 else "posterior")
        lines.append(
            f"| {relation} | {x['primary_event_id']} | {x['primary_ifvg_available_at_et'][11:16]} | "
            f"{x['candidate_event_id']} | {x['candidate_ifvg_available_at_et'][11:16]} | "
            f"{delta:+.0f} min | {x['candidate_fvg_path_count_geometric']} / "
            f"{x['candidate_fvg_path_count_untouched']} | {x['candidate_visual_review_priority']} |"
        )
    lines += [
        "",
        "## Lectura de los tres grupos afectados",
        "",
        "### 31 de julio - PWL 28,212.50",
        "",
        "El IFVG de 5m 197 está disponible a las 10:30 ET. El candidato 1m 995 aparece a las 10:36 ET, seis minutos después. Ambos comparten fecha, nivel y reclaim 10:21; el 1m es posterior, no un segundo barrido. El 5m tiene siete FVG geométricos en el recorrido al proxy y uno sin tocar; el 1m posterior tiene 25 y cero sin tocar. Esta es una diferencia de prioridad de investigación, no un filtro oficial de Fede.",
        "",
        "El 5m presenta zona IFVG 28,192.25-28,240.50 y cierre 28,250.75. El 1m posterior presenta 28,259.00-28,264.25 y cierre 28,280.75. El gráfico 5m con paneles HTF fue inspeccionado manualmente; el gráfico 1m está localizado, pero aún no se ha adjudicado visualmente.",
        "",
        "La lectura del gráfico local 5m muestra seis velas semanales, doce diarias, doce de 4H, doce de 1H y doce de 15m, completas y causales al IFVG. La semana previa aparece con dirección -1; el día previo con dirección +1 y posición de cierre 0.9365. Las últimas velas completas de 4H y 1H son bajistas; la vela 15m que termina a las 10:30 ET es alcista. El contexto es mixto; no se asigna Daily Bias ni HTF clarity.",
        "",
        "El candidato de POI 5m 28,108.00-28,109.00, formado el 30-jul a las 13:00 ET, se contacta el 31-jul a las 10:11 y presenta salida direccional a las 10:12, antes del reclaim 10:21. Sigue siendo una hipótesis para revisión, no un POI confirmado por Fede.",
        "",
        f"El proxy PDH 28,410.00 ya había sido alcanzado a las {report['july_31_primary_target_proxy']['first_touch_available_at_et'][11:16]} ET del 30-jul, {report['july_31_primary_target_proxy']['minutes_before_ifvg']} minutos antes del IFVG. El PWH alternativo {report['july_31_primary_target_proxy']['alternative_prev_week_high']:.2f} queda a {report['july_31_primary_target_proxy']['alternative_distance_points']:.2f} puntos. No se confirma ningún objetivo.",
        "",
        "### 7 de agosto - PDH 29,686.25",
        "",
        "El IFVG 5m 191 y el IFVG 15m 63 están disponibles ambos a las 10:00 ET sobre el mismo reclaim de las 09:58. El 15m es una variante de igual instante que no está en el índice prioritario; debe compararse visualmente, no contarse como otro barrido. El candidato 1m 964 aparece a las 10:05 ET y queda después de ambos. Los tres comparten el mismo evento de liquidez; no se promueven tres operaciones.",
        "",
        "### 25 de septiembre - PDH 30,827.50",
        "",
        "El candidato 1m 930 está disponible a las 09:31 ET, 34 minutos antes del representante 5m 192 disponible a las 10:05 ET. El 15m 64 llega a las 10:15 ET. Por tanto, el 5m que hoy figura como representante prioritario no es el IFVG más temprano del inventario amplio. El candidato 1m tiene 92 FVG geométricos en el recorrido y tres sin tocar; no debe omitirse por una etiqueta de prioridad geométrica.",
        "",
        "La penetración de este nivel se registró a las 01:32 ET, fuera de las ventanas, y el reclaim a las 09:30 ET (478 minutos después). El caso sigue marcado para revisión manual; no se descarta automáticamente ni se declara válido. Si el reclaim se acepta, el 1m 09:31 debe revisarse antes que el 5m 10:05.",
        "",
        "## Corrección de cobertura necesaria",
        "",
        f"El paquete actual contiene {s['manual_packet_priority_variants']} variantes prioritarias. El inventario amplio contiene {s['manual_packet_variants_needed_for_full_same_sweep_coverage']} candidatos dentro de los mismos seis grupos: deben incorporarse las cuatro variantes omitidas antes de cerrar la adjudicación. Para el candidato 1m del 25-sep también debe reconstruirse el snapshot HTF causal al corte de las 09:31 ET; no se debe reutilizar el snapshot de las 10:05.",
        "",
        "La ordenación del código se corrigió para usar disponibilidad IFVG y solo después la temporalidad como desempate. Esto evita elegir un IFVG posterior únicamente porque su timeframe es menor.",
        "",
        "## Integridad y límites",
        "",
        f"- Gráfico 5m principal del 31-jul: {report['visual_review']['primary_chart_path']} (SHA-256 {report['visual_review']['primary_chart_sha256']}).",
        "- Los cuatro gráficos de variantes omitidas están registrados con ruta y SHA-256 en el JSON; su inspección visual está pendiente.",
        "- Los gráficos son reconstrucciones locales de MNQ, no gráficos originales del video de Fede.",
        "- Los 35 campos manuales siguen vacíos.",
        "- Señales: 0; operaciones de backtest: 0; trading real: deshabilitado.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    result = build_report()
    write_outputs(result)
    print(json.dumps(result["summary"], ensure_ascii=False))
    for row in result["deferred_candidates"]:
        print(row["primary_event_id"], "->", row["candidate_event_id"], row["minutes_after_primary"], "min")
