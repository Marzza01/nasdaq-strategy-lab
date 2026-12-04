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
from fede_b2026_structure_poi_adjudication_packet import (
    write_report as write_structure_poi_report,
    PROTECTED_REVIEW_FIELDS,
)
from fede_b2026_ob_breaker_lifecycle_audit import write_report as write_ob_breaker_report
from fede_b2026_range_nesting_review import (
    build_nesting as build_range_nesting,
    build_external_internal_review,
    write_report as write_range_nesting_report,
)
from fede_b2026_daily_fvg_inventory import write_report as write_daily_fvg_report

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



STRUCTURE_ASSETS = {
    "pivots": Path("reports/fede_b2026_structure_pivot_candidates_2026-12-03.csv"),
    "ranges": Path("reports/fede_b2026_structure_range_candidates_2026-12-03.csv"),
    "poi": Path("reports/fede_b2026_fvg_poi_candidates_2026-12-03.csv"),
    "summary": Path("reports/fede_b2026_structure_poi_case_summary_2026-12-03.csv"),
}


def load_structure_poi_assets(root: Path, packet: pd.DataFrame) -> dict[str, Any]:
    """Load causal candidate inventories for the six unique primary events."""
    data = {key: pd.read_csv(root / path, keep_default_na=False) for key, path in STRUCTURE_ASSETS.items()}
    summary_json=json.loads((root/"reports/fede_b2026_structure_poi_adjudication_2026-12-03.json").read_text(encoding="utf-8"))
    expected = set(packet.event_id.astype(str))
    if set(data["summary"].event_id.astype(str)) != expected:
        raise ValueError("structure/POI case summary does not match six-event packet")
    for key in ("pivots", "ranges", "poi"):
        frame = data[key]
        if "is_primary_variant" not in frame or "event_id" not in frame:
            raise ValueError(f"{key} evidence missing primary/event identity")
        frame = frame.loc[frame.is_primary_variant.astype(str).str.lower().isin({"true","1"})].copy()
        if not expected.issubset(set(frame.event_id.astype(str))):
            missing = sorted(expected-set(frame.event_id.astype(str)))
            if key != "poi":
                raise ValueError(f"{key} evidence missing primary events: {missing}")
        data[key] = frame
    for key, columns in {
        "pivots":["selected_external_swing","selected_protected_swing","manual_structure_label"],
        "ranges":["selected_external_range","selected_protected_swing","manual_structure_label"],
        "poi":["manual_poi_adjudication"],
    }.items():
        for column in columns:
            if column in data[key] and data[key][column].fillna("").astype(str).str.strip().ne("").any():
                raise ValueError(f"{key} contains a selection in {column}")
    data["poi_candidates"] = data["poi"].loc[
        data["poi"].conservative_fvg_poi_evidence_candidate.astype(str).str.lower().isin({"true","1"})
    ].copy()
    external_internal_path=root/"reports/fede_b2026_external_internal_review_2026-12-03.csv"
    if not external_internal_path.is_file():
        raise FileNotFoundError("external/internal manual worksheet missing; regenerate the range-nesting review")
    external_internal=pd.read_csv(external_internal_path,keep_default_na=False)
    if len(external_internal)!=6 or set(external_internal.event_id.astype(str))!=expected:
        raise ValueError("external/internal worksheet does not match six primary events")
    external_fields=["manual_analysis_timeframe","manual_selected_external_swing_ref","manual_selected_internal_liquidity_ref","manual_structure_break_ref","source_frame_reference","source_audio_timestamp","reviewer_rationale"]
    if external_internal[external_fields].astype(str).apply(lambda col: col.str.strip().ne("")).any().any():
        raise ValueError("external/internal worksheet must remain blank pending original source review")
    if not external_internal.review_status.eq("pending").all():
        raise ValueError("external/internal worksheet rows must remain pending")
    data["external_internal_review"]=external_internal
    protected_path=root/"reports/fede_b2026_protected_swing_review_2026-12-03.csv"
    if not protected_path.is_file():
        raise FileNotFoundError("protected-swing manual worksheet missing; regenerate the structure/POI packet")
    protected=pd.read_csv(protected_path,keep_default_na=False)
    if len(protected)!=6 or set(protected.event_id.astype(str))!=expected:
        raise ValueError("protected-swing worksheet does not match six primary events")
    protected_fields=list(PROTECTED_REVIEW_FIELDS)+["source_frame_reference","source_audio_timestamp","reviewer_rationale"]
    if protected[protected_fields].astype(str).apply(lambda col: col.str.strip().ne("")).any().any():
        raise ValueError("protected-swing worksheet must remain blank pending original source review")
    if not protected.review_status.eq("pending").all():
        raise ValueError("protected-swing worksheet rows must remain pending")
    data["protected_swing_review"]=protected
    nesting, nesting_summary = build_range_nesting()
    _, external_internal_summary = build_external_internal_review()
    nesting_summary["external_internal_review_worksheet"] = external_internal_summary
    if len(nesting) != len(data["ranges"]):
        raise ValueError("range nesting inventory does not match primary candidate ranges")
    merge_keys=["event_id","timeframe_label","pivot_width","low_pivot_et","high_pivot_et"]
    nesting_fields=[
        "higher_tf_container_count","higher_tf_containing_timeframes",
        "lower_tf_contained_candidate_count","lower_tf_contained_timeframes","nesting_observation"
    ]
    data["ranges"]=data["ranges"].merge(
        nesting[merge_keys+nesting_fields],on=merge_keys,how="left",validate="one_to_one"
    )
    if data["ranges"][nesting_fields].isna().any().any():
        raise ValueError("one or more range candidates lack nesting evidence")
    data["range_nesting"]=nesting
    data["range_nesting_summary"]=nesting_summary
    if (len(data["pivots"])!=summary_json["primary_pivot_candidate_rows"] or
        len(data["ranges"])!=summary_json["primary_range_candidate_pairs"] or
        len(data["poi_candidates"])!=summary_json["conservative_fvg_poi_evidence_candidates"]):
        raise ValueError("structure/POI CSVs are stale; regenerate the adjudication packet first")
    return data


