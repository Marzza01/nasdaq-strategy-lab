"""Transparent cross-timeframe geometry triage for Fede liquidity-cycle candidates.

This ranks events for human chart review only. It does not adjudicate Fede setups,
infer a Daily Bias, select an entry, or calculate trading performance.
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
QUEUE_DIR = REPORTS / "fede_liquidity_cycle_review_queue"
MATCHES = REPORTS / "fede_liquidity_cycle_sweep_ifvg_matches_132.csv"
QUEUE = QUEUE_DIR / "fede_liquidity_cycle_review_queue_423.csv"
OUT_CSV = QUEUE_DIR / "fede_liquidity_cycle_variant_triage_423.csv"
OUT_JSON = QUEUE_DIR / "fede_liquidity_cycle_variant_triage_summary.json"
OUT_HTML = QUEUE_DIR / "variant_triage.html"
KEYS = ["trading_date", "window", "level_name", "level_price", "_sweep_utc"]
FLAGS = {
    "single_total": "exactly_one_fvg_on_path",
    "single_untouched": "exactly_one_untouched_fvg_on_path",
    "single_not_fully_filled": "exactly_one_not_fully_filled_fvg_on_path",
}
PRIORITY_ORDER = {
    "01_first_or_tied_single_total_fvg": 1,
    "02_first_or_tied_single_untouched_proxy": 2,
    "03_first_or_tied_single_not_fully_filled_proxy": 3,
    "04_first_or_tied_no_single_zone_proxy": 4,
    "05_later_single_total_fvg": 5,
    "06_later_single_untouched_proxy": 6,
    "07_later_single_not_fully_filled_proxy": 7,
    "08_later_no_single_zone_proxy": 8,
}


def _bool_series(series: pd.Series) -> pd.Series:
    if series.dtype == bool:
        return series.fillna(False)
    return series.fillna(False).astype(str).str.lower().isin(["true", "1", "yes"])


def _timeframe_list(group: pd.DataFrame, flag_col: str) -> list[int]:
    mask = _bool_series(group[flag_col])
    return sorted(int(x) for x in group.loc[mask, "ifvg_timeframe_minutes"].dropna().unique())


def _priority_tier(initial: bool, total: bool, untouched: bool, not_fully: bool) -> str:
    if initial:
        if total:
            return "01_first_or_tied_single_total_fvg"
        if untouched:
            return "02_first_or_tied_single_untouched_proxy"
        if not_fully:
            return "03_first_or_tied_single_not_fully_filled_proxy"
        return "04_first_or_tied_no_single_zone_proxy"
    if total:
        return "05_later_single_total_fvg"
    if untouched:
        return "06_later_single_untouched_proxy"
    if not_fully:
        return "07_later_single_not_fully_filled_proxy"
    return "08_later_no_single_zone_proxy"


def build_triage(matches: pd.DataFrame, queue: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    required_match = set(KEYS[:-1] + ["sweep_available_at", "ifvg_available_at",
        "ifvg_timeframe_minutes", "fvg_path_count", "fvg_path_count_untouched",
        "fvg_path_count_not_fully_filled", *FLAGS.values()])
    required_queue = {
        "event_id", "trading_date", "window", "sweep_level_name", "sweep_level_price",
        "sweep_available_at", "priority_bucket", "candidate_rank_in_window",
        "candidate_timeframe_minutes", "timeframe_variant_count",
        "ifvg_available_at", "minutes_sweep_to_ifvg_inversion",
        "minutes_ifvg_created_before_sweep", "candidate_target_name_proxy",
        "candidate_target_distance_points_proxy", "chart_path",
    }
    missing_match = sorted(required_match - set(matches.columns))
    missing_queue = sorted(required_queue - set(queue.columns))
    if missing_match or missing_queue:
        raise ValueError(f"missing match fields={missing_match}; queue fields={missing_queue}")

    m = matches.copy()
    q = queue.copy()
    m["level_price"] = pd.to_numeric(m["level_price"], errors="raise").round(6)
    q["level_price"] = pd.to_numeric(q["sweep_level_price"], errors="raise").round(6)
    m["_sweep_utc"] = pd.to_datetime(m["sweep_available_at"], utc=True, errors="raise")
    q["_sweep_utc"] = pd.to_datetime(q["sweep_available_at"], utc=True, errors="raise")
    q = q.rename(columns={"sweep_level_name": "level_name"})
    join_cols = KEYS
    qmeta = q[join_cols + [
        "event_id", "priority_bucket", "candidate_rank_in_window",
        "candidate_timeframe_minutes", "timeframe_variant_count",
        "minutes_sweep_to_ifvg_inversion",
        "minutes_ifvg_created_before_sweep", "candidate_target_name_proxy",
        "candidate_target_distance_points_proxy", "chart_path",
    ]]
    joined = m.merge(qmeta, on=join_cols, how="left", validate="many_to_one")
    if joined["event_id"].isna().any():
        raise ValueError("one or more timeframe matches do not reconcile to a unique sweep event")
    if joined.duplicated(["event_id", "ifvg_timeframe_minutes"]).any():
        raise ValueError("duplicate event/timeframe variant in source matches")

    rows: list[dict[str, Any]] = []
    for event_id, group in joined.groupby("event_id", sort=False):
        group = group.sort_values(["ifvg_available_at", "ifvg_timeframe_minutes"])
        primary = group.iloc[0]
        actual_variant_count = int(group["ifvg_timeframe_minutes"].nunique())
        if actual_variant_count != int(primary["timeframe_variant_count"]):
            raise ValueError(f"{event_id}: timeframe variant count does not reconcile")
        tfs = {name: _timeframe_list(group, col) for name, col in FLAGS.items()}
        has_total = bool(tfs["single_total"])
        has_untouched = bool(tfs["single_untouched"])
        has_not_fully = bool(tfs["single_not_fully_filled"])
        bucket = str(primary["priority_bucket"])
        initial = bucket in {"first_candidate", "first_candidate_tie"}
        tier = _priority_tier(initial, has_total, has_untouched, has_not_fully)
        variant_evidence = []
        for _, variant in group.iterrows():
            variant_evidence.append({
                "timeframe_minutes": int(variant["ifvg_timeframe_minutes"]),
                "ifvg_available_at": str(variant["ifvg_available_at"]),
                "fvg_path_count": int(variant["fvg_path_count"]),
                "fvg_path_count_untouched": int(variant["fvg_path_count_untouched"]),
                "fvg_path_count_not_fully_filled": int(variant["fvg_path_count_not_fully_filled"]),
                "exactly_one_fvg_on_path": bool(_bool_series(pd.Series([variant["exactly_one_fvg_on_path"]])).iloc[0]),
                "exactly_one_untouched_fvg_on_path": bool(_bool_series(pd.Series([variant["exactly_one_untouched_fvg_on_path"]])).iloc[0]),
                "exactly_one_not_fully_filled_fvg_on_path": bool(_bool_series(pd.Series([variant["exactly_one_not_fully_filled_fvg_on_path"]])).iloc[0]),
            })
        rows.append({
            "event_id": str(event_id),
            "trading_date": str(primary["trading_date"]),
            "window": str(primary["window"]),
            "priority_bucket": bucket,
            "candidate_rank_in_window": int(primary["candidate_rank_in_window"]),
            "review_tier": tier,
            "review_tier_rank": PRIORITY_ORDER[tier],
            "is_first_or_tied_candidate": initial,
            "is_fallback_candidate": not initial,
            "candidate_timeframe_minutes": int(primary["candidate_timeframe_minutes"]),
            "timeframe_variant_count": int(primary["timeframe_variant_count"]),
            "single_total_fvg_timeframes": ",".join(map(str, tfs["single_total"])),
            "single_untouched_fvg_timeframes": ",".join(map(str, tfs["single_untouched"])),
            "single_not_fully_filled_fvg_timeframes": ",".join(map(str, tfs["single_not_fully_filled"])),
            "has_any_single_zone_proxy": bool(has_total or has_untouched or has_not_fully),
            "minutes_sweep_to_ifvg_inversion": float(primary["minutes_sweep_to_ifvg_inversion"]),
            "minutes_ifvg_created_before_sweep": float(primary["minutes_ifvg_created_before_sweep"]),
            "candidate_target_name_proxy": primary["candidate_target_name_proxy"],
            "candidate_target_distance_points_proxy": float(primary["candidate_target_distance_points_proxy"]),
            "ifvg_available_at": str(primary["ifvg_available_at"]),
            "chart_path": str(primary["chart_path"]),
            "timeframe_variant_evidence_json": json.dumps(variant_evidence, separators=(",", ":")),
        })
    result = pd.DataFrame(rows).sort_values(
        ["review_tier_rank", "trading_date", "window", "ifvg_available_at", "event_id"]
    ).reset_index(drop=True)
    if len(result) != len(queue) or result["event_id"].nunique() != len(result):
        raise ValueError("triage must retain exactly one row per unique sweep event")
    if set(result["event_id"]) != set(queue["event_id"]):
        raise ValueError("triage event IDs do not match the 423-event review queue")

    summary = {
        "status": "cross_timeframe_geometry_triage_for_human_review_only",
        "unique_sweep_events": int(len(result)),
        "timeframe_match_rows": int(len(matches)),
        "first_or_tied_candidates": int(result["is_first_or_tied_candidate"].sum()),
        "later_fallback_candidates": int(result["is_fallback_candidate"].sum()),
        "events_with_single_total_fvg_in_any_timeframe": int(result["single_total_fvg_timeframes"].ne("").sum()),
        "events_with_single_untouched_fvg_in_any_timeframe": int(result["single_untouched_fvg_timeframes"].ne("").sum()),
        "events_with_single_not_fully_filled_fvg_in_any_timeframe": int(result["single_not_fully_filled_fvg_timeframes"].ne("").sum()),
        "first_or_tied_with_any_single_zone_proxy": int((result["is_first_or_tied_candidate"] & result["has_any_single_zone_proxy"]).sum()),
        "later_fallback_with_any_single_zone_proxy": int((result["is_fallback_candidate"] & result["has_any_single_zone_proxy"]).sum()),
        "first_or_tied_without_single_zone_proxy": int((result["is_first_or_tied_candidate"] & ~result["has_any_single_zone_proxy"]).sum()),
        "later_fallback_without_single_zone_proxy": int((result["is_fallback_candidate"] & ~result["has_any_single_zone_proxy"]).sum()),
        "review_tier_counts": {str(k): int(v) for k, v in result["review_tier"].value_counts().sort_index().items()},
        "priority_bucket_counts": {str(k): int(v) for k, v in result["priority_bucket"].value_counts().sort_index().items()},
        "geometry_flag_definitions": {
            "single_total_fvg": "exactly_one_fvg_on_path in at least one timeframe variant",
            "single_untouched_fvg": "exactly_one_untouched_fvg_on_path in at least one timeframe variant",
            "single_not_fully_filled_fvg": "exactly_one_not_fully_filled_fvg_on_path in at least one timeframe variant",
        },
        "limitations": [
            "These are geometric engineering proxies, not visual clarity labels or official Fede adjudications.",
            "A timeframe match is an alternative view of the same sweep, never an independent trade.",
            "First/tied candidates are reviewed before later fallbacks; a later event is eligible for review only if earlier candidates in that session are adjudicated invalid.",
            "The strict one-total-FVG proxy is rare and may be overly restrictive; it is a review tier, not a mandatory rejection rule.",
            "No Daily Bias, POI, model, target validity, entry, stop, break-even, take-profit, P&L, fees, slippage or profitability is inferred.",
            "No live trading is authorized.",
        ],
        "outputs": [
            "reports/fede_liquidity_cycle_review_queue/variant_triage.html",
            "reports/fede_liquidity_cycle_review_queue/fede_liquidity_cycle_variant_triage_423.csv",
            "reports/fede_liquidity_cycle_review_queue/fede_liquidity_cycle_variant_triage_summary.json",
        ],
    }
    return result, summary


def write_html(frame: pd.DataFrame, summary: dict[str, Any]) -> None:
    shortlist = frame.loc[frame["has_any_single_zone_proxy"]].copy()
    cards = []
    for row in shortlist.to_dict("records"):
        variants = []
        for field, label in [
            ("single_total_fvg_timeframes", "1 FVG total"),
            ("single_untouched_fvg_timeframes", "1 FVG intacta"),
            ("single_not_fully_filled_fvg_timeframes", "1 FVG no totalmente mitigada"),
        ]:
            if row[field]:
                variants.append(f"<span><b>{label}:</b> {html.escape(str(row[field]))}m</span>")
        bucket_label = {
            "first_candidate": "Primero de la ventana",
            "first_candidate_tie": "Empate inicial",
            "later_candidate": "Alternativa posterior",
        }[row["priority_bucket"]]
        chart = html.escape(str(row["chart_path"]))
        cards.append(f"""
