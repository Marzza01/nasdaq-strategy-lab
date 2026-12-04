"""Build a chronological, source-traceable review queue for repeated Fede liquidity cycles.

This is a human-review aid, not a signal generator or a trade backtest.
One row represents one unique sweep event; timeframe matches are retained as
alternatives so the same sweep is not counted as multiple independent trades.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
from pathlib import Path
from typing import Any

import pandas as pd

import fede_b2026_visual_review as visual
from fede_b2026_review_schema import FIELDS

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
MATCHES = REPORTS / "fede_liquidity_cycle_sweep_ifvg_matches_132.csv"
FIRST_CANDIDATES = REPORTS / "fede_liquidity_cycle_one_trade_per_window_132.csv"
OUT = REPORTS / "fede_liquidity_cycle_review_queue"
NY = "America/New_York"

METADATA_FIELDS = [
    "event_id", "trading_date", "window", "priority_bucket",
    "candidate_rank_in_window", "candidate_timeframe_minutes",
    "timeframe_variant_count", "timeframe_variants_json",
    "sweep_available_at", "ifvg_created_at", "ifvg_available_at",
    "minutes_sweep_to_ifvg_inversion", "minutes_ifvg_created_before_sweep",
    "sweep_level_name", "sweep_level_price", "sweep_direction",
    "fvg_lower", "fvg_upper", "inversion_close",
    "candidate_target_name_proxy", "candidate_target_price_proxy",
    "candidate_target_distance_points_proxy", "fvg_path_count_geometry",
    "fvg_path_count_untouched_proxy", "exactly_one_untouched_fvg_proxy",
    "is_new_vs_first_reclaim_baseline", "chart_path",
]


def _safe_float(value: Any) -> float | None:
    if value is None or pd.isna(value):
        return None
    return float(value)


def _safe_int(value: Any) -> int | None:
    if value is None or pd.isna(value):
        return None
    return int(value)


def _et_iso(value: Any) -> str:
    ts = pd.Timestamp(value)
    if ts.tzinfo is None:
        raise ValueError(f"timestamp must be timezone-aware: {value}")
    return ts.tz_convert(NY).isoformat()


def _stable_event_id(row: dict[str, Any]) -> str:
    key = "|".join([
        str(row["trading_date"]), str(row["window"]), str(row["level_name"]),
        f"{float(row['level_price']):.6f}", _et_iso(row["sweep_available_at"]),
    ])
    return "LQ-" + hashlib.sha1(key.encode("utf-8")).hexdigest()[:12]


def group_matches_by_sweep(matches: pd.DataFrame) -> pd.DataFrame:
    """Collapse timeframe variants to one unique sweep event, preserving variants."""
    required = {
        "trading_date", "window", "level_name", "level_price",
        "sweep_available_at", "ifvg_available_at", "ifvg_timeframe_minutes",
        "ifvg_created_index", "ifvg_inverted_index", "sweep_direction",
        "fvg_lower", "fvg_upper", "inversion_close",
    }
    missing = sorted(required - set(matches.columns))
    if missing:
        raise ValueError(f"match file missing required columns: {missing}")
    frame = matches.copy()
    frame["_sweep_utc"] = pd.to_datetime(frame["sweep_available_at"], utc=True, errors="raise")
    frame["_ifvg_utc"] = pd.to_datetime(frame["ifvg_available_at"], utc=True, errors="raise")
    if frame[["_sweep_utc", "_ifvg_utc"]].isna().any().any():
        raise ValueError("sweep/IFVG timestamps cannot be null")
    group_cols = [
        "trading_date", "window", "level_name", "level_price", "_sweep_utc",
    ]
    rows: list[dict[str, Any]] = []
    for _, group in frame.groupby(group_cols, sort=True, dropna=False):
        ordered = group.sort_values(
            ["_ifvg_utc", "ifvg_timeframe_minutes", "ifvg_created_index", "ifvg_inverted_index"]
        )
        primary = ordered.iloc[0].to_dict()
        variants = []
        for _, variant in ordered.iterrows():
            variants.append({
                "timeframe_minutes": int(variant["ifvg_timeframe_minutes"]),
                "ifvg_available_at": _et_iso(variant["ifvg_available_at"]),
                "ifvg_created_index": int(variant["ifvg_created_index"]),
                "ifvg_inverted_index": int(variant["ifvg_inverted_index"]),
                "fvg_lower": _safe_float(variant["fvg_lower"]),
                "fvg_upper": _safe_float(variant["fvg_upper"]),
                "inversion_close": _safe_float(variant["inversion_close"]),
                "target_name_proxy": (
                    None if pd.isna(variant.get("candidate_target_name"))
                    else str(variant.get("candidate_target_name"))
                ),
                "target_distance_points_proxy": _safe_float(
                    variant.get("candidate_target_distance_points")
                ),
                "fvg_path_count_geometry": _safe_int(variant.get("fvg_path_count")),
                "fvg_path_count_untouched_proxy": _safe_int(
                    variant.get("fvg_path_count_untouched")
                ),
                "exactly_one_untouched_fvg_proxy": bool(
                    variant.get("exactly_one_untouched_fvg_on_path", False)
                ) if not pd.isna(variant.get("exactly_one_untouched_fvg_on_path", False)) else False,
            })
        row = {
            "event_id": _stable_event_id(primary),
            "trading_date": str(primary["trading_date"]),
            "window": str(primary["window"]),
            "level_name": str(primary["level_name"]),
            "level_price": float(primary["level_price"]),
            "sweep_direction": int(primary["sweep_direction"]),
            "sweep_available_at": _et_iso(primary["sweep_available_at"]),
            "ifvg_available_at": _et_iso(primary["ifvg_available_at"]),
            "candidate_timeframe_minutes": int(primary["ifvg_timeframe_minutes"]),
            "ifvg_created_index": int(primary["ifvg_created_index"]),
            "ifvg_inverted_index": int(primary["ifvg_inverted_index"]),
            "same_bar_close": bool(primary.get("same_bar_close", False)),
            "minutes_after_sweep": float(primary["minutes_after_sweep"]),
            "fvg_lower": float(primary["fvg_lower"]),
            "fvg_upper": float(primary["fvg_upper"]),
            "inversion_close": float(primary["inversion_close"]),
            "candidate_target_name": (
                None if pd.isna(primary.get("candidate_target_name"))
                else str(primary.get("candidate_target_name"))
            ),
            "candidate_target_price": _safe_float(primary.get("candidate_target_price")),
            "candidate_target_distance_points": _safe_float(
                primary.get("candidate_target_distance_points")
            ),
            "fvg_path_count": _safe_int(primary.get("fvg_path_count")),
            "fvg_path_count_untouched": _safe_int(
                primary.get("fvg_path_count_untouched")
            ),
            "fvg_path_count_not_fully_filled": _safe_int(
                primary.get("fvg_path_count_not_fully_filled")
            ),
            "exactly_one_fvg_on_path": bool(primary.get("exactly_one_fvg_on_path", False)),
            "exactly_one_untouched_fvg_on_path": bool(
                primary.get("exactly_one_untouched_fvg_on_path", False)
            ),
            "exactly_one_not_fully_filled_fvg_on_path": bool(
                primary.get("exactly_one_not_fully_filled_fvg_on_path", False)
            ),
            "is_new_vs_first_reclaim_baseline": bool(
                primary.get("is_new_vs_first_reclaim_baseline", False)
            ),
            "timeframe_variant_count": int(ordered["ifvg_timeframe_minutes"].nunique()),
            "timeframe_variants_json": json.dumps(variants, separators=(",", ":")),
        }
        rows.append(row)
    result = pd.DataFrame(rows)
    if result.empty:
        raise ValueError("no sweep groups found in match file")
    if result["event_id"].duplicated().any():
        raise ValueError("stable event IDs are not unique")
    return result.sort_values(
        ["trading_date", "window", "ifvg_available_at", "level_name", "level_price"]
    ).reset_index(drop=True)


def classify_window_priority(groups: pd.DataFrame) -> pd.DataFrame:
    """Keep every candidate; mark first, exact-time tie, or later in its window."""
    frame = groups.copy()
    frame["_ifvg_utc"] = pd.to_datetime(frame["ifvg_available_at"], utc=True)
    frame["priority_bucket"] = ""
    frame["candidate_rank_in_window"] = 0
    tie_windows = 0
    tie_candidates = 0
    first_unique = 0
    for _, indices in frame.groupby(["trading_date", "window"], sort=True).groups.items():
        group = frame.loc[list(indices)].sort_values(
            ["_ifvg_utc", "event_id"]
        )
        unique_times = sorted(group["_ifvg_utc"].unique())
        for rank, timestamp in enumerate(unique_times, start=1):
            same_time = group.loc[group["_ifvg_utc"] == timestamp]
            if rank == 1 and len(same_time) == 1:
                bucket = "first_candidate"
                first_unique += 1
            elif rank == 1:
                bucket = "first_candidate_tie"
                tie_windows += 1
                tie_candidates += len(same_time)
            else:
                bucket = "later_candidate"
            frame.loc[same_time.index, "priority_bucket"] = bucket
            frame.loc[same_time.index, "candidate_rank_in_window"] = rank
    frame = frame.drop(columns=["_ifvg_utc"])
    frame["is_first_candidate_in_window"] = frame["priority_bucket"].isin(
        ["first_candidate", "first_candidate_tie"]
    )
    frame["is_first_candidate_tie"] = frame["priority_bucket"].eq("first_candidate_tie")
    frame.attrs["priority_counts"] = {
        "unique_earliest_candidates": int(first_unique),
        "exact_time_tie_windows": int(tie_windows),
        "exact_time_tie_candidates": int(tie_candidates),
        "later_candidates": int(frame["priority_bucket"].eq("later_candidate").sum()),
    }
    return frame


def build_review_template(groups: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for event in groups.to_dict("records"):
        row = {
            "event_id": event["event_id"],
            "trading_date": event["trading_date"],
            "window": event["window"],
            "priority_bucket": event["priority_bucket"],
            "candidate_rank_in_window": event["candidate_rank_in_window"],
            "candidate_timeframe_minutes": event["candidate_timeframe_minutes"],
            "timeframe_variant_count": event["timeframe_variant_count"],
            "timeframe_variants_json": event["timeframe_variants_json"],
            "sweep_available_at": event["sweep_available_at"],
            "ifvg_created_at": event.get("ifvg_created_at", ""),
            "ifvg_available_at": event["ifvg_available_at"],
            "minutes_sweep_to_ifvg_inversion": event.get("minutes_sweep_to_ifvg_inversion", ""),
            "minutes_ifvg_created_before_sweep": event.get("minutes_ifvg_created_before_sweep", ""),
            "sweep_level_name": event["level_name"],
            "sweep_level_price": event["level_price"],
            "sweep_direction": event["sweep_direction"],
            "fvg_lower": event["fvg_lower"],
            "fvg_upper": event["fvg_upper"],
            "inversion_close": event["inversion_close"],
            "candidate_target_name_proxy": event.get("candidate_target_name") or "",
            "candidate_target_price_proxy": event.get("candidate_target_price"),
            "candidate_target_distance_points_proxy": event.get("candidate_target_distance_points"),
            "fvg_path_count_geometry": event.get("fvg_path_count"),
            "fvg_path_count_untouched_proxy": event.get("fvg_path_count_untouched"),
            "exactly_one_untouched_fvg_proxy": event.get("exactly_one_untouched_fvg_on_path"),
            "is_new_vs_first_reclaim_baseline": event.get("is_new_vs_first_reclaim_baseline"),
            "chart_path": event.get("chart_path", ""),
        }
        row.update({field: "" for field in FIELDS})
        rows.append(row)
    return pd.DataFrame(rows, columns=METADATA_FIELDS + FIELDS)


def _window_label(value: str) -> str:
    return "Asia 08:00–09:30 ET" if value == "asia_0800_0930" else "NY AM 09:30–11:00 ET"


def _write_html(groups: pd.DataFrame, summary: dict[str, Any]) -> None:
    cards = []
    for event in groups.to_dict("records"):
        bucket = event["priority_bucket"]
        label = {
            "first_candidate": "Primero en ventana",
            "first_candidate_tie": "Empate en primera confirmación",
            "later_candidate": "Alternativa posterior",
        }[bucket]
        variant_list = json.loads(event["timeframe_variants_json"])
        variants_text = " · ".join(
            f'{item["timeframe_minutes"]}m @ {html.escape(item["ifvg_available_at"].split("T")[-1][:5])}'
            for item in variant_list
        )
        target = (
            f'{event.get("candidate_target_name") or "sin proxy"} '
            f'({event.get("candidate_target_distance_points") or "n/d"} pt)'
        )
        fvg = (
            f'{event.get("fvg_path_count")} zonas geométricas · '
            f'{event.get("fvg_path_count_untouched")} sin tocar (proxy)'
        )
        filename = event.get("chart_path", "").replace("\\", "/")
        search_text = html.escape(
            f'{event["trading_date"]} {event["window"]} {event["level_name"]} '
            f'{event["level_price"]} {event["ifvg_available_at"]} {variants_text}'
        ).lower()
        cards.append(f"""