def _external_internal_worksheet_html(event_id: str, assets: dict[str, Any]) -> str:
    frame=assets["external_internal_review"]
    rows=frame.loc[frame.event_id.astype(str).eq(event_id)]
    if len(rows)!=1:
        raise ValueError(f"{event_id}: external/internal worksheet row missing or duplicated")
    row=rows.iloc[0]
    if row["review_status"]!="pending":
        raise ValueError(f"{event_id}: external/internal worksheet is not pending")
    return (
        '<section class="structure-evidence">'
        '<h3>Liquidez externa/interna: adjudicaci?n por temporalidad</h3>'
        '<p>El registro incluye candidatos Daily/Weekly y conteos de rangos 4H/1H/15m. '
        'La fuente define Daily external como swing diario relevante y Daily internal como FVG diario; '
        'el ejemplo Day 22 aplica external/internal a un rango 4H. Se gener? un inventario separado de 88 FVG diarios (MNQ/NQ/ES) y 242 contextos previos a los seis eventos. '
        'El historial comienza el 2026-05-26 y est? truncado antes de esa fecha; ning?n candidato est? seleccionado. Los siete campos manuales siguen vac?os.</p>'
        '<p><a href="../fede_b2026_external_internal_review_2026-12-03.csv" target="_blank" rel="noopener">'
        'Abrir hoja CSV de liquidez externa/interna para los seis eventos</a> ? '
        '<a href="../fede_b2026_daily_fvg_candidates_2026-12-03.csv" target="_blank" rel="noopener">'
        'Ver candidatos Daily FVG</a> ? '
        '<a href="../fede_b2026_daily_fvg_event_context_2026-12-03.csv" target="_blank" rel="noopener">'
        'Ver FVG disponibles por evento</a> ? '
        '<a href="../../FEDE_B2026_STRUCTURE_SEMANTIC_REVIEW_2026-12-03.md" target="_blank" rel="noopener">'
        'Ver reconciliaci?n de fuentes y temporalidades</a></p>'
        '</section>'
    )


def _protected_swing_worksheet_html(event_id: str, assets: dict[str, Any]) -> str:
    frame=assets["protected_swing_review"]
    rows=frame.loc[frame.event_id.astype(str).eq(event_id)]
    if len(rows)!=1:
        raise ValueError(f"{event_id}: protected-swing worksheet row missing or duplicated")
    row=rows.iloc[0]
    if row["review_status"]!="pending":
        raise ValueError(f"{event_id}: protected-swing worksheet is not pending")
    return (
        '<section class="structure-evidence">'
        '<h3>Protected High / Protected Low: hoja de adjudicacion manual</h3>'
        '<p>Ocho campos de revision por evento, mas referencia de grafico/audio y justificacion. '
        'Todos permanecen vacios hasta revisar la fuente original; no se selecciona ningun swing.</p>'
        '<p><a href="../fede_b2026_protected_swing_review_2026-12-03.csv" target="_blank" rel="noopener">'
        'Abrir hoja CSV de Protected High/Low para los seis eventos</a></p>'
        '</section>'
    )