<details class="candidate" data-tier="{row['review_tier']}" data-bucket="{row['priority_bucket']}" data-window="{row['window']}">
 <summary><b>{html.escape(row['trading_date'])}</b><span class="tag">{bucket_label}</span>
 <b>{html.escape(row['window'])}</b><span>{html.escape(str(row['candidate_timeframe_minutes']))}m inicial</span>
 <span>{html.escape(str(row['ifvg_available_at']).split('T')[-1][:5])} ET</span>
 <span>{html.escape(row['review_tier'])}</span></summary>
 <div class="metrics">
  <div><b>Timeframes con geometría favorable</b>{''.join(variants) or '<span>Ninguno</span>'}</div>
  <div><b>Confirmación sweep → IFVG</b><span>{row['minutes_sweep_to_ifvg_inversion']:.1f} min</span></div>
  <div><b>FVG creado antes del sweep (proxy)</b><span>{row['minutes_ifvg_created_before_sweep']:.1f} min</span></div>
  <div><b>Objetivo candidato (proxy)</b><span>{html.escape(str(row['candidate_target_name_proxy']))} · {row['candidate_target_distance_points_proxy']:.2f} puntos</span></div>
 </div>
 <p class="warning">Prioridad geométrica para revisión visual, no aprobación del setup. Confirmar Daily Bias, POI, liquidez externa, modelo, claridad visual y reglas de ejecución en la fuente.</p>
 <img loading="lazy" src="{chart}" alt="Gráfico top-down {html.escape(row['event_id'])}">
 <p class="small">ID: {html.escape(row['event_id'])} · Variantes agrupadas: {row['timeframe_variant_count']}</p>
