"""Build an offline, source-traceable human review console for Fede B-2026."""
from __future__ import annotations

import csv
import html
import json
import os
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
TEMPLATE = REPORTS / "fede_b2026_manual_adjudication_template_7_v3.csv"
OUTPUT_DIR = REPORTS / "fede_b2026_review_console"
OUTPUT_HTML = OUTPUT_DIR / "index.html"
from fede_b2026_review_schema import (
    SCHEMA, FIELDS, GROUPS, LABELS, CHOICES, TEXTAREA_FIELDS,
)


def load_template(path: Path = TEMPLATE) -> tuple[list[dict[str, str]], list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = list(reader.fieldnames or [])
        rows = list(reader)
    required = {"event_id", "candidate_timestamp", "chart_path", "status", "bar_count", *FIELDS}
    missing = required - set(headers)
    if missing:
        raise ValueError(f"manual review template missing columns: {sorted(missing)}")
    if not rows:
        raise ValueError("manual review template has no events")
    ids = [row["event_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("manual review event_id values must be unique")
    return rows, headers


CONTEXT_MATRIX = Path("reports") / "fede_b2026_visual_review" / "fede_b2026_htf_context_matrix_25.csv"
CONTEXT_SUMMARY = Path("reports") / "fede_b2026_visual_review" / "fede_b2026_visual_review_summary.json"

# Official 2026 strategy-video anchors. These are rule-reference timestamps,
# not timestamps of the seven market candidates and not automatic labels.
PRIMARY_VIDEO_ID = "IzV6U0RjU7k"
SOURCE_ANCHORS = (
    ("09:56", 596, "Resumen de estrategia", "Liquidez, IFVG y objetivo claro"),
    ("10:19", 619, "Secuencia de modelos 1 y 2", "Manipulación prioritaria; después continuación"),
    ("11:42", 702, "Modelo 3 y no-trade", "Solo después de descartar los modelos anteriores"),
    ("13:29", 809, "Contexto top-down", "Análisis HTF antes de bajar a ejecución"),
    ("14:02", 842, "Ejemplo de sweep", "Mecha más allá del nivel y recuperación"),
    ("14:30", 870, "Definición FVG / IFVG", "Gap de tres velas e inversión"),
    ("16:22", 982, "Ejemplo de manipulación", "Sweep, IFVG y dirección del ejemplo"),
    ("17:21", 1041, "Ejemplo de continuación", "POI 5m e IFVG 1m en el ejemplo"),
    ("17:52", 1072, "Gestión break-even", "Ejemplo condicional; no regla universal"),
    ("18:32", 1112, "Una operación por ventana", "TP o SL termina la sesión"),
    ("19:20", 1160, "Alineación direccional", "Recomendación para modelos 1 y 2"),
    ("20:05", 1205, "Riesgo y límite de sesión", "Riesgo 0.5%-0.7% y una operación por sesión"),
)


def _aware_timestamp(value: str, label: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise ValueError(f"{label} must include a timezone offset")
    return parsed


def validate_context_row(context: dict[str, str], template_row: dict[str, str]) -> None:
    event_id = template_row["event_id"]
    if context.get("event_id") != event_id:
        raise ValueError(f"{event_id}: HTF context event_id mismatch")
    event_time = _aware_timestamp(template_row.get("candidate_timestamp", ""), f"{event_id} candidate_timestamp")
    context_raw = context.get("context_as_of_ifvg_available_at", "")
    context_time = _aware_timestamp(context_raw, f"{event_id} context_as_of_ifvg_available_at")
    if context_time != event_time or context_raw != template_row.get("candidate_timestamp", ""):
        raise ValueError(f"{event_id}: HTF context timestamp differs from exact IFVG availability")
    for timeframe in ("4h", "1h", "15m"):
        try:
            count = int(context.get(f"{timeframe}_completed_bars_available", "0") or 0)
        except ValueError as exc:
            raise ValueError(f"{event_id}: invalid {timeframe} completed bar count") from exc
        if count < 0 or count > 3:
            raise ValueError(f"{event_id}: unsupported {timeframe} completed bar count {count}")
        for index in range(1, count + 1):
            raw_end = context.get(f"{timeframe}_bar_{index}_end", "")
            if not raw_end:
                raise ValueError(f"{event_id}: missing {timeframe} bar {index} close timestamp")
            if _aware_timestamp(raw_end, f"{event_id} {timeframe} bar {index} end") > event_time:
                raise ValueError(f"{event_id}: future {timeframe} bar {index} exceeds candidate timestamp")


def load_context_assets(root: Path, rows: list[dict[str, str]]) -> tuple[dict[str, dict[str, str]], dict[str, Path]]:
    matrix_path = root / CONTEXT_MATRIX
    summary_path = root / CONTEXT_SUMMARY
    if not matrix_path.is_file():
        raise FileNotFoundError(f"HTF context matrix not found: {matrix_path}")
    if not summary_path.is_file():
        raise FileNotFoundError(f"HTF visual review summary not found: {summary_path}")
    with matrix_path.open("r", encoding="utf-8-sig", newline="") as handle:
        matrix_rows = list(csv.DictReader(handle))
    context_by_id = {row.get("event_id", ""): row for row in matrix_rows}
    if len(context_by_id) != len(matrix_rows):
        raise ValueError("HTF context matrix contains duplicate event_id values")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    chart_by_id: dict[str, Path] = {}
    for relative in summary.get("chart_files", []):
        parts = Path(relative).stem.split("__")
        if len(parts) == 5:
            chart_by_id["|".join(parts)] = root / "reports" / "fede_b2026_visual_review" / relative
    selected_context: dict[str, dict[str, str]] = {}
    selected_charts: dict[str, Path] = {}
    for template_row in rows:
        event_id = template_row["event_id"]
        context = context_by_id.get(event_id)
        if context is None:
            raise ValueError(f"{event_id}: no matching causal HTF context row")
        validate_context_row(context, template_row)
        chart = chart_by_id.get(event_id)
        if chart is None or not chart.is_file():
            raise FileNotFoundError(f"{event_id}: matching top-down HTF chart is missing: {chart}")
        selected_context[event_id] = context
        selected_charts[event_id] = chart
    return selected_context, selected_charts


def _fmt_number(value: str, decimals: int = 2) -> str:
    if value is None or str(value).strip() == "":
        return "?"
    try:
        return f"{float(value):,.{decimals}f}"
    except (TypeError, ValueError):
        return "?"


def _fmt_direction(value: str) -> str:
    try:
        direction = int(float(value))
    except (TypeError, ValueError):
        return "?"
    return {1: "Alcista (+1)", -1: "Bajista (-1)", 0: "Neutra (0)"}.get(direction, "?")


EVENT_EVIDENCE_FILES = {
    "candidate": Path("reports") / "fede_b2026_event_review_candidates_132.csv",
    "path": Path("reports") / "fede_b2026_post_event_path_diagnostics_132.csv",
    "full": Path("reports") / "fede_b2026_full_session_target_research_132.csv",
}


def _index_event_csv(path: Path, label: str) -> dict[str, dict[str, str]]:
    if not path.is_file():
        raise FileNotFoundError(f"{label} evidence file not found: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    indexed = {row.get("event_id", ""): row for row in rows}
    if "" in indexed or len(indexed) != len(rows):
        raise ValueError(f"{label} evidence has missing or duplicate event_id values")
    return indexed


def load_event_evidence(
    root: Path, rows: list[dict[str, str]]
) -> dict[str, dict[str, dict[str, str]]]:
    indexes = {
        name: _index_event_csv(root / relative, name)
        for name, relative in EVENT_EVIDENCE_FILES.items()
    }
    result: dict[str, dict[str, dict[str, str]]] = {}
    for template_row in rows:
        event_id = template_row["event_id"]
        if any(event_id not in index for index in indexes.values()):
            raise ValueError(f"{event_id}: missing objective event evidence")
        candidate = indexes["candidate"][event_id]
        path = indexes["path"][event_id]
        full = indexes["full"][event_id]
        if candidate.get("ifvg_available_at") != template_row.get("candidate_timestamp"):
            raise ValueError(f"{event_id}: candidate evidence timestamp mismatch")
        if path.get("ifvg_available_at") != template_row.get("candidate_timestamp"):
            raise ValueError(f"{event_id}: post-event path timestamp mismatch")
        if int(candidate.get("candidate_timeframe_minutes", "0")) != int(event_id.split("|")[3].removesuffix("m")):
            raise ValueError(f"{event_id}: candidate timeframe mismatch")
        if abs(float(candidate["inversion_close"]) - float(path["entry_proxy_inversion_close"])) > 1e-8:
            raise ValueError(f"{event_id}: inversion price does not reconcile")
        result[event_id] = {"candidate": candidate, "path": path, "full": full}
    return result


def _bool_label(value: str) -> str:
    normalized = str(value).strip().lower()
    if normalized in {"true", "1", "yes"}:
        return "Si"
    if normalized in {"false", "0", "no"}:
        return "No"
    return "No disponible"


def _case_evidence_html(evidence: dict[str, dict[str, str]]) -> str:
    candidate, path, full = evidence["candidate"], evidence["path"], evidence["full"]
    direction = {"1": "+1", "-1": "-1"}.get(candidate.get("sweep_direction", ""), "no verificada")
    target_touched = _bool_label(path.get("target_proxy_touched", ""))
    alt_touched = _bool_label(full.get("target_proxy_touched_within_strategy_window", ""))
    values = [
        ("Barrido detectado", f'{candidate.get("sweep_available_at", "")} | nivel {candidate.get("level_name", "")} | {candidate.get("level_price", "")}'),
        ("IFVG disponible", f'{candidate.get("ifvg_available_at", "")} | {candidate.get("candidate_timeframe_minutes", "")}m | direccion estructural {direction}'),
        ("Zona FVG", f'{candidate.get("fvg_lower", "")} - {candidate.get("fvg_upper", "")} | cierre de inversion {candidate.get("inversion_close", "")}'),
        ("Objetivo diario/semanal provisional", f'{candidate.get("candidate_target_name", "")} | distancia {candidate.get("candidate_target_distance_points", "")} puntos | tocado: {target_touched}'),
        ("Pivote de sesion alternativo", f'{full.get("target_proxy_type", "")} | distancia {full.get("target_proxy_distance_points", "")} puntos | tocado: {alt_touched}'),
        ("FVG en el recorrido", f'{candidate.get("fvg_path_count", "")} detectados | {candidate.get("fvg_path_count_untouched", "")} sin tocar'),
        ("Excursion posterior", f'MFE {path.get("max_favorable_excursion_points", "")} puntos | MAE {path.get("max_adverse_excursion_points", "")} puntos'),
    ]
    cells = "".join(
        f'<div><b>{html.escape(label)}</b><span>{html.escape(value)}</span></div>'
        for label, value in values
    )
    return (
        '<section class="evidence-card">'
        '<h3>Ficha objetiva del evento (datos, no adjudicacion)</h3>'
        f'<div class="evidence-grid">{cells}</div>'
        '<p>Los dos objetivos son familias de proxies distintas. El pivote de sesion no esta confirmado como objetivo de Fede. MFE/MAE describen el recorrido posterior desde el cierre IFVG; no representan P&amp;L, una operacion ejecutable ni un win rate. No se han inferido Daily Bias, modelo, entrada, stop o salida.</p>'
        '</section>'
    )


def _source_anchors_html() -> str:
    """Render official-video rule references without implying case adjudication."""
    links = []
    for video_time, seconds, label, note in SOURCE_ANCHORS:
        url = f"https://www.youtube.com/watch?v={PRIMARY_VIDEO_ID}&t={seconds}s"
        links.append(
            f'<a class="source-anchor" href="{html.escape(url, quote=True)}" '
            f'target="_blank" rel="noopener">'
            f'<b>{html.escape(video_time)} · {html.escape(label)}</b>'
            f'<span>{html.escape(note)}</span></a>'
        )
    return (
        '<details class="source-anchor-details">'
        '<summary>Atajos a la estrategia primaria de Fede (video 2026)</summary>'
        '<div class="source-anchor-grid">' + "".join(links) + '</div>'
        '<p class="source-anchor-caveat">Estos timestamps son referencias de reglas generales, no timestamps del mercado ni prueba de que el video muestre este candidato. Verifica visualmente el ejemplo y registra por separado el campo source_video_timestamp. Los subtítulos son automáticos y pueden contener errores.</p>'
        '</details>'
    )


def _window_conflict_html(row: dict[str, str], rows: list[dict[str, str]]) -> str:
    """Flag multiple candidates sharing a date/window without choosing one."""
    parts = row.get("event_id", "").split("|")
    if len(parts) < 2:
        return ""
    group = (parts[0], parts[1])
    peers = [
        candidate for candidate in rows
        if tuple(candidate.get("event_id", "").split("|")[:2]) == group
    ]
    if len(peers) < 2:
        return ""
    entries = []
    for peer in peers:
        peer_parts = peer["event_id"].split("|")
        timeframe = peer_parts[3] if len(peer_parts) > 3 else "TF no disponible"
        timestamp = peer.get("candidate_timestamp", "timestamp no disponible")
        entries.append(
            f'<li><b>{html.escape(timeframe)}</b> · '
            f'{html.escape(timestamp)} · {html.escape(peer["event_id"])}</li>'
        )
    return (
        '<section class="conflict-banner">'
        '<b>Conflicto de prioridad: varios candidatos en la misma ventana</b>'
        '<p>La regla primaria limita la operativa a una oportunidad por ventana. '
        'Revisa la secuencia y determina si representan el mismo evento o cuál tiene prioridad. '
        'No marques ambos como operaciones válidas independientes.</p>'
        f'<ul>{"".join(entries)}</ul>'
        '</section>'
    )


def build_evidence_brief(
    rows: list[dict[str, str]], evidence_by_id: dict[str, dict[str, dict[str, str]]]
) -> str:
    lines = [
        "# Fede B-2026: ficha objetiva de los siete candidatos",
        "",
        "Generado al cruzar tres CSV de investigacion por event_id y timestamp exacto.",
        "",
        "**Importante:** este informe no adjudica modelos ni senales. PDH/PDL/PWH/PWL y los pivotes de sesion son familias de proxies distintas; ninguno se presenta como objetivo oficial de Fede. MFE/MAE son excursiones retrospectivas, no P&L.",
        "",
        "| Fecha / ventana | IFVG | TF | Barrido | Zona FVG | Cierre IFVG | Objetivo diario/semanal | Tocado | Pivote de sesion alternativo | Tocado | MFE | MAE |",
        "|---|---|---:|---:|---:|---:|---:|---|---|---|---:|---:|",
    ]
    daily_touches = 0
    pivot_touches = 0
    window_counts: dict[tuple[str, str], int] = {}
    for row in rows:
        e = evidence_by_id[row["event_id"]]
        c, p, f = e["candidate"], e["path"], e["full"]
        date_window = row["event_id"].split("|")[:2]
        daily_touches += str(p["target_proxy_touched"]).strip().lower() == "true"
        pivot_touches += str(f["target_proxy_touched_within_strategy_window"]).strip().lower() == "true"
        key = (date_window[0], date_window[1])
        window_counts[key] = window_counts.get(key, 0) + 1
        lines.append(
            f'| {" / ".join(date_window)} | {c["ifvg_available_at"]} | {c["candidate_timeframe_minutes"]}m '
            f'| {c["level_name"]} {c["level_price"]} ({c["sweep_direction"]}) '
            f'| {c["fvg_lower"]} - {c["fvg_upper"]} | {c["inversion_close"]} '
            f'| {c["candidate_target_name"]} ({c["candidate_target_distance_points"]} pt) '
            f'| {_bool_label(p["target_proxy_touched"])} '
            f'| {f["target_proxy_type"]} ({f["target_proxy_distance_points"]} pt) '
            f'| {_bool_label(f["target_proxy_touched_within_strategy_window"])} '
            f'| {p["max_favorable_excursion_points"]} | {p["max_adverse_excursion_points"]} |'
        )
    duplicate_windows = [key for key, count in window_counts.items() if count > 1]
    lines += [
        "",
        "## Hallazgos",
        "",
        f"- Objetivo diario/semanal provisional tocado: {daily_touches}/{len(rows)}.",
        f"- Pivote de sesion alternativo tocado: {pivot_touches}/{len(rows)}.",
        "- Que un pivote alternativo se toque no demuestra que Fede lo utilice ni que existiera una operacion ejecutable y rentable.",
        "- Los conteos FVG y las excursiones posteriores ayudan a priorizar la revision visual; no seleccionan automaticamente una entrada.",
        f"- Grupos fecha/ventana duplicados: {', '.join(date + ' ' + window for date, window in duplicate_windows) if duplicate_windows else 'ninguno'}. La regla de una operacion por ventana exige resolver la prioridad antes de contarlos como operaciones independientes.",
        "- Los siete casos siguen sin adjudicacion. Daily Bias, modelo, POI, entrada, stop, break-even y take-profit permanecen sin confirmar.",
    ]
    return "\n".join(lines) + "\n"


def _context_html(context: dict[str, str], chart: Path, event_id: str, output_dir: Path) -> str:
    src = os.path.relpath(chart.resolve(), output_dir.resolve()).replace("\\", "/")
    as_of = html.escape(context.get("context_as_of_ifvg_available_at", ""))
    day_state = "completo" if context.get("prev_day_complete", "").lower() == "true" else "incompleto"
    week_state = "completa" if context.get("prev_week_complete", "").lower() == "true" else "incompleta"
    levels = (
        f'<div class="context-levels"><div><b>Dia anterior ({day_state})</b>'
        f'<span>O {_fmt_number(context.get("prev_day_open", ""))} | H {_fmt_number(context.get("prev_day_high", ""))} | L {_fmt_number(context.get("prev_day_low", ""))} | C {_fmt_number(context.get("prev_day_close", ""))}</span>'
        f'<span>Direccion OHLC descriptiva: {html.escape(_fmt_direction(context.get("prev_day_direction_ohlc_only", "")))}</span></div>'
        f'<div><b>Semana anterior ({week_state})</b>'
        f'<span>O {_fmt_number(context.get("prev_week_open", ""))} | H {_fmt_number(context.get("prev_week_high", ""))} | L {_fmt_number(context.get("prev_week_low", ""))} | C {_fmt_number(context.get("prev_week_close", ""))}</span>'
        f'<span>Direccion OHLC descriptiva: {html.escape(_fmt_direction(context.get("prev_week_direction_ohlc_only", "")))}</span></div></div>'
    )
    rows_html = []
    for tf, label in (("4h", "4H"), ("1h", "1H"), ("15m", "15m")):
        count = int(context.get(f"{tf}_completed_bars_available", "0") or 0)
        if count:
            i = count
            rows_html.append(
                f'<tr><th>{label}</th><td>{html.escape(context.get(f"{tf}_bar_{i}_end", ""))}</td>'
                f'<td>{_fmt_number(context.get(f"{tf}_bar_{i}_open", ""))}</td>'
                f'<td>{_fmt_number(context.get(f"{tf}_bar_{i}_high", ""))}</td>'
                f'<td>{_fmt_number(context.get(f"{tf}_bar_{i}_low", ""))}</td>'
                f'<td>{_fmt_number(context.get(f"{tf}_bar_{i}_close", ""))}</td>'
                f'<td>{html.escape(_fmt_direction(context.get(f"{tf}_bar_{i}_direction", "")))}</td>'
                f'<td>{_fmt_number(context.get(f"{tf}_bar_{i}_close_position", ""), 3)}</td></tr>'
            )
        else:
            rows_html.append(f'<tr><th>{label}</th><td colspan="7">Sin velas completas disponibles</td></tr>')
    mtf = html.escape(context.get("multi_timeframe_confirmation_count", "0"))
    reason = html.escape(context.get("review_reason", ""))
    return (
        '<details class="context-details"><summary>Ver contexto top-down causal (semanal, diario, 4H, 1H y 15m)</summary><div class="context-body">'
        f'<p class="context-asof">Snapshot disponible a: <b>{as_of}</b> | Coincidencias del mismo barrido entre temporalidades IFVG: {mtf}</p>'
        f'{levels}'
        '<div class="table-wrap"><table class="context-table"><thead><tr><th>TF</th><th>Cierre de ultima vela completa (ET)</th><th>O</th><th>H</th><th>L</th><th>C</th><th>Direccion OHLC</th><th>Posicion cierre (0-1)</th></tr></thead>'
        f'<tbody>{"".join(rows_html)}</tbody></table></div>'
        '<p class="context-caveat">OHLC descriptivo; no es una clasificacion automatica de Daily Bias ni una regla de entrada. Daily Bias y claridad HTF siguen sin adjudicar.</p>'
        f'<p class="context-selection">Motivo de inclusion (priorizacion geometrica, no regla de Fede): {reason}</p>'
        f'<a class="chart-link" href="{html.escape(src, quote=True)}" target="_blank" rel="noopener">Abrir grafico completo con paneles semanales, diarios, 4H, 1H y 15m</a>'
        f'<img class="context-chart" src="{html.escape(src, quote=True)}" alt="Contexto top-down causal para {html.escape(event_id)}">'
        '<p class="context-caveat">Los paneles HTF usan velas completas cerradas hasta el timestamp del evento. El panel de ejecucion muestra tambien velas posteriores para inspeccion retrospectiva: no utilizarlas como evidencia previa a la entrada.</p>'
        '</div></details>'
    )


def _control(field: str, value: str, event_index: int) -> str:
    safe_value = html.escape(value or "", quote=True)
    label = html.escape(LABELS.get(field, field))
    field_id = f"e{event_index}-{field}"
    common = f'id="{field_id}" data-event-index="{event_index}" data-field="{field}"'
    if field in CHOICES:
        options = ['<option value="">Sin decidir</option>']
        for choice in CHOICES[field]:
            selected = " selected" if value == choice else ""
            options.append(
                f'<option value="{html.escape(choice, quote=True)}"{selected}>'
                f'{html.escape(choice.replace("_", " "))}</option>'
            )
        control = f'<select {common}>{"".join(options)}</select>'
    elif field in TEXTAREA_FIELDS:
        control = f'<textarea {common} rows="2" placeholder="Registrar evidencia; no inferir si no está confirmado">{safe_value}</textarea>'
    else:
        control = f'<input type="text" {common} value="{safe_value}" placeholder="Registrar solo si se puede verificar">'
    return f'<div class="field"><label for="{field_id}">{label}</label>{control}</div>'


def build_console_html(
    rows: list[dict[str, str]],
    headers: list[str],
    root: Path = ROOT,
    output_dir: Path = OUTPUT_DIR,
) -> str:
    if not rows:
        raise ValueError("at least one review event is required")
    ids = [row.get("event_id", "") for row in rows]
    if any(not value for value in ids) or len(ids) != len(set(ids)):
        raise ValueError("event IDs must be present and unique")

    local_charts: dict[str, Path] = {}
    for row in rows:
        chart = (root / row["chart_path"]).resolve()
        if not chart.is_file():
            raise FileNotFoundError(f"chart not found for {row['event_id']}: {chart}")
        local_charts[row["event_id"]] = chart
    context_by_id, context_charts = load_context_assets(root, rows)
    event_evidence = load_event_evidence(root, rows)

    nav_items = []
    cards = []
    for index, row in enumerate(rows):
        event_id = row["event_id"]
        chart = local_charts[event_id]
        image_src = os.path.relpath(chart, output_dir.resolve()).replace("\\", "/")
        context_html = _context_html(context_by_id[event_id], context_charts[event_id], event_id, output_dir)
        evidence_html = _case_evidence_html(event_evidence[event_id])
        conflict_html = _window_conflict_html(row, rows)
        source_anchors_html = _source_anchors_html()
        safe_event = html.escape(event_id)
        parts = event_id.split("|")
        date = parts[0] if parts else event_id
        window = parts[1] if len(parts) > 1 else ""
        level = parts[2] if len(parts) > 2 else ""
        timeframe = parts[3] if len(parts) > 3 else ""
        nav_items.append(
            f'<a href="#case-{index}" class="nav-item"><span>{html.escape(date)}</span>'
            f'<small>{html.escape(window)} · {html.escape(timeframe)}</small>'
            f'<b id="nav-status-{index}">Pendiente</b></a>'
        )
        groups_html = []
        for group_title, group_fields in GROUPS:
            controls = "".join(_control(field, row.get(field, ""), index) for field in group_fields)
            groups_html.append(f'<fieldset><legend>{html.escape(group_title)}</legend><div class="fields">{controls}</div></fieldset>')
        candidate_timestamp = html.escape(str(row.get("candidate_timestamp", "")))
        metadata = (
            f'<span>IFVG disponible (timestamp de datos): {candidate_timestamp}</span>'
            f'<span>Ventana: {html.escape(window)}</span>'
            f'<span>Nivel candidato: {html.escape(level)}</span>'
            f'<span>Temporalidad: {html.escape(timeframe)}</span>'
            f'<span>Barras del gráfico: {html.escape(str(row.get("bar_count", "")))}</span>'
            f'<span>Estado de generación: {html.escape(str(row.get("status", "")))}</span>'
        )
        cards.append(
            f'<article class="case" id="case-{index}" data-case-index="{index}">'
            f'<details {"open" if index == 0 else ""}>'
            f'<summary><span class="case-title">{html.escape(date)} · {html.escape(window)} · {html.escape(timeframe)}</span>'
            f'<span class="pill" id="case-status-{index}">Pendiente</span></summary>'
            f'<div class="case-body"><div class="metadata">{"".join(metadata)}</div>'
            f'{evidence_html}'
            f'{conflict_html}{source_anchors_html}'
            f'<p class="event-id">{safe_event}</p>'
            f'<a class="chart-link" href="{html.escape(image_src, quote=True)}" target="_blank" rel="noopener">Abrir gráfico SVG a tamaño completo</a>'
            f'<img class="chart" src="{html.escape(image_src, quote=True)}" alt="Gráfico de {safe_event}">'
            f'{context_html}'
            f'<p class="warning">La geometría del gráfico y los niveles candidatos son evidencia de investigación, no etiquetas oficiales. No rellenar por intuición.</p>'
            f'{"".join(groups_html)}</div></details></article>'
        )

    initial_data = json.dumps(
        {"schema": SCHEMA, "headers": headers, "rows": rows},
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    return """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fede B-2026 · Adjudicación manual</title>
<style>
:root{color-scheme:light;--ink:#172033;--muted:#657084;--line:#d8deea;--panel:#fff;--bg:#f3f5f9;--accent:#2457a7;--warn:#fff6df}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 Segoe UI,Arial,sans-serif}
header{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid var(--line);padding:14px 20px;box-shadow:0 2px 8px #17203310}
h1{font-size:20px;margin:0 0 4px}.sub{color:var(--muted);font-size:12px}
.toolbar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:12px}
button,.button{border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:8px;padding:8px 12px;cursor:pointer;font-weight:600}
button.primary{background:var(--accent);border-color:var(--accent);color:white}
button.danger{color:#9a3434}.progress{min-width:170px;margin-left:auto}.progress-line{height:7px;background:#e8ecf3;border-radius:20px;overflow:hidden}.progress-fill{height:100%;width:0;background:#27834b}
#progress-text,#save-state{font-size:12px;color:var(--muted)}
.layout{display:grid;grid-template-columns:220px minmax(0,1fr);gap:18px;max-width:1600px;margin:18px auto;padding:0 18px}
aside{position:sticky;top:150px;align-self:start;background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px}
aside h2{font-size:13px;margin:0 0 8px}.nav-item{display:flex;flex-direction:column;text-decoration:none;color:var(--ink);padding:9px;border-bottom:1px solid #edf0f5;gap:2px}
.nav-item small{color:var(--muted)}.nav-item b{font-size:11px;color:#8a5b14}.nav-item b.done{color:#237744}
main{min-width:0;display:grid;gap:14px}.case{background:var(--panel);border:1px solid var(--line);border-radius:11px;overflow:hidden}
summary{display:flex;justify-content:space-between;gap:10px;align-items:center;padding:13px 16px;cursor:pointer;background:#fff}
.case-title{font-weight:700}.pill{font-size:11px;padding:3px 8px;border-radius:20px;background:#f1f2f5;color:#6b7280;white-space:nowrap}
.pill.done{background:#e5f5eb;color:#1c6c3a}.case-body{padding:0 16px 18px}
.metadata{display:flex;gap:7px;flex-wrap:wrap;margin:8px 0;color:var(--muted);font-size:11px}.metadata span{background:#f2f4f8;padding:4px 7px;border-radius:5px}
.event-id{font:11px Consolas,monospace;color:var(--muted);overflow-wrap:anywhere}
.chart-link{display:inline-block;margin:3px 0 10px;color:var(--accent);font-weight:600}.chart{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:7px;background:#fff}
.warning{background:var(--warn);border:1px solid #f1dfaa;border-radius:7px;padding:9px 11px;font-size:12px}
.evidence-card{margin:12px 0;padding:12px;border:1px solid #b8c8dc;border-radius:8px;background:#f5f8fc}
.evidence-card h3{font-size:13px;margin:0 0 9px}.evidence-card p{font-size:11px;color:#596579;margin:10px 0 0}
.evidence-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}
.evidence-grid>div{display:flex;flex-direction:column;gap:3px;padding:8px;background:#fff;border:1px solid #dce4ef;border-radius:6px;font-size:11px}
.evidence-grid span{overflow-wrap:anywhere}
.source-anchor-details{margin:10px 0;border:1px solid #cbd5e1;border-radius:8px;background:#fff}
.source-anchor-details>summary{background:#eef3fa;color:#1e3a5f;font-weight:700;border-radius:8px}
.source-anchor-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;padding:10px}
.source-anchor{display:flex;flex-direction:column;gap:4px;padding:8px;border:1px solid var(--line);border-radius:6px;text-decoration:none;color:var(--ink);font-size:11px;background:#fff}
.source-anchor b{color:var(--accent)}.source-anchor span{color:var(--muted)}
.source-anchor-caveat{font-size:11px;color:#596579;padding:0 10px 10px;margin:0}
.conflict-banner{margin:12px 0;padding:11px 13px;border:1px solid #d9a441;border-radius:8px;background:#fff7e5;font-size:12px}
.conflict-banner p{margin:6px 0}.conflict-banner ul{margin:6px 0 0;padding-left:20px;overflow-wrap:anywhere}
.context-details{margin:14px 0;border:1px solid #cbd5e1;border-radius:8px;background:#f8fafc}
.context-details>summary{background:#eef3fa;color:#1e3a5f;font-weight:700;border-radius:8px}
.context-body{padding:12px}.context-asof,.context-selection,.context-caveat{font-size:12px;color:#475569}
.context-levels{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:10px 0}
.context-levels>div{display:flex;flex-direction:column;gap:5px;background:#fff;border:1px solid var(--line);border-radius:7px;padding:10px;font-size:12px}
.table-wrap{overflow-x:auto}.context-table{border-collapse:collapse;width:100%;background:#fff;font-size:11px;min-width:780px}
.context-table th,.context-table td{border:1px solid var(--line);padding:6px;text-align:right;white-space:nowrap}
.context-table th:first-child,.context-table td:first-child{text-align:left}
.context-chart{display:block;width:100%;height:auto;background:#fff;border:1px solid var(--line);border-radius:7px;margin-top:8px}
fieldset{border:1px solid var(--line);border-radius:8px;margin:14px 0;padding:12px}legend{font-weight:700;padding:0 6px}
.fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:11px}
.field{display:flex;flex-direction:column;gap:4px}.field label{font-size:12px;font-weight:600;color:#3c4658}
input,select,textarea{width:100%;border:1px solid #cbd3e0;border-radius:6px;padding:8px;background:#fff;color:var(--ink);font:13px Segoe UI,Arial,sans-serif}
textarea{resize:vertical;min-height:58px}
footer{max-width:1600px;margin:10px auto 28px;padding:0 18px;color:var(--muted);font-size:12px}
@media(max-width:850px){.layout{grid-template-columns:1fr}aside{position:static;top:auto}.nav-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.progress{margin-left:0}.source-anchor-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:560px){.fields{grid-template-columns:1fr}.toolbar button{flex:1}.progress{width:100%}.source-anchor-grid{grid-template-columns:1fr}}
</style>
</head>
<body>
<header>
  <h1>Fede B-2026 · Consola de adjudicación manual</h1>
  <div class="sub">Modo local offline | 7 casos prioritarios | 35 campos manuales | contexto HTF causal integrado | Sin etiquetas automaticas</div>
  <div class="toolbar">
    <button class="primary" id="save-btn">Guardar borrador</button>
    <button id="csv-btn">Exportar CSV completado</button>
    <button id="json-btn">Descargar respaldo JSON</button>
    <button id="import-btn">Importar respaldo JSON</button>
    <button class="danger" id="reset-btn">Restablecer borrador</button>
    <input type="file" id="import-file" accept=".json,application/json" hidden>
    <div class="progress">
      <div id="progress-text">0 de 7 adjudicados</div>
      <div class="progress-line"><div class="progress-fill" id="progress-fill"></div></div>
    </div>
    <span id="save-state">Los campos siguen sin decidir hasta que el revisor los complete.</span>
  </div>
</header>
<div class="layout">
  <aside><h2>Casos prioritarios</h2><nav class="nav-list">__NAV_ITEMS__</nav></aside>
  <main>__CASE_CARDS__</main>
</div>
<footer>
  Jerarquía de evidencia: estrategia definitiva de Fede del 27-08-2026 primero; material 2025 solo como contexto secundario. Registrar timestamp de fuente y notas para cada adjudicación final. Los estados inconclusos o que requieren fuente no habilitan backtest.
</footer>
<script type="application/json" id="initial-data">__INITIAL_DATA__</script>
<script>
(function(){
"use strict";
const initial=JSON.parse(document.getElementById("initial-data").textContent);
const headers=initial.headers;
const originalRows=initial.rows.map(function(row){return Object.assign({},row);});
const fields=__FIELDS_JSON__;
const finalStatuses=["adjudicated_valid","adjudicated_invalid"];
const storageKey="fede-b2026-review-console-v3";
let rows=originalRows.map(function(row){return Object.assign({},row);});
function rowByIndex(index){return rows[index];}
function syncControls(){
  document.querySelectorAll("[data-event-index][data-field]").forEach(function(el){
    const row=rowByIndex(Number(el.dataset.eventIndex));
    if(row) el.value=row[el.dataset.field]||"";
  });
  updateProgress();
}
function updateProgress(){
  let done=0;
  rows.forEach(function(row,index){
    const status=row.review_status||"";
    const complete=finalStatuses.indexOf(status)>=0;
    if(complete) done++;
    const badge=document.getElementById("case-status-"+index);
    const nav=document.getElementById("nav-status-"+index);
    if(badge){badge.textContent=status||"Pendiente";badge.classList.toggle("done",complete)}
    if(nav){nav.textContent=status||"Pendiente";nav.classList.toggle("done",complete)}
  });
  document.getElementById("progress-text").textContent=done+" de "+rows.length+" adjudicados";
  document.getElementById("progress-fill").style.width=(rows.length?100*done/rows.length:0)+"%";
}
function saveDraft(showMessage){
  try{
    localStorage.setItem(storageKey,JSON.stringify({schema:initial.schema,rows:rows}));
    document.getElementById("save-state").textContent="Borrador guardado en este navegador.";
    if(showMessage) alert("Borrador guardado. Descarga también el respaldo JSON para conservar una copia independiente.");
    return true;
  }catch(error){
    document.getElementById("save-state").textContent="El navegador no permitió guardar localmente. Descarga el respaldo JSON.";
    if(showMessage) alert("No se pudo guardar en el almacenamiento local. Usa Descargar respaldo JSON.");
    return false;
  }
}
function restoreDraft(){
  try{
    const raw=localStorage.getItem(storageKey);
    if(!raw) return;
    const saved=JSON.parse(raw);
    if(saved.schema!==initial.schema||!Array.isArray(saved.rows)) return;
    const map=new Map(saved.rows.map(function(row){return [row.event_id,row]}));
    rows=rows.map(function(row){
      const savedRow=map.get(row.event_id);
      if(!savedRow) return row;
      fields.forEach(function(field){row[field]=savedRow[field]||""});
      return row;
    });
  }catch(error){
    document.getElementById("save-state").textContent="No se pudo leer el borrador local; puedes importar el JSON.";
  }
}
function csvCell(value){
  const text=String(value==null?"":value);
  return '"'+text.replace(/"/g,'""')+'"';
}
function exportCsv(){
  const lines=[headers.map(csvCell).join(",")];
  rows.forEach(function(row){lines.push(headers.map(function(key){return csvCell(row[key]||"")}).join(","))});
  download("fede_b2026_manual_adjudication_completed.csv","\\ufeff"+lines.join("\\r\\n"),"text/csv;charset=utf-8");
}
function exportJson(){
  const payload={schema:initial.schema,exported_at:new Date().toISOString(),headers:headers,rows:rows};
  download("fede_b2026_manual_adjudication_backup.json",JSON.stringify(payload,null,2),"application/json");
}
function download(name,content,type){
  const blob=new Blob([content],{type:type});
  const url=URL.createObjectURL(blob);
  const a=document.createElement("a");a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();
  setTimeout(function(){URL.revokeObjectURL(url)},1000);
}
document.querySelectorAll("[data-event-index][data-field]").forEach(function(el){
  const handler=function(){
    const index=Number(el.dataset.eventIndex),field=el.dataset.field;
    if(rows[index]) rows[index][field]=el.value;
    updateProgress();saveDraft(false);
  };
  el.addEventListener("input",handler);el.addEventListener("change",handler);
});
document.getElementById("save-btn").addEventListener("click",function(){saveDraft(true)});
document.getElementById("csv-btn").addEventListener("click",exportCsv);
document.getElementById("json-btn").addEventListener("click",exportJson);
document.getElementById("import-btn").addEventListener("click",function(){document.getElementById("import-file").click()});
document.getElementById("import-file").addEventListener("change",function(event){
  const file=event.target.files&&event.target.files[0];if(!file)return;
  const reader=new FileReader();
  reader.onload=function(){
    try{
      const payload=JSON.parse(String(reader.result));
      if(payload.schema!==initial.schema||!Array.isArray(payload.rows)) throw new Error("Formato o versión no compatible");
      const map=new Map(payload.rows.map(function(row){return [row.event_id,row]}));
      rows=originalRows.map(function(row){
        const incoming=map.get(row.event_id);const copy=Object.assign({},row);
        if(incoming) fields.forEach(function(field){copy[field]=incoming[field]||""});
        return copy;
      });
      syncControls();saveDraft(false);alert("Respaldo importado. Revisa los estados y vuelve a exportar el CSV.");
    }catch(error){alert("No se pudo importar: "+error.message)}
    event.target.value="";
  };
  reader.readAsText(file);
});
document.getElementById("reset-btn").addEventListener("click",function(){
  if(!confirm("¿Restablecer todos los campos al contenido original de la plantilla? Descarga un respaldo antes si deseas conservar tus anotaciones.")) return;
  try{localStorage.removeItem(storageKey)}catch(error){}
  rows=originalRows.map(function(row){return Object.assign({},row)});
  syncControls();document.getElementById("save-state").textContent="Borrador restablecido; campos originales restaurados.";
});
restoreDraft();syncControls();
})();
</script>
</body>
</html>
""".replace("__NAV_ITEMS__", "".join(nav_items)).replace("__CASE_CARDS__", "".join(cards)).replace(
        "__INITIAL_DATA__", initial_data
    ).replace("__FIELDS_JSON__", json.dumps(FIELDS))


def generate() -> Path:
    rows, headers = load_template()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    page = build_console_html(rows, headers)
    OUTPUT_HTML.write_text(page, encoding="utf-8")
    evidence = load_event_evidence(ROOT, rows)
    brief = REPORTS / "FEDE_B2026_SEVEN_CASE_EVIDENCE_BRIEF_2026-11-29.md"
    brief.write_text(build_evidence_brief(rows, evidence), encoding="utf-8")
    return OUTPUT_HTML


if __name__ == "__main__":
    output = generate()
    print(f"review_console={output.relative_to(ROOT)}")
    print(f"events={len(load_template()[0])} manual_fields={len(FIELDS)}")
    print("labels_are_not_auto_generated=True")