def _structure_poi_html(event_id: str, assets: dict[str, Any]) -> str:
    summary_rows = assets["summary"].loc[assets["summary"].event_id.astype(str).eq(event_id)]
    if len(summary_rows) != 1:
        raise ValueError(f"{event_id}: expected one structure/POI summary row")
    summary = summary_rows.iloc[0]
    pivots = assets["pivots"].loc[assets["pivots"].event_id.astype(str).eq(event_id)]
    ranges = assets["ranges"].loc[assets["ranges"].event_id.astype(str).eq(event_id)]
    pois = assets["poi_candidates"].loc[assets["poi_candidates"].event_id.astype(str).eq(event_id)]

    def latest(snapshot: str, side: str, tf: str, width: int) -> str:
        q = pivots.loc[
            pivots.snapshot.eq(snapshot) & pivots.side.eq(side) &
            pivots.timeframe_label.eq(tf) & pivots.pivot_width.astype(int).eq(width)
        ].sort_values("ordinal_from_oldest", key=lambda col: col.astype(int))
        if q.empty:return "?"
        item=q.iloc[-1]
        stamp=pd.Timestamp(item.pivot_et).strftime("%m-%d %H:%M")
        return f'{float(item.price):,.2f} @ {stamp}'

    pivot_rows=[]
    for tf in ("1w","1d","4h","1h","15m"):
        for width in (1,2):
            pivot_rows.append(
                "<tr>"+f"<td>{tf}</td><td>{width}</td>"
                f"<td>{html.escape(latest('pre_penetration','low',tf,width))}</td>"
                f"<td>{html.escape(latest('pre_penetration','high',tf,width))}</td>"
                f"<td>{html.escape(latest('at_decision','low',tf,width))}</td>"
                f"<td>{html.escape(latest('at_decision','high',tf,width))}</td></tr>"
            )
    counts=ranges.groupby("timeframe_label").size().to_dict()
    range_counts=" | ".join(f"{tf}: {int(counts.get(tf,0))}" for tf in ("1w","1d","4h","1h","15m"))
    range_rows=[]
    for item in ranges.itertuples():
        range_rows.append(
            "<tr>"+f"<td>{html.escape(str(item.timeframe_label))}</td><td>{int(item.pivot_width)}</td>"
            f"<td>{float(item.low_price):,.2f}<br><small>{html.escape(pd.Timestamp(item.low_pivot_et).strftime('%m-%d %H:%M'))}</small></td>"
            f"<td>{float(item.high_price):,.2f}<br><small>{html.escape(pd.Timestamp(item.high_pivot_et).strftime('%m-%d %H:%M'))}</small></td>"
            f"<td>{float(item.range_height_points):,.2f}</td><td>{html.escape(str(item.decision_close_location))}</td>"
            f"<td>{html.escape(str(item.pre_last_close_location))} / {html.escape(str(item.post_last_close_location))}</td>"
            f"<td>{int(item.higher_tf_container_count)} ({html.escape(str(item.higher_tf_containing_timeframes) or '?')})</td>"
            f"<td>{int(item.lower_tf_contained_candidate_count)} ({html.escape(str(item.lower_tf_contained_timeframes) or '?')})</td></tr>"
        )
    if pois.empty:
        poi_html=('<p class="poi-none">No hay candidato en el filtro conservador FVG-only. '
                  'Esto no prueba ausencia de POI: OB, breaker y otras zonas no estan cubiertos.</p>')
    else:
        poi_rows=[]
        for item in pois.itertuples():
            poi_rows.append(
                "<tr>"+f"<td>{int(item.poi_tf)}m</td>"
                f"<td>{float(item.lower):,.2f}-{float(item.upper):,.2f}</td>"
                f"<td>{html.escape(str(item.formed_et))}</td>"
                f"<td>{html.escape(str(item.first_contact_available_et))}</td>"
                f"<td>{html.escape(str(item.first_later_directional_exit_close_et))}</td>"
                f"<td>{int(item.prior_touch_minutes)}</td></tr>"
            )
        poi_html=('<div class="table-wrap"><table class="structure-table"><thead><tr>'
            '<th>TF</th><th>Zona</th><th>Formacion ET</th><th>Contacto ET</th>'
            '<th>Salida ET</th><th>Toques previos (min)</th></tr></thead><tbody>'
            +"".join(poi_rows)+"</tbody></table></div>")
    links=('<p class="asset-links">'
        '<a href="../fede_b2026_structure_pivot_candidates_2026-12-03.csv">CSV pivotes</a> ? '
        '<a href="../fede_b2026_structure_range_candidates_2026-12-03.csv">CSV rangos</a> ? '
        '<a href="../fede_b2026_fvg_poi_candidates_2026-12-03.csv">CSV POI</a> | '
        '<a href="../fede_b2026_range_nesting_candidates_2026-12-03.csv">CSV jerarquia de rangos</a></p>')
    return (
        '<section class="structure-evidence"><h3>Evidencia causal de estructura y POI (sin adjudicacion)</h3>'
        f'<p><b>Velas semanales previas:</b> {int(summary.weekly_bar_count)} ? '
        f'<b>Estado semanal:</b> {html.escape(str(summary.weekly_context_status))} ? '
        f'<b>Pares de rango candidatos:</b> {int(summary.candidate_structure_range_pairs)} ? '
        f'<b>FVG-POI conservadores:</b> {int(summary.conservative_fvg_poi_evidence_candidates)}</p>'
        f'<p><b>Pares por temporalidad:</b> {html.escape(range_counts)}</p>'
        f'<p><b>Contencion entre TF:</b> {assets["range_nesting_summary"]["candidate_ranges_contained_by_any_higher_tf_candidate"]}/'
        f'{assets["range_nesting_summary"]["primary_candidate_ranges"]} rangos contenidos por candidato superior; '
        f'{assets["range_nesting_summary"]["candidate_ranges_containing_any_lower_tf_candidate"]} contienen candidatos inferiores; '
        f'{assets["range_nesting_summary"]["candidate_ranges_with_both_relations"]} tienen ambas relaciones.</p>'
        '<p class="structure-note">Contencion geometrica no equivale a estructura externa/interna segun Fede.</p>'
        '<p class="structure-note">Pivotes confirmados antes de la penetracion y al cierre IFVG. '
        'Anchos 1/2 son sensibilidades de inventario, no reglas de Fede. No se selecciona rango externo, '
        'BOS/MSS ni swing protegido.</p>'
        '<details><summary>Ver pivotes candidatos mas recientes</summary>'
        '<div class="table-wrap"><table class="structure-table"><thead><tr>'
        '<th>TF</th><th>Width</th><th>Pre: low</th><th>Pre: high</th><th>IFVG: low</th><th>IFVG: high</th>'
        '</tr></thead><tbody>'+"".join(pivot_rows)+"</tbody></table></div></details>"
        '<details><summary>Ver todos los pares de rango candidatos (sin seleccionar)</summary>'
        '<div class="table-wrap"><table class="structure-table"><thead><tr>'
        '<th>TF</th><th>Width</th><th>Low</th><th>High</th><th>Rango (pt)</th><th>Cierre IFVG</th><th>Ultimo cierre pre/post</th>'
        '<th>TF superiores que contienen</th><th>Candidatos TF inferiores contenidos</th>'
        '</tr></thead><tbody>'+"".join(range_rows)+"</tbody></table></div></details>"
        '<details open><summary>Candidatos FVG-POI conservadores (no adjudicados)</summary>'
        +poi_html+'</details>'+links+
        '<p class="structure-note">Un candidato FVG-POI es evidencia para inspeccion, no un POI valido por regla. '
        'La ausencia en este filtro no descarta OB, breaker u otra zona.</p></section>'
    )





