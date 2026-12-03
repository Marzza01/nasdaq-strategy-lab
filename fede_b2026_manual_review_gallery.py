"""Build a grouped six-event Fede manual-review gallery from verified local charts.

This is a presentation/integrity layer only. It never adjudicates strategy rules,
creates signals, runs a backtest, or authorizes live trading.
"""
from __future__ import annotations

import html
import json
import os
from pathlib import Path
from typing import Any

import pandas as pd

from fede_b2026_manual_adjudication_packet import MANUAL_DECISION_FIELDS

ROOT = Path(__file__).resolve().parent
PACKET = ROOT / "reports" / "fede_b2026_manual_adjudication_packet_6_unique_2026-11-30.csv"
CHART_INDEX = ROOT / "reports" / "fede_b2026_priority_chart_index_v2.csv"
OUTPUT_DIR = ROOT / "reports" / "fede_b2026_manual_review_6_unique"
OUTPUT_HTML = OUTPUT_DIR / "index.html"
OUTPUT_JSON = ROOT / "reports" / "fede_b2026_manual_review_6_unique_audit.json"


def _text(value: Any) -> str:
    if pd.isna(value):
        return ""
    return str(value)


def build_gallery(packet: pd.DataFrame, charts: pd.DataFrame, root: Path, output_dir: Path) -> dict[str, Any]:
    required_packet = {
        "event_id", "source_event_ids", "trading_date", "chronology_class",
        "penetration_available_at_et", "reclaim_available_at_et",
        "level_name", "level_price", "candidate_target_name_proxy",
        "candidate_target_price_proxy", "alternative_ifvg_timeframes_minutes",
        "event_time_context_status", *MANUAL_DECISION_FIELDS,
    }
    required_charts = {"event_id", "status", "chart_path", "decision_chart_path",
                       "decision_bar_count", "ifvg_timeframe_minutes", "manual_review_required"}
    missing_packet = required_packet - set(packet.columns)
    missing_charts = required_charts - set(charts.columns)
    if missing_packet:
        raise ValueError(f"packet missing fields: {sorted(missing_packet)}")
    if missing_charts:
        raise ValueError(f"chart index missing fields: {sorted(missing_charts)}")
    if packet.empty or charts.empty:
        raise ValueError("packet and chart index must both be non-empty")
    if packet["event_id"].astype(str).duplicated().any():
        raise ValueError("packet must contain unique primary event IDs")

    populated = int(packet[MANUAL_DECISION_FIELDS].fillna("").astype(str).apply(
        lambda col: col.str.strip().ne("")
    ).sum().sum())
    if populated:
        raise ValueError(f"manual decision fields must remain blank; found {populated} populated fields")

    event_to_primary: dict[str, dict[str, Any]] = {}
    expected_source_ids: set[str] = set()
    for row in packet.to_dict(orient="records"):
        ids = [item for item in _text(row["source_event_ids"]).split(";") if item]
        if not ids or str(row["event_id"]) not in ids:
            raise ValueError(f"source_event_ids must include primary event {row['event_id']}")
        if expected_source_ids.intersection(ids):
            raise ValueError(f"source event ID appears in more than one packet group: {row['event_id']}")
        expected_source_ids.update(ids)
        event_to_primary[str(row["event_id"])] = row

    chart_ids = charts["event_id"].astype(str).tolist()
    if len(chart_ids) != len(set(chart_ids)):
        raise ValueError("chart index contains duplicate event IDs")
    if set(chart_ids) != expected_source_ids:
        raise ValueError(
            f"chart index/source event mismatch; missing={sorted(expected_source_ids-set(chart_ids))}, "
            f"unexpected={sorted(set(chart_ids)-expected_source_ids)}"
        )

    grouped: dict[str, list[dict[str, Any]]] = {key: [] for key in event_to_primary}
    for chart in charts.to_dict(orient="records"):
        if str(chart["status"]) != "created" or str(chart["manual_review_required"]).lower() not in {"true", "1"}:
            raise ValueError(f"chart is not marked created/manual-review-required: {chart['event_id']}")
        chart_path = (root / str(chart["chart_path"])).resolve()
        if not chart_path.is_file():
            raise FileNotFoundError(f"chart missing for {chart['event_id']}: {chart_path}")
        decision_path = (root / chart["decision_chart_path"]).resolve()
        if decision_path == chart_path or not decision_path.is_file():
            raise ValueError(f"missing separate decision chart for {chart['event_id']}")
        owner = next(
            (primary for primary, row in event_to_primary.items()
             if str(chart["event_id"]) in [x for x in _text(row["source_event_ids"]).split(";") if x]),
            None,
        )
        if owner is None:
            raise ValueError(f"chart has no owning manual-review event: {chart['event_id']}")
        grouped[owner].append({
            **chart,
            "absolute_path": chart_path,
            "relative_path": os.path.relpath(chart_path, output_dir.resolve()).replace("\\", "/"),
            "decision_path": os.path.relpath(decision_path, output_dir.resolve()).replace("\\", "/"),
        })

    cards: list[str] = []
    for row in packet.sort_values(["review_rank", "trading_date"]).to_dict(orient="records"):
        primary = str(row["event_id"])
        chart_cards = []
        for chart in sorted(grouped[primary], key=lambda item: item["event_id"] != primary):
            chart_id = html.escape(str(chart["event_id"]))
            rel = html.escape(str(chart["relative_path"]), quote=True)
            tf = int(chart["ifvg_timeframe_minutes"])
            decision = html.escape(chart["decision_path"], quote=True)
            preview = f'<img src="{decision}" alt="Velas cerradas al IFVG">' if chart["event_id"] == primary else ""
            chart_cards.append(
                f'<section class="chart"><h4>Gráfico {tf}m · {chart_id}</h4>'
                f'<a href="{decision}" target="_blank" rel="noopener">Ver {int(chart["decision_bar_count"])} velas cerradas hasta este IFVG</a>'
                f'{preview}<p><a href="{rel}" target="_blank" rel="noopener">Vista retrospectiva con precios posteriores</a></p></section>'
            )
        cards.append(
            '<article class="event">'
            f'<h2>{html.escape(primary)}</h2>'
            f'<p><b>Fecha:</b> {html.escape(_text(row["trading_date"]))} · '
            f'<b>Prioridad:</b> {html.escape(_text(row.get("review_rank", "")))}</p>'
            f'<p><b>Secuencia:</b> {html.escape(_text(row["chronology_class"]))} · '
            f'<b>Penetración:</b> {html.escape(_text(row["penetration_available_at_et"]))} · '
            f'<b>Recuperación:</b> {html.escape(_text(row["reclaim_available_at_et"]))}</p>'
            f'<p><b>Nivel barrido:</b> {html.escape(_text(row["level_name"]))} '
            f'@ {html.escape(_text(row["level_price"]))} · '
            f'<b>Objetivo candidato (proxy, no validado):</b> '
            f'{html.escape(_text(row["candidate_target_name_proxy"]))} '
            f'@ {html.escape(_text(row["candidate_target_price_proxy"]))}</p>'
            f'<p><b>Temporalidades candidatas:</b> {html.escape(_text(row["alternative_ifvg_timeframes_minutes"]))}m · '
            f'<b>Contexto:</b> {html.escape(_text(row["event_time_context_status"]))}</p>'
            f'<p class="warning">No completar por inferencia: Daily Bias, POI, IFVG, objetivo real, entrada, stop, BE y TP requieren evidencia y adjudicación manual.</p>'
            f'<div class="charts">{"".join(chart_cards)}</div>'
            '</article>'
        )

    document = (
        '<!doctype html><html lang="es"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Fede B-2026 · 6 eventos únicos</title>'
        '<style>body{font:15px/1.5 Arial,sans-serif;margin:24px;background:#f4f6f9;color:#172033}'
        'main{max-width:1500px;margin:auto}.event{background:#fff;border:1px solid #d9e0ea;'
        'border-radius:10px;padding:20px;margin:22px 0}.charts{display:grid;grid-template-columns:1fr;gap:18px}'
        '.chart{border:1px solid #e2e7ef;border-radius:8px;padding:12px;min-width:0}'
        '.chart img{display:block;width:100%;height:auto;margin-top:10px}.warning{background:#fff6df;'
        'padding:10px;border-left:4px solid #c58a16}.muted{color:#536176}'
        '@media(min-width:1000px){.charts{grid-template-columns:repeat(2,minmax(0,1fr))}}</style></head><body><main>'
        '<h1>Fede B-2026 · revisión manual deduplicada</h1>'
        '<p class="muted">La vista inicial termina al cierre del IFVG primario. Registra su evaluación antes de abrir '
        'una variante posterior o un gráfico retrospectivo. El 25 de septiembre reúne dos temporalidades del mismo barrido.</p>'
        + "".join(cards)
        + '<footer><p>Señales: 0 · adjudicaciones automáticas: 0 · backtest/P&amp;L generado: no · trading real: deshabilitado.</p></footer>'
        '</main></body></html>'
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "index.html").write_text(document, encoding="utf-8")
    audit = {
        "status": "grouped_visual_review_gallery_created_not_adjudicated",
        "unique_manual_review_events": int(len(packet)),
        "source_event_ids": int(len(expected_source_ids)),
        "chart_files_verified": int(len(charts)),
        "manual_decision_fields": int(len(MANUAL_DECISION_FIELDS) * len(packet)),
        "manual_decision_fields_populated": populated,
        "all_chart_files_exist": True,
        "trade_signals": 0,
        "backtest_trades": 0,
        "live_trading_authorized": False,
        "output": str((output_dir / "index.html").relative_to(root)),
    }
    return audit


def main() -> None:
    packet = pd.read_csv(PACKET, keep_default_na=False)
    charts = pd.read_csv(CHART_INDEX, keep_default_na=False)
    audit = build_gallery(packet, charts, ROOT, OUTPUT_DIR)
    OUTPUT_JSON.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(audit, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