<details class="candidate" data-priority="{bucket}" data-window="{event['window']}"
 data-tf="{event['candidate_timeframe_minutes']}" data-search="{search_text}">
 <summary>
  <span class="date">{html.escape(event['trading_date'])}</span>
  <span class="tag {bucket}">{label}</span>
  <b>{html.escape(_window_label(event['window']))}</b>
  <span>{event['candidate_timeframe_minutes']}m</span>
  <span>{html.escape(event['level_name'])} {event['level_price']:.2f}</span>
  <span>{html.escape(event['ifvg_available_at'].split('T')[-1][:5])} ET</span>
 </summary>
 <div class="metrics">
  <div><b>Sweep disponible</b><span>{html.escape(event['sweep_available_at'])}</span></div>
  <div><b>IFVG disponible</b><span>{html.escape(event['ifvg_available_at'])}</span></div>
  <div><b>Variantes IFVG por timeframe</b><span>{variants_text}</span></div>
  <div><b>Objetivo proxy (no confirmado)</b><span>{html.escape(target)}</span></div>
  <div><b>FVG en el recorrido</b><span>{html.escape(fvg)}</span></div>
  <div><b>Antigüedad FVG al sweep</b><span>{event.get('minutes_ifvg_created_before_sweep')} min</span></div>
 </div>
 <p class="warning">Candidato estructural solamente. La prioridad cronológica no adjudica Daily Bias, POI, liquidez externa, modelo ni entrada. Las variantes de timeframe son alternativas del mismo sweep, no operaciones independientes.</p>
 <img loading="lazy" src="{html.escape(filename)}" alt="Contexto top-down {html.escape(event['event_id'])}">
 <p class="small">ID: {html.escape(event['event_id'])}</p>