def load_daily_bias_context(root: Path, packet: pd.DataFrame) -> dict[str, Any]:
    path = root / "reports/fede_daily_bias_priority_review_2026-12-03.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    expected = set(packet.event_id.astype(str))
    if len(rows) != 6 or {str(row["event_id"]) for row in rows} != expected:
        raise ValueError("Daily Bias context does not match six primary events")
    result = {}
    for row in rows:
        if row["prewindow_context_status"] != "complete":
            raise ValueError(f'{row["event_id"]}: incomplete prewindow context')
        if any(str(value).strip() for value in row["manual_annotations"].values()):
            raise ValueError(f'{row["event_id"]}: manual Daily Bias annotation unexpectedly populated')
        if row["gate"]["eligible_for_trade_signal"] or row["gate"]["backtest_eligible"]:
            raise ValueError(f'{row["event_id"]}: Daily Bias context must remain review-only')
        decision = pd.Timestamp(row["decision_at"])
        for tf in ("15", "60", "240"):
            context = row["timeframes"][tf]
            if pd.Timestamp(context["decision_end"]) > decision:
                raise ValueError(f'{row["event_id"]}: future {tf}m context')
        result[str(row["event_id"])] = row
    return result


def load_smt_context(root: Path, packet: pd.DataFrame) -> dict[str, Any]:
    path = root / "reports/fede_smt_event_context_review_2026-12-03.json"
    source = json.loads(path.read_text(encoding="utf-8"))
    expected = set(packet.event_id.astype(str))
    rows = [row for row in source["rows"] if str(row["event_id"]) in expected]
    if len(rows) != 54 or {str(row["event_id"]) for row in rows} != expected:
        raise ValueError("SMT candidate context does not match six primary events")
    if any(row.get("manual_smt_direction") is not None or
           row.get("manual_protected_swing") is not None or
           row.get("manual_expiry") is not None or row.get("eligible_for_trade_signal")
           for row in rows):
        raise ValueError("SMT source adjudication or trade eligibility unexpectedly populated")
    return {"summary": source["summary"], "rows": rows}