</details>""")
    html_doc = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fede B-2026 · Triage de variantes IFVG</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f3f4f6;color:#111827;font:15px/1.45 Segoe UI,Arial,sans-serif}}
header,.toolbar,.candidate{{max-width:1450px;margin:16px auto;background:#fff;border:1px solid #d1d5db;border-radius:12px;padding:18px}}
h1{{margin:0 0 8px}}.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px;margin-top:14px}}
.stats div,.metrics div{{background:#f8fafc;border:1px solid #e5e7eb;border-radius:8px;padding:10px}}
.stats b{{display:block;font-size:24px}}.stats span,.metrics span{{display:block;color:#4b5563;font-size:13px;overflow-wrap:anywhere}}
.toolbar{{display:flex;gap:10px;flex-wrap:wrap;position:sticky;top:0;z-index:3}}
input,select{{padding:9px;border:1px solid #9ca3af;border-radius:7px;font:inherit}}input{{min-width:220px;flex:1}}
.candidate{{padding:0;overflow:hidden}}summary{{padding:14px;display:flex;gap:12px;flex-wrap:wrap;align-items:center;cursor:pointer}}
.tag{{padding:3px 8px;border-radius:999px;background:#e5e7eb;font-size:12px}}
.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px;padding:0 14px 12px}}
.candidate img{{display:block;width:100%;height:auto;border-top:1px solid #e5e7eb}}
.warning{{margin:4px 14px 14px;color:#92400e;font-size:13px}}.small{{padding:0 14px;color:#6b7280;font-size:12px}}[hidden]{{display:none!important}}
</style></head><body>
<header><h1>Fede B-2026 · Triage de variantes IFVG</h1>
<p>Se muestran eventos con al menos una variante de timeframe que satisface uno de tres conteos geométricos de FVG. Las variantes se agrupan por sweep y no se cuentan como operaciones independientes.</p>
<p><a href="index.html">Volver a la cola completa de 423 eventos</a> · <a href="fede_liquidity_cycle_variant_triage_423.csv">CSV completo de triage</a></p>
<div class="stats">
 <div><b>{summary['unique_sweep_events']}</b><span>Sweeps únicos examinados</span></div>
 <div><b>{summary['first_or_tied_candidates']}</b><span>Primeros candidatos y empates</span></div>
 <div><b>{summary['first_or_tied_with_any_single_zone_proxy']}</b><span>Prioridad inicial con algún proxy</span></div>
 <div><b>{summary['later_fallback_with_any_single_zone_proxy']}</b><span>Alternativas posteriores con proxy</span></div>
 <div><b>{summary['events_with_single_total_fvg_in_any_timeframe']}</b><span>Eventos con 1 FVG total en algún TF</span></div>
 <div><b>{summary['events_with_single_untouched_fvg_in_any_timeframe']}</b><span>Eventos con 1 FVG intacta en algún TF</span></div>
</div>
<p><b>Orden:</b> primeros candidatos/empates antes que alternativas posteriores. Una alternativa solo se revisa si los anteriores se adjudican inválidos. Los proxies ayudan a priorizar, no descartan ni aprueban setups.</p>
<p class="warning">Los {summary["first_or_tied_without_single_zone_proxy"]} primeros candidatos/empates sin proxy geométrico no están rechazados: siguen en la cola completa y deben revisarse antes de pasar a alternativas posteriores. Esta página solo acelera el primer pase.</p>
<p class="warning">Ningún filtro geométrico sustituye la lectura visual de claridad del FVG, Daily Bias, POI, liquidez externa o el modelo. No es un backtest ni una señal operativa.</p>
</header>
<div class="toolbar">
<input id="search" placeholder="Buscar fecha, ID o nivel">
<select id="bucket"><option value="all">Todos los estados</option><option value="first_candidate">Primero</option><option value="first_candidate_tie">Empate inicial</option><option value="later_candidate">Alternativa posterior</option></select>
<select id="window"><option value="all">Todas las ventanas</option><option value="asia_0800_0930">Asia</option><option value="ny_am_0930_1100">NY AM</option></select>
<select id="tier"><option value="all">Todos los niveles</option>{''.join(f'<option value="{k}">{k}</option>' for k in PRIORITY_ORDER)}</select>
<span id="visible"></span>
</div><main>{''.join(cards)}</main>
<script>
const cards=[...document.querySelectorAll('.candidate')];
const controls=['search','bucket','window','tier'].map(x=>document.getElementById(x));
function apply(){{const [q,b,w,t]=controls.map(x=>x.value.toLowerCase());let n=0;for(const c of cards){{const ok=(!q||c.textContent.toLowerCase().includes(q))&&(b==='all'||c.dataset.bucket===b)&&(w==='all'||c.dataset.window===w)&&(t==='all'||c.dataset.tier===t);c.hidden=!ok;if(ok)n++;}}document.getElementById('visible').textContent=n+' de '+cards.length+' eventos';}}
controls.forEach(x=>x.addEventListener(x.tagName==='INPUT'?'input':'change',apply));apply();
</script></body></html>"""
    OUT_HTML.write_text(html_doc, encoding="utf-8")