</details>""")
    html_doc = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fede B-2026 · Cola de revisión de ciclos</title>
<style>
:root{{color-scheme:light}}*{{box-sizing:border-box}}body{{margin:0;background:#f3f4f6;color:#111827;font:15px/1.45 Segoe UI,Arial,sans-serif}}
header,.toolbar,.candidate{{max-width:1500px;margin:16px auto;background:#fff;border:1px solid #d1d5db;border-radius:12px;padding:18px}}
header h1{{margin:0 0 8px}}.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-top:14px}}
.stats div,.metrics div{{background:#f8fafc;border:1px solid #e5e7eb;border-radius:8px;padding:10px}}
.stats b{{display:block;font-size:24px}}.stats span,.metrics span{{display:block;color:#4b5563;font-size:13px;overflow-wrap:anywhere}}
.toolbar{{display:flex;gap:10px;flex-wrap:wrap;position:sticky;top:0;z-index:3}}
input,select{{padding:9px;border:1px solid #9ca3af;border-radius:7px;font:inherit}}input{{min-width:240px;flex:1}}
.candidate{{padding:0;overflow:hidden}}summary{{padding:14px;display:flex;gap:12px;flex-wrap:wrap;align-items:center;cursor:pointer;list-style:none}}
summary::-webkit-details-marker{{display:none}}summary:hover{{background:#f9fafb}}.date{{font-weight:700}}.tag{{padding:3px 8px;border-radius:999px;font-size:12px;background:#e5e7eb}}
.tag.first_candidate{{background:#dbeafe}}.tag.first_candidate_tie{{background:#fef3c7}}.tag.later_candidate{{background:#e5e7eb}}
.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px;padding:0 14px 12px}}
.candidate img{{display:block;width:100%;height:auto;border-top:1px solid #e5e7eb}}
.warning{{margin:4px 14px 14px;color:#92400e;font-size:13px}}.small{{padding:0 14px;color:#6b7280;font-size:12px}}
[hidden]{{display:none!important}}a{{color:#1d4ed8}}.muted{{color:#6b7280}}footer{{max-width:1500px;margin:24px auto;padding:12px;color:#6b7280}}
</style></head><body>
<header>
<h1>Fede B-2026 · Revisión cronológica de sweeps + IFVG</h1>
<p>Cola de investigación de {summary['unique_sweep_events']} sweeps únicos con una o más confirmaciones IFVG. Una tarjeta representa un sweep; las coincidencias 1m/5m/15m se conservan como variantes del mismo evento.</p>
<p><b>Regla de sesión:</b> revisar cronológicamente. Si el primer candidato se adjudica inválido, continuar con el siguiente. Tras una operación válida y su TP o SL, no contar otra operación en esa misma ventana. Los empates exactos se conservan para revisión y no se resuelven automáticamente.</p>
<p><a href="fede_liquidity_cycle_review_template_423.csv">Descargar plantilla de revisión (35 campos manuales)</a> ·
<a href="fede_liquidity_cycle_review_htf_context_423.csv">Descargar contexto HTF causal</a> ·
<a href="fede_liquidity_cycle_review_summary.json">Resumen JSON</a></p>
<div class="stats">
 <div><b>{summary['unique_sweep_events']}</b><span>Sweeps únicos</span></div>
 <div><b>{summary['date_window_groups']}</b><span>Ventanas con candidatos</span></div>
 <div><b>{summary['unique_earliest_candidates']}</b><span>Primer candidato sin empate</span></div>
 <div><b>{summary['exact_time_tie_windows']}</b><span>Ventanas con empate exacto</span></div>
 <div><b>{summary['later_candidates']}</b><span>Alternativas posteriores</span></div>
 <div><b>{summary['charts_generated']}</b><span>Gráficos generados</span></div>
</div>
<p class="muted">No es una lista de operaciones ni un backtest. La edad FVG, el número de zonas y los objetivos PDH/PDL/PWH/PWL son descriptores/proxies; la fuente no fija un límite universal de antigüedad. La claridad visual, POI, liquidez externa, Daily Bias y modelo requieren revisión humana.</p>
</header>
<div class="toolbar">
<input id="search" placeholder="Buscar fecha, nivel, hora o ID">
<select id="priority"><option value="all">Todos los estados</option><option value="first_candidate">Primer candidato único</option><option value="first_candidate_tie">Empates iniciales</option><option value="later_candidate">Alternativas posteriores</option></select>
<select id="window"><option value="all">Todas las ventanas</option><option value="asia_0800_0930">Asia</option><option value="ny_am_0930_1100">NY AM</option></select>
<select id="tf"><option value="all">Todos los timeframes</option><option value="1">1m</option><option value="5">5m</option><option value="15">15m</option></select>
<span id="visible" class="muted"></span>
</div>
<main>{''.join(cards)}</main>
<footer>La prioridad solo indica orden cronológico de confirmación IFVG. No asigna validez, Daily Bias, POI, ni rentabilidad. La plantilla conserva todos los candidatos y las variantes de timeframe.</footer>
<script>
const cards=[...document.querySelectorAll('.candidate')];
const controls=['search','priority','window','tf'].map(id=>document.getElementById(id));
function filterCards(){{
 const [q,p,w,t]=controls.map(x=>x.value.toLowerCase());let n=0;
 for(const c of cards){{
  const ok=(!q||c.dataset.search.includes(q))&&(p==='all'||c.dataset.priority===p)&&(w==='all'||c.dataset.window===w)&&(t==='all'||c.dataset.tf===t);
  c.hidden=!ok;if(ok)n++;
 }}
 document.getElementById('visible').textContent=n+' de '+cards.length+' candidatos';
}}
controls.forEach(x=>x.addEventListener(x.tagName==='INPUT'?'input':'change',filterCards));filterCards();
</script></body></html>"""
    (OUT / "index.html").write_text(html_doc, encoding="utf-8")