def _daily_bias_context_html(event_id: str, contexts: dict[str, Any]) -> str:
    row = contexts.get(event_id)
    if row is None:
        raise ValueError(f"{event_id}: Daily Bias context missing")
    def ohlc(values: list[float]) -> str:
        return " / ".join(f"{float(value):,.2f}" for value in values)
    lines = []
    for tf, label in (("240", "4H"), ("60", "1H"), ("15", "15m")):
        item = row["timeframes"][tf]
        lines.append(
            "<tr>"
            f"<td>{label}</td>"
            f"<td>{html.escape(pd.Timestamp(item['prewindow_end']).strftime('%m-%d %H:%M'))}</td>"
            f"<td>{html.escape(ohlc(item['prewindow_ohlc']))}</td>"
            f"<td>{html.escape(pd.Timestamp(item['decision_end']).strftime('%m-%d %H:%M'))}</td>"
            f"<td>{html.escape(ohlc(item['decision_ohlc']))}</td>"
            f"<td>{'Si' if item['new_completed_bar'] else 'No'}</td>"
            "</tr>"
        )
    return (
        '<section class="structure-evidence">'
        '<h3>Daily Bias: contexto OHLC para revision (sin etiqueta)</h3>'
        f'<p><b>Vela diaria anterior O/H/L/C:</b> {html.escape(ohlc(row["prior_day"]))}<br>'
        f'<b>Vela semanal anterior O/H/L/C:</b> {html.escape(ohlc(row["prior_week"]))}<br>'
        f'<b>Posicion del cierre diario anterior:</b> {float(row["pdcc_position"]):.3f} '
        '(0 = extremo bajo; 1 = extremo alto)</p>'
        '<div class="table-wrap"><table class="structure-table"><thead><tr>'
        '<th>TF</th><th>Prewindow cerrado ET</th><th>OHLC prewindow</th>'
        '<th>Decision cerrado ET</th><th>OHLC decision</th><th>Nueva vela completa</th>'
        '</tr></thead><tbody>' + "".join(lines) + '</tbody></table></div>'
        '<p class="structure-note">Direccion de velas y posicion de cierre son descriptores OHLC, no Daily Bias, tendencia ni estructura protegida. '
        'La secuencia semanal/diaria y la claridad HTF siguen requiriendo adjudicacion visual.</p>'
        '</section>'
    )