def build() -> dict[str, Any]:
    if not MATCHES.is_file() or not QUEUE.is_file():
        raise FileNotFoundError("run the chronological cycle review queue first")
    result, summary = build_triage(pd.read_csv(MATCHES), pd.read_csv(QUEUE))
    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    write_html(result, summary)
    OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def validate() -> dict[str, Any]:
    if not all(p.is_file() for p in (OUT_CSV, OUT_JSON, OUT_HTML)):
        raise FileNotFoundError("variant triage output files missing")
    result = pd.read_csv(OUT_CSV)
    summary = json.loads(OUT_JSON.read_text(encoding="utf-8-sig"))
    source = pd.read_csv(QUEUE)
    if len(result) != 423 or result["event_id"].nunique() != 423:
        raise ValueError("triage must contain all 423 unique sweep events")
    if set(result["event_id"]) != set(source["event_id"]):
        raise ValueError("triage IDs differ from source queue")
    if int(result["has_any_single_zone_proxy"].fillna(False).sum()) != (
        summary["first_or_tied_with_any_single_zone_proxy"] + summary["later_fallback_with_any_single_zone_proxy"]
    ):
        raise ValueError("shortlist counts do not reconcile")
    if int(result["is_first_or_tied_candidate"].fillna(False).sum()) != 122:
        raise ValueError("first/tied candidate count changed")
    if int(result["is_fallback_candidate"].fillna(False).sum()) != 301:
        raise ValueError("later fallback count changed")
    if summary["events_with_single_total_fvg_in_any_timeframe"] != 9:
        raise ValueError("strict single-total-FVG event count differs from source match data")
    if summary["events_with_single_untouched_fvg_in_any_timeframe"] != 101:
        raise ValueError("single-untouched-FVG event count differs from source match data")
    if summary["first_or_tied_without_single_zone_proxy"] != 67:
        raise ValueError("unqualified first/tied candidates must remain in the full review queue")
    return {
        "status": "PASS",
        "events": len(result),
        "first_or_tied": 122,
        "fallback": 301,
        "shortlist_events": int(result["has_any_single_zone_proxy"].fillna(False).sum()),
        "strict_single_total_fvg_events": 9,
        "single_untouched_fvg_events": 101,
        "html_present": OUT_HTML.is_file(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    print(json.dumps(validate() if args.validate_only else build(), indent=2))


if __name__ == "__main__":
    main()