def build_queue(limit: int | None = None) -> dict[str, Any]:
    if not MATCHES.is_file() or not FIRST_CANDIDATES.is_file():
        raise FileNotFoundError("cycle match CSVs are missing; run fede_liquidity_event_cycle_audit.py first")
    matches = pd.read_csv(MATCHES)
    groups = group_matches_by_sweep(matches)
    groups = classify_window_priority(groups)
    priority_counts = groups.attrs.get("priority_counts", {})

    # Cross-check the 106 previously reported earliest unique candidates.
    first = pd.read_csv(FIRST_CANDIDATES)
    def keyset(frame: pd.DataFrame, sweep_col: str) -> set[tuple[Any, ...]]:
        return {
            (
                str(row["trading_date"]), str(row["window"]), str(row["level_name"]),
                round(float(row["level_price"]), 6),
                pd.Timestamp(row[sweep_col]).tz_convert("UTC"),
            )
            for _, row in frame.iterrows()
        }
    first_groups = groups.loc[groups["priority_bucket"] == "first_candidate"]
    if keyset(first_groups.rename(columns={"level_name": "level_name"}), "sweep_available_at") != keyset(
        first, "sweep_available_at"
    ):
        raise ValueError("new chronological queue does not reconcile with the previous 106 unique earliest candidates")

    _, candidate_frames, htf_frames, daily = visual.load_source_frames()
    enriched = visual.enrich_event_timing(groups, candidate_frames)
    # enrich_event_timing sees one row per sweep, so restore all timeframe variants.
    variant_counts = groups.set_index("event_id")["timeframe_variant_count"]
    enriched["timeframe_variant_count"] = enriched["event_id"].map(variant_counts).astype(int)
    enriched["multi_timeframe_confirmation_count"] = enriched["timeframe_variant_count"]
    enriched["multi_timeframe_sweep_confirmed"] = enriched["timeframe_variant_count"] > 1

    # Enforce causal HTF context for every candidate before generating any chart.
    context = visual.build_htf_context_matrix(enriched, htf_frames, daily)
    if len(context) != len(enriched):
        raise ValueError("HTF context row count does not match candidate count")
    for _, row in context.iterrows():
        as_of = pd.Timestamp(row["context_as_of_ifvg_available_at"])
        for tf in ("4h", "1h", "15m"):
            count = int(row[f"{tf}_completed_bars_available"])
            for index in range(1, count + 1):
                close = pd.Timestamp(row[f"{tf}_bar_{index}_end"])
                if close > as_of:
                    raise ValueError(f"future {tf} bar leaked into {row['event_id']}")

    OUT.mkdir(parents=True, exist_ok=True)
    charts_dir = OUT / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)
    chart_rows = enriched.head(limit) if limit is not None else enriched
    chart_paths: dict[str, str] = {}
    for _, event in chart_rows.iterrows():
        filename = hashlib.sha1(str(event["event_id"]).encode("utf-8")).hexdigest()[:16] + ".svg"
        (charts_dir / filename).write_text(
            visual.build_event_svg(event, candidate_frames, htf_frames, daily),
            encoding="utf-8",
        )
        chart_paths[str(event["event_id"])] = f"charts/{filename}"
    enriched["chart_path"] = enriched["event_id"].map(chart_paths).fillna("")

    template = build_review_template(enriched)
    template_path = OUT / "fede_liquidity_cycle_review_template_423.csv"
    template.to_csv(template_path, index=False, encoding="utf-8-sig")
    context_path = OUT / "fede_liquidity_cycle_review_htf_context_423.csv"
    context.to_csv(context_path, index=False, encoding="utf-8-sig")

    output_rows = []
    for event in enriched.to_dict("records"):
        row = {field: event.get(field) for field in METADATA_FIELDS}
        row["sweep_level_name"] = event["level_name"]
        row["sweep_level_price"] = event["level_price"]
        row["candidate_target_name_proxy"] = event.get("candidate_target_name") or ""
        row["candidate_target_price_proxy"] = event.get("candidate_target_price")
        row["candidate_target_distance_points_proxy"] = event.get("candidate_target_distance_points")
        row["fvg_path_count_geometry"] = event.get("fvg_path_count")
        row["fvg_path_count_untouched_proxy"] = event.get("fvg_path_count_untouched")
        row["exactly_one_untouched_fvg_proxy"] = event.get("exactly_one_untouched_fvg_on_path")
        row["is_new_vs_first_reclaim_baseline"] = event.get("is_new_vs_first_reclaim_baseline")
        row["chart_path"] = event.get("chart_path", "")
        row["timeframe_variants_json"] = event["timeframe_variants_json"]
        output_rows.append(row)
    queue_path = OUT / "fede_liquidity_cycle_review_queue_423.csv"
    pd.DataFrame(output_rows).to_csv(queue_path, index=False, encoding="utf-8-sig")

    summary = {
        "status": "chronological_human_review_queue_only_not_strategy_backtest",
        "source_sessions": 132,
        "timeframe_match_rows": int(len(matches)),
        "unique_sweep_events": int(len(enriched)),
        "date_window_groups": int(enriched[["trading_date", "window"]].drop_duplicates().shape[0]),
        **priority_counts,
        "first_candidate_tie_candidates": int(priority_counts.get("exact_time_tie_candidates", 0)),
        "timeframe_variant_distribution": {
            str(k): int(v) for k, v in enriched["timeframe_variant_count"].value_counts().sort_index().items()
        },
        "candidate_timeframe_distribution": {
            str(k): int(v) for k, v in enriched["candidate_timeframe_minutes"].value_counts().sort_index().items()
        },
        "exactly_one_untouched_fvg_proxy_count": int(
            enriched.loc[enriched["priority_bucket"] == "first_candidate",
                         "exactly_one_untouched_fvg_on_path"].fillna(False).sum()
        ),
        "first_candidate_count": int((enriched["priority_bucket"] == "first_candidate").sum()),
        "manual_fields_per_candidate": len(FIELDS),
        "manual_fields_all_blank": bool(template[FIELDS].fillna("").eq("").all().all()),
        "chart_count_expected": int(len(enriched)),
        "charts_generated": int(len(chart_paths)),
        "all_htf_context_causal": True,
        "first_candidate_reconciliation": "PASS: unique earliest candidates exactly match the previously reported 106; tied windows are now retained instead of rejected",
        "outputs": [
            "reports/fede_liquidity_cycle_review_queue/index.html",
            "reports/fede_liquidity_cycle_review_queue/fede_liquidity_cycle_review_queue_423.csv",
            "reports/fede_liquidity_cycle_review_queue/fede_liquidity_cycle_review_template_423.csv",
            "reports/fede_liquidity_cycle_review_queue/fede_liquidity_cycle_review_htf_context_423.csv",
            "reports/fede_liquidity_cycle_review_queue/charts/",
        ],
        "limitations": [
            "The first candidate in a window is only the earliest structural sweep/IFVG candidate, not an adjudicated valid trade.",
            "If the first candidate is invalid, later candidates remain available for review; if a valid trade reaches TP or SL, later same-window candidates must not be counted as another trade.",
            "Exact-time ties are retained as alternatives and are not arbitrarily ranked.",
            "Timeframe variants of the same sweep are one candidate group, not independent trades; the reviewer must decide which timeframe, if any, is visually clear.",
            "The geometric FVG counts and touched/untouched labels are engineering proxies, not a mechanical definition of visual clarity.",
            "PDH/PDL/PWH/PWL targets are candidate proxies, not a complete liquidity map or confirmed Fede target.",
            "Daily Bias, day quality, external versus internal liquidity, POI, model sequence, entry, stop, break-even and take-profit remain manual.",
            "No P&L, fees, slippage, fills, broker, live orders or profitability are simulated.",
        ],
        "live_trading_authorized": False,
    }
    summary_path = OUT / "fede_liquidity_cycle_review_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    _write_html(enriched, summary)
    md = [
        "# Fede liquidity-cycle chronological review queue",
        "",
        "Status: human-review aid only; no trades or profitability are inferred.",
        "",
        f"- Timeframe match rows: {len(matches)}",
        f"- Unique sweep events: {len(enriched)}",
        f"- Date/window groups: {summary['date_window_groups']}",
        f"- Unique earliest candidates: {summary['unique_earliest_candidates']}",
        f"- Exact-time tie windows / candidates: {summary['exact_time_tie_windows']} / {summary['first_candidate_tie_candidates']}",
        f"- Later candidates preserved: {summary['later_candidates']}",
        f"- Charts generated: {summary['charts_generated']} / {summary['chart_count_expected']}",
        f"- One untouched FVG geometric proxy among unique earliest candidates: {summary['exactly_one_untouched_fvg_proxy_count']} / {summary['first_candidate_count']}",
        "",
        "## Interpretation",
        "",
        "The previous 106 rows are the unique earliest structural candidate in each date/window where the earliest IFVG confirmation is not tied. They are not 106 trades. Eight exact-time tie windows were previously rejected; this queue keeps all tied candidates visible. All later structural candidates are also retained so a later candidate can be reviewed if earlier candidates are adjudicated invalid. The first valid setup, not the first raw structural event, is what matters for the one-trade-per-window rule.",
        "",
        "All timeframe variants for a sweep are grouped under one event. The chart shows the earliest IFVG confirmation; the CSV and HTML preserve the other timeframe variants and their timestamps/geometry for review.",
        "",
        "The existing 35-field B-2026 review schema is left blank for every candidate. This queue does not auto-fill Daily Bias, model, POI, entry or risk.",
        "",
        "## Files",
        "",
        "- index.html: offline visual queue with search and filters.",
        "- fede_liquidity_cycle_review_queue_423.csv: structural event index.",
        "- fede_liquidity_cycle_review_template_423.csv: metadata plus 35 blank manual adjudication fields.",
        "- fede_liquidity_cycle_review_htf_context_423.csv: causal completed HTF context as of IFVG availability.",
        "- charts/: one top-down chart per unique sweep event.",
        "",
        "Open with ABRIR_REVISION_CICLOS_FEDE.cmd. Review candidates chronologically within each date/window. Do not count a later candidate if an earlier one was valid and its TP or SL ended the session.",
        "",
        "No live trading is authorized.",
    ]
    (OUT / "README.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return summary


def validate_generated_outputs() -> dict[str, Any]:
    """Validate the complete on-disk review pack without rebuilding its charts."""
    summary_path = OUT / "fede_liquidity_cycle_review_summary.json"
    queue_path = OUT / "fede_liquidity_cycle_review_queue_423.csv"
    template_path = OUT / "fede_liquidity_cycle_review_template_423.csv"
    context_path = OUT / "fede_liquidity_cycle_review_htf_context_423.csv"
    for path in (summary_path, queue_path, template_path, context_path):
        if not path.is_file():
            raise FileNotFoundError(f"review queue output missing: {path}")
    summary = json.loads(summary_path.read_text(encoding="utf-8-sig"))
    queue = pd.read_csv(queue_path)
    template = pd.read_csv(template_path)
    context = pd.read_csv(context_path)
    expected = int(summary["unique_sweep_events"])
    if expected != 423 or len(queue) != expected or len(template) != expected or len(context) != expected:
        raise ValueError("queue/template/context row counts do not reconcile to 423")
    if queue["event_id"].duplicated().any() or template["event_id"].duplicated().any():
        raise ValueError("duplicate event IDs in generated review pack")
    if set(queue["event_id"]) != set(template["event_id"]) or set(queue["event_id"]) != set(context["event_id"]):
        raise ValueError("queue, template and HTF context event IDs do not match")
    missing_fields = sorted(set(METADATA_FIELDS + FIELDS) - set(template.columns))
    if missing_fields:
        raise ValueError(f"review template is missing fields: {missing_fields}")
    if not template[FIELDS].astype(object).fillna("").astype(str).apply(
        lambda column: column.str.strip().eq("")
    ).all().all():
        raise ValueError("manual adjudication fields must remain blank in the generated template")
    chart_paths = template["chart_path"].fillna("").astype(str).tolist()
    if any(not path for path in chart_paths):
        raise ValueError("one or more review rows have no chart path")
    missing_charts = [path for path in chart_paths if not (OUT / path).is_file()]
    if missing_charts:
        raise FileNotFoundError(f"{len(missing_charts)} chart files are missing")
    for row in template.to_dict("records"):
        variants = json.loads(row["timeframe_variants_json"])
        if len(variants) != int(row["timeframe_variant_count"]):
            raise ValueError(f"{row['event_id']}: timeframe variant count mismatch")
    for row in context.to_dict("records"):
        as_of = pd.Timestamp(row["context_as_of_ifvg_available_at"])
        for timeframe in ("4h", "1h", "15m"):
            count = int(row.get(f"{timeframe}_completed_bars_available", 0) or 0)
            for index in range(1, count + 1):
                raw_close = row.get(f"{timeframe}_bar_{index}_end")
                if raw_close is None or pd.isna(raw_close):
                    raise ValueError(f"{row['event_id']}: missing {timeframe} close timestamp")
                if pd.Timestamp(raw_close) > as_of:
                    raise ValueError(f"{row['event_id']}: future {timeframe} bar detected")
    chart_count = len(list((OUT / "charts").glob("*.svg")))
    if chart_count != expected or int(summary.get("charts_generated", -1)) != expected:
        raise ValueError(f"expected {expected} charts, found {chart_count}")
    if int(summary.get("manual_fields_per_candidate", -1)) != len(FIELDS):
        raise ValueError("manual field count differs from the shared B-2026 schema")
    return {
        "status": "PASS",
        "unique_sweep_events": expected,
        "template_rows": len(template),
        "htf_context_rows": len(context),
        "charts": chart_count,
        "manual_fields_per_candidate": len(FIELDS),
        "manual_fields_all_blank": True,
        "all_htf_context_causal": True,
        "timeframe_variants_reconciled": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None, help="Generate only the first N charts (smoke test)")
    parser.add_argument("--validate-only", action="store_true", help="Validate the generated pack without rebuilding")
    args = parser.parse_args()
    if args.validate_only:
        print(json.dumps(validate_generated_outputs(), indent=2))
        return
    summary = build_queue(args.limit)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