def _smt_protected_swing_html(event_id: str, context: dict[str, Any]) -> str:
    rows = [row for row in context["rows"] if str(row["event_id"]) == event_id]
    if len(rows) != 9:
        raise ValueError(f"{event_id}: expected nine SMT timeframe/width sensitivities")
    def describe(item: dict[str, Any] | None) -> str:
        if not item:
            return "?"
        stamp = pd.Timestamp(item["available_at_utc"]).tz_convert("America/New_York").strftime("%m-%d %H:%M")
        return f'{stamp}: {item["pattern"]} ? {item["swept_market"]} ? {item["pivot_side"]}'
    table = []
    for item in sorted(rows, key=lambda value: (value["tf"], value["width"])):
        interval = item["events_between_penetration_and_decision"]
        first = interval[0] if interval else None
        last = interval[-1] if interval else None
        table.append(
            "<tr>"
            f'<td>{int(item["tf"])}m</td><td>{int(item["width"])}</td>'
            f'<td>{int(item["before_penetration_count"])}</td>'
            f'<td>{html.escape(describe(item["latest_prior_event"]))}</td>'
            f'<td>{len(interval)}</td><td>{html.escape(describe(first))}</td>'
            f'<td>{html.escape(describe(last))}</td></tr>'
        )
    interval_count = sum(len(item["events_between_penetration_and_decision"]) for item in rows)
    return (
        '<section class="structure-evidence">'
        '<h3>SMT y Protected High / Protected Low: candidatos (sin adjudicacion)</h3>'
        f'<p><b>Observaciones SMT entre penetracion e IFVG:</b> {interval_count} en nueve combinaciones de TF/anchos.</p>'
        '<div class="table-wrap"><table class="structure-table"><thead><tr>'
        '<th>TF</th><th>Ancho</th><th>SMT previas</th><th>Ultima previa</th>'
        '<th>Entre sweep e IFVG</th><th>Primera intervalo</th><th>Ultima intervalo</th>'
        '</tr></thead><tbody>' + "".join(table) + '</tbody></table></div>'
        '<p class="structure-note">Anchos 2/3/5 son sensibilidades del detector, no parametros confirmados por Fede. '
        'El mapeo direccional NQ/ES permanece sin asignar; ningun pivot_side se convierte automaticamente en Protected High/Low. '
        'La expiracion SMT al alcanzar el objetivo no se evalua porque el objetivo relevante sigue sin adjudicacion manual.</p>'
        '</section>'
    )


def _ob_breaker_lifecycle_html(event_id: str, audit: dict[str, Any]) -> str:
    primary = audit["zones"].loc[audit["zones"].event_id.astype(str).eq(event_id)]
    if primary.empty or primary.sweep_group_id.nunique() != 1:
        raise ValueError(f"{event_id}: missing unique OB/Breaker sweep group")
    group_id = str(primary.sweep_group_id.iloc[0])
    zones = audit["zones"].loc[audit["zones"].sweep_group_id.astype(str).eq(group_id)].copy()
    anchors = audit["anchors"].loc[audit["anchors"].sweep_group_id.astype(str).eq(group_id)].copy()
    zones = zones.sort_values(["ifvg_timeframe_minutes", "review_timeframe_minutes", "zone_geometry"])
    anchors = anchors.sort_values(["ifvg_timeframe_minutes", "review_timeframe_minutes", "anchor_variant"])

    def stamp(value: Any) -> str:
        if pd.isna(value) or value is None or str(value).strip() == "":
            return "?"
        return pd.Timestamp(value).strftime("%m-%d %H:%M")

    zone_rows = []
    for item in zones.itertuples():
        variant = f'{int(item.ifvg_timeframe_minutes)}m ' + ("principal" if item.is_primary_variant else "alternativa")
        zone_rows.append(
            "<tr>"
            f"<td>{html.escape(variant)}</td><td>{int(item.review_timeframe_minutes)}m</td>"
            f"<td>{html.escape(str(item.zone_geometry))}</td>"
            f"<td>{float(item.lower):,.2f}-{float(item.upper):,.2f}</td>"
            f"<td>{html.escape(stamp(item.first_touch_available_et))}</td>"
            f"<td>{html.escape(stamp(item.first_strict_opposite_close_available_et))}</td>"
            f"<td>{html.escape(stamp(item.first_later_overlap_available_et))}</td>"
            f"<td>{html.escape(str(item.lifecycle_observation))}</td>"
            "</tr>"
        )
    anchor_rows = []
    for item in anchors.itertuples():
        variant = f'{int(item.ifvg_timeframe_minutes)}m ' + ("principal" if item.is_primary_variant else "alternativa")
        level = "?" if pd.isna(item.anchor_level) else f"{float(item.anchor_level):,.2f}"
        anchor_rows.append(
            "<tr>"
            f"<td>{html.escape(variant)}</td><td>{int(item.review_timeframe_minutes)}m</td>"
            f"<td>{html.escape(str(item.anchor_variant))}</td><td>{level}</td>"
            f"<td>{html.escape(stamp(item.first_postfreeze_close_beyond_available_et))}</td>"
            f"<td>{html.escape(str(item.anchor_status))}</td>"
            "</tr>"
        )
    links = (
        '<p class="asset-links">'
        '<a href="../fede_b2026_ob_breaker_zone_lifecycle_2026-12-03.csv">CSV ciclo de zonas</a> ? '
        '<a href="../fede_b2026_ob_breaker_anchor_lifecycle_2026-12-03.csv">CSV anclas CISD</a>'
        '</p>'
    )
    return (
        '<section class="structure-evidence">'
        '<h3>Order Block / Breaker: evidencia de ciclo (sin adjudicacion)</h3>'
        '<p class="structure-note">Series opuestas candidatas previas al freeze; los nombres de geometria y los cierres/reentradas '
        'son observaciones de ingenieria, no etiquetas de OB o Breaker de Fede. La variante 15m del 25-sep se muestra '
        'como alternativa del mismo barrido.</p>'
        '<details><summary>Ver ciclo de las zonas candidatas</summary>'
        '<div class="table-wrap"><table class="structure-table"><thead><tr>'
        '<th>IFVG</th><th>TF zona</th><th>Geometria</th><th>Rango</th><th>Primer toque ET</th>'
        '<th>Cierre mas alla ET</th><th>Solapamiento posterior ET</th><th>Observacion</th>'
        '</tr></thead><tbody>' + "".join(zone_rows) + '</tbody></table></div></details>'
        '<details><summary>Comparar las cuatro anclas CISD candidatas</summary>'
        '<div class="table-wrap"><table class="structure-table"><thead><tr>'
        '<th>IFVG</th><th>TF zona</th><th>Ancla candidata</th><th>Nivel</th>'
        '<th>Primer cierre posterior al freeze ET</th><th>Estado</th>'
        '</tr></thead><tbody>' + "".join(anchor_rows) + '</tbody></table></div></details>'
        + links +
        '<p class="structure-note">Cierre mas alla + solapamiento posterior no equivale a Breaker validado. '
        'No se selecciona ancla CISD, OB, Breaker ni senal.</p></section>'
    )


