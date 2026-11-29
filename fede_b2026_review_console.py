"""Build an offline, source-traceable human review console for Fede B-2026."""
from __future__ import annotations

import csv
import html
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
TEMPLATE = REPORTS / "fede_b2026_manual_adjudication_template_7_v2.csv"
OUTPUT_DIR = REPORTS / "fede_b2026_review_console"
OUTPUT_HTML = OUTPUT_DIR / "index.html"
SCHEMA = "fede-b2026-review-console/v1"

FIELDS = [
    "daily_bias", "day_conditions_good", "htf_clarity", "external_liquidity_side",
    "external_liquidity_level", "internal_or_external", "poi_type", "poi_reaction_confirmed",
    "opportunity_model", "single_clear_fvg_on_path", "ifvg_body_close_confirmed",
    "ifvg_timeframe_minutes_verified", "clear_liquidity_target", "target_type_verified",
    "entry_trigger", "entry_timestamp_verified", "stop_reference", "break_even_rule",
    "take_profit_rule", "no_trade_reason", "source_video_timestamp", "reviewer_confidence",
    "reviewer_notes", "review_status"
]

GROUPS = [
    ("Contexto del día y HTF", ["daily_bias", "day_conditions_good", "htf_clarity"]),
    ("Liquidez y POI", ["external_liquidity_side", "external_liquidity_level", "internal_or_external",
                        "poi_type", "poi_reaction_confirmed"]),
    ("Modelo de oportunidad e IFVG", ["opportunity_model", "single_clear_fvg_on_path",
                                       "ifvg_body_close_confirmed", "ifvg_timeframe_minutes_verified",
                                       "clear_liquidity_target", "target_type_verified"]),
    ("Entrada y gestión", ["entry_trigger", "entry_timestamp_verified", "stop_reference",
                           "break_even_rule", "take_profit_rule", "no_trade_reason"]),
    ("Fuente y adjudicación", ["source_video_timestamp", "reviewer_confidence",
                               "reviewer_notes", "review_status"]),
]

LABELS = {
    "daily_bias": "Daily Bias",
    "day_conditions_good": "¿Condiciones del día favorables?",
    "htf_clarity": "Claridad del contexto HTF",
    "external_liquidity_side": "Lado de liquidez externa",
    "external_liquidity_level": "Nivel de liquidez observado",
    "internal_or_external": "Liquidez interna o externa",
    "poi_type": "Tipo de POI",
    "poi_reaction_confirmed": "¿Reacción en POI confirmada?",
    "opportunity_model": "Modelo de oportunidad",
    "single_clear_fvg_on_path": "¿Un único FVG claro en el recorrido?",
    "ifvg_body_close_confirmed": "¿Inversión IFVG confirmada por cierre de cuerpo?",
    "ifvg_timeframe_minutes_verified": "Temporalidad IFVG verificada (minutos)",
    "clear_liquidity_target": "¿Existe objetivo de liquidez claro?",
    "target_type_verified": "Tipo de objetivo verificado",
    "entry_trigger": "Disparador de entrada",
    "entry_timestamp_verified": "¿Timestamp de entrada verificado?",
    "stop_reference": "Referencia del stop",
    "break_even_rule": "Regla de break-even",
    "take_profit_rule": "Regla de take-profit",
    "no_trade_reason": "Motivo de no operar",
    "source_video_timestamp": "Timestamp del video/fuente primaria",
    "reviewer_confidence": "Confianza del revisor",
    "reviewer_notes": "Notas y evidencia visual",
    "review_status": "Estado de adjudicación",
}

CHOICES = {
    "daily_bias": ["bullish", "bearish", "neutral", "unclear"],
    "day_conditions_good": ["yes", "no", "unclear"],
    "htf_clarity": ["clear", "mixed", "unclear"],
    "external_liquidity_side": ["buy_side", "sell_side", "both", "none", "unclear"],
    "internal_or_external": ["internal", "external", "both", "unclear", "not_applicable"],
    "poi_type": ["FVG", "IFVG", "order_block", "breaker", "other", "none", "unclear"],
    "poi_reaction_confirmed": ["yes", "no", "unclear", "not_applicable"],
    "opportunity_model": ["manipulation", "continuation", "pullback", "no_trade", "unclear"],
    "single_clear_fvg_on_path": ["yes", "no", "unclear", "not_applicable"],
    "ifvg_body_close_confirmed": ["yes", "no", "unclear", "not_applicable"],
    "ifvg_timeframe_minutes_verified": ["1", "5", "15", "60", "other", "unclear"],
    "clear_liquidity_target": ["yes", "no", "unclear"],
    "target_type_verified": ["PDH", "PDL", "PWH", "PWL", "Asia_High", "Asia_Low",
                             "London_High", "London_Low", "Session_Pivot", "Other", "Unclear"],
    "entry_timestamp_verified": ["yes", "no", "unclear", "not_applicable"],
    "reviewer_confidence": ["high", "medium", "low", "unclear"],
    "review_status": ["pending", "adjudicated_valid", "adjudicated_invalid", "needs_source", "inconclusive"],
}

TEXTAREA_FIELDS = {
    "external_liquidity_level", "target_type_verified", "entry_trigger", "stop_reference",
    "break_even_rule", "take_profit_rule", "no_trade_reason", "source_video_timestamp", "reviewer_notes",
}


def load_template(path: Path = TEMPLATE) -> tuple[list[dict[str, str]], list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = list(reader.fieldnames or [])
        rows = list(reader)
    required = {"event_id", "chart_path", "status", "bar_count", *FIELDS}
    missing = required - set(headers)
    if missing:
        raise ValueError(f"manual review template missing columns: {sorted(missing)}")
    if not rows:
        raise ValueError("manual review template has no events")
    ids = [row["event_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("manual review event_id values must be unique")
    return rows, headers


def _control(field: str, value: str, event_index: int) -> str:
    safe_value = html.escape(value or "", quote=True)
    label = html.escape(LABELS.get(field, field))
    field_id = f"e{event_index}-{field}"
    common = f'id="{field_id}" data-event-index="{event_index}" data-field="{field}"'
    if field in CHOICES:
        options = ['<option value="">— Sin decidir —</option>']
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

    nav_items = []
    cards = []
    for index, row in enumerate(rows):
        event_id = row["event_id"]
        chart = (root / row["chart_path"]).resolve()
        if not chart.is_file():
            raise FileNotFoundError(f"chart not found for {event_id}: {chart}")
        image_src = os.path.relpath(chart, output_dir.resolve()).replace("\\", "/")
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
        metadata = (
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
            f'<p class="event-id">{safe_event}</p>'
            f'<a class="chart-link" href="{html.escape(image_src, quote=True)}" target="_blank" rel="noopener">Abrir gráfico SVG a tamaño completo</a>'
            f'<img class="chart" src="{html.escape(image_src, quote=True)}" alt="Gráfico de {safe_event}">'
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
fieldset{border:1px solid var(--line);border-radius:8px;margin:14px 0;padding:12px}legend{font-weight:700;padding:0 6px}
.fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:11px}
.field{display:flex;flex-direction:column;gap:4px}.field label{font-size:12px;font-weight:600;color:#3c4658}
input,select,textarea{width:100%;border:1px solid #cbd3e0;border-radius:6px;padding:8px;background:#fff;color:var(--ink);font:13px Segoe UI,Arial,sans-serif}
textarea{resize:vertical;min-height:58px}
footer{max-width:1600px;margin:10px auto 28px;padding:0 18px;color:var(--muted);font-size:12px}
@media(max-width:850px){.layout{grid-template-columns:1fr}aside{position:static;top:auto}.nav-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.progress{margin-left:0}}
@media(max-width:560px){.fields{grid-template-columns:1fr}.toolbar button{flex:1}.progress{width:100%}}
</style>
</head>
<body>
<header>
  <h1>Fede B-2026 · Consola de adjudicación manual</h1>
  <div class="sub">Modo local sin conexión · 7 casos prioritarios · 24 campos manuales · No se generan etiquetas automáticas</div>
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
const storageKey="fede-b2026-review-console-v1";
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
    return OUTPUT_HTML


if __name__ == "__main__":
    output = generate()
    print(f"review_console={output.relative_to(ROOT)}")
    print(f"events={len(load_template()[0])} manual_fields={len(FIELDS)}")
    print("labels_are_not_auto_generated=True")