def build_gallery(packet: pd.DataFrame, charts: pd.DataFrame, root: Path, output_dir: Path,
                  structure_poi: dict[str, Any] | None = None,
                  ob_breaker: dict[str, Any] | None = None,
                  daily_bias_context: dict[str, Any] | None = None,
                  smt_context: dict[str, Any] | None = None) -> dict[str, Any]:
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
        structure_html = _structure_poi_html(primary, structure_poi) if structure_poi is not None else ""
        ob_breaker_html = _ob_breaker_lifecycle_html(primary, ob_breaker) if ob_breaker is not None else ""
        daily_bias_html = _daily_bias_context_html(primary, daily_bias_context) if daily_bias_context is not None else ""
        smt_html = _smt_protected_swing_html(primary, smt_context) if smt_context is not None else ""
        protected_swing_html = _protected_swing_worksheet_html(primary, structure_poi) if structure_poi is not None else ""
        external_internal_html = _external_internal_worksheet_html(primary, structure_poi) if structure_poi is not None else ""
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
            f'{structure_html}'
            f'{ob_breaker_html}'
            f'{smt_html}'
            f'{protected_swing_html}'
            f'{external_internal_html}'
            f'{daily_bias_html}'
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
        '.structure-evidence{margin:16px 0;padding:14px;border:1px solid #cbd5e1;border-radius:8px;background:#f8fafc}'
        '.structure-evidence h3{margin:0 0 8px;font-size:16px}.structure-note,.poi-none{font-size:12px;color:#536176}'
        '.structure-table{border-collapse:collapse;width:100%;background:#fff;font-size:11px;min-width:760px}'
        '.structure-table th,.structure-table td{border:1px solid #d9e0ea;padding:6px;text-align:left;vertical-align:top}'
        '.structure-table small{color:#64748b}.structure-evidence details{margin:8px 0;border:1px solid #d9e0ea;border-radius:6px;background:#fff}'
        '.structure-evidence summary{padding:8px;font-weight:600;cursor:pointer}.table-wrap{overflow-x:auto;padding:8px}'
        '.asset-links{font-size:12px}.asset-links a{color:#2457a7}'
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
        "structure_poi_evidence_included": structure_poi is not None,
        "structure_pivot_candidates": int(len(structure_poi["pivots"])) if structure_poi is not None else 0,
        "structure_range_candidates": int(len(structure_poi["ranges"])) if structure_poi is not None else 0,
        "range_nesting_candidates": int(len(structure_poi["range_nesting"])) if structure_poi is not None else 0,
        "range_candidates_contained_by_higher_tf_candidate": int(structure_poi["range_nesting_summary"]["candidate_ranges_contained_by_any_higher_tf_candidate"]) if structure_poi is not None else 0,
        "range_candidates_containing_lower_tf_candidates": int(structure_poi["range_nesting_summary"]["candidate_ranges_containing_any_lower_tf_candidate"]) if structure_poi is not None else 0,
        "manual_external_range_selections": 0,
        "fvg_poi_candidates": int(len(structure_poi["poi_candidates"])) if structure_poi is not None else 0,
        "manual_structure_labels_populated": 0,
        "ob_breaker_lifecycle_evidence_included": ob_breaker is not None,
        "ob_breaker_zone_rows": int(len(ob_breaker["zones"].loc[ob_breaker["zones"].is_primary_variant])) if ob_breaker is not None else 0,
        "ob_breaker_anchor_rows": int(len(ob_breaker["anchors"].loc[ob_breaker["anchors"].is_primary_variant])) if ob_breaker is not None else 0,
        "ob_breaker_zone_rows_all_variants": int(len(ob_breaker["zones"])) if ob_breaker is not None else 0,
        "ob_breaker_anchor_rows_all_variants": int(len(ob_breaker["anchors"])) if ob_breaker is not None else 0,
        "source_ob_adjudications": 0,
        "source_breaker_adjudications": 0,
        "smt_protected_swing_context_included": smt_context is not None,
        "smt_primary_sensitivity_rows": int(len(smt_context["rows"])) if smt_context is not None else 0,
        "smt_interval_event_observations": int(sum(len(row["events_between_penetration_and_decision"]) for row in smt_context["rows"])) if smt_context is not None else 0,
        "manual_protected_swing_adjudications": 0,
        "protected_swing_worksheet_included": structure_poi is not None,
        "protected_swing_worksheet_rows": int(len(structure_poi["protected_swing_review"])) if structure_poi is not None else 0,
        "protected_swing_worksheet_fields": len(PROTECTED_REVIEW_FIELDS) if structure_poi is not None else 0,
        "protected_swing_worksheet_populated_fields": 0,
        "external_internal_worksheet_included": structure_poi is not None,
        "external_internal_worksheet_rows": int(len(structure_poi["external_internal_review"])) if structure_poi is not None else 0,
        "external_internal_worksheet_fields": 7 if structure_poi is not None else 0,
        "external_internal_worksheet_populated_fields": 0,
        "daily_fvg_inventory_available": bool(structure_poi["range_nesting_summary"].get("external_internal_review_worksheet",{}).get("daily_fvg_inventory_available",False)) if structure_poi is not None else False,
        "daily_fvg_inventory_candidates": int(structure_poi["range_nesting_summary"].get("external_internal_review_worksheet",{}).get("daily_fvg_inventory_candidates",0)) if structure_poi is not None else 0,
        "daily_fvg_event_context_rows": int(structure_poi["range_nesting_summary"].get("external_internal_review_worksheet",{}).get("daily_fvg_event_context_rows",0)) if structure_poi is not None else 0,
        "daily_fvg_history_complete": bool(structure_poi["range_nesting_summary"].get("external_internal_review_worksheet",{}).get("daily_fvg_history_complete",False)) if structure_poi is not None else False,
        "daily_bias_ohlc_context_included": daily_bias_context is not None,
        "daily_bias_manual_labels": 0,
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
    write_daily_fvg_report()
    write_structure_poi_report()
    write_range_nesting_report()
    structure_poi = load_structure_poi_assets(ROOT, packet)
    ob_zones, ob_anchors, ob_summary = write_ob_breaker_report()
    ob_breaker = {"zones": ob_zones, "anchors": ob_anchors, "summary": ob_summary}
    daily_bias_context = load_daily_bias_context(ROOT, packet)
    smt_context = load_smt_context(ROOT, packet)
    audit = build_gallery(packet, charts, ROOT, OUTPUT_DIR, structure_poi, ob_breaker,
                          daily_bias_context, smt_context)
    OUTPUT_JSON.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(audit, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
