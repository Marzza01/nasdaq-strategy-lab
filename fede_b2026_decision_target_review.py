"""Decision-only target evidence for six manual review cases; no trade labels."""
from html import escape
from pathlib import Path
import json
import os
import pandas as pd

from fede_b2026_full_session_targets import candidate_levels
from fede_b2026_decision_mitigation_audit import compare_path
from fede_full_session_data import load_symbol, session_open_for

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
OUT = REPORTS / "fede_b2026_decision_target_review"


def build_evidence(event, minute, history):
    cutoff = pd.Timestamp(event.ifvg_available_at)
    if cutoff.tzinfo is None:
        raise ValueError("naive decision time")
    cutoff = cutoff.tz_convert("America/New_York")
    start = session_open_for(pd.Timestamp(event.trading_date).date())
    past = minute.loc[(minute.timestamp_local >= start) & (minute.timestamp_local < cutoff)].copy()
    expected = pd.date_range(start, cutoff, freq="min", inclusive="left")
    if not pd.DatetimeIndex(past.timestamp_local).equals(expected):
        raise ValueError("incomplete minute history")
    if float(past.close.iloc[-1]) != float(event.inversion_close):
        raise ValueError("decision close mismatch")
    context_time = pd.Timestamp(event.context_available_at)
    if pd.isna(context_time) or context_time.tzinfo is None or context_time > cutoff:
        raise ValueError("missing, naive or future context")
    if (pd.Timestamp(history.decision_et) != cutoff or float(history.decision_close) != float(event.inversion_close)
            or float(history.target_price) != float(event.candidate_target_price)
            or str(history.target_proxy) != str(event.candidate_target_name)):
        raise ValueError("liquidity history identity mismatch")
    levels = {}
    paths = {}
    closed = past.set_index("timestamp_local")
    tf = int(event.candidate_timeframe_minutes)
    for width in (2, 1):
        selected, _, post = candidate_levels(event, past, pivot_width=width, decision_only=True)
        if not post.empty:
            raise ValueError("future data passed to target selector")
        levels[width] = selected
        if selected:
            paths[width] = compare_path(closed, tf, selected[0]["target_proxy_price"])
    return {"event_id": event.event_id, "decision": cutoff.isoformat(), "tf": tf,
            "close": float(event.inversion_close), "original": float(event.candidate_target_price),
            "original_name": event.candidate_target_name,
            "original_reached": int(history.target_reached_minutes_through_decision),
            "prior_beyond": int(history.prior_strict_beyond_minutes),
            "reclaim_beyond": int(history.post_reclaim_close_beyond_minutes),
            "levels": levels, "paths": paths,
            "original_path": compare_path(closed, tf, float(event.candidate_target_price))}


def render_case(evidence, chart, secondary_link=None):
    e = evidence
    def counts(path):
        return f"{path[0]} / {path[3]} / {path[5]}"
    def fmt(price):
        return f"{price:,.2f}"
    blocks = []
    for width in (2, 1):
        levels = e["levels"][width]
        table = "".join(f"<tr><td>{escape(x['target_proxy_type'])}</td><td>{fmt(x['target_proxy_price'])}</td><td>{fmt(x['target_proxy_distance_points'])}</td><td>{escape(x['target_proxy_source'])}</td></tr>" for x in levels)
        nearest = f"{fmt(levels[0]['target_proxy_price'])}; trayectoria {e['tf']}m: {counts(e['paths'][width])}" if levels else "Sin candidatos"
        blocks.append(f"<h3>Pivote {width}x{width} - {len(levels)} alternativas</h3><p>Mas cercano (proxy): {nearest}</p><details><summary>Ver todos los niveles y su procedencia</summary><table><tr><th>Tipo</th><th>Precio</th><th>Distancia (pts)</th><th>Fuente (inicio de vela o contexto previo)</th></tr>{table}</table></details>")
    link = f'<p><a href="{escape(secondary_link, quote=True)}">Abrir variante posterior solo despues de registrar la evaluacion primaria</a></p>' if secondary_link else ""
    return (f"<article><h2>{escape(e['event_id'])}</h2><p>Decision: {escape(e['decision'])}; cierre: {fmt(e['close'])}</p>"
            f"<p>Objetivo original (no validado): {escape(e['original_name'])} {fmt(e['original'])}; minutos alcanzado antes de decision: {e['original_reached']}; trayectoria {e['tf']}m: {counts(e['original_path'])}</p>"
            f"<p>Minutos previos mas alla del nivel barrido: {e['prior_beyond']}; cierres posteriores al reclaim mas alla del nivel: {e['reclaim_beyond']}</p>"
            f'<img src="{escape(chart, quote=True)}" alt="Grafico causal hasta IFVG">'
            + "".join(blocks) + "<p>Pendiente: identificar liquidez externa, POI, modelo, sesgo y objetivo real. Ningun conteo adjudica claridad visual.</p>" + link + "</article>")


def document(cards):
    return """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Fede - objetivos al IFVG</title><style>body{font:16px/1.5 Arial,sans-serif;margin:24px;background:#f5f6f8;color:#18202b}main{max-width:1250px;margin:auto}article{background:white;padding:20px;border:1px solid #ccd4dc;border-radius:8px;margin:24px 0}img{width:100%;height:auto}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:7px;border-bottom:1px solid #ddd;text-align:left}summary{cursor:pointer}h2{overflow-wrap:anywhere}</style><main><h1>Fede B-2026: objetivos disponibles al IFVG</h1><p>Solo informacion disponible al cierre de cada IFVG. Los pivotes 2x2 y 1x1 son heuristicas independientes; un nivel semanal puede haber sido atravesado en sesiones anteriores. Trayectoria = FVG geometricos / sin tocar / sin llenar completamente, con mitigacion observada hasta la decision. No son reglas oficiales de Fede. No se muestran resultados futuros, entradas, P&amp;L ni adjudicaciones.</p>""" + "".join(cards) + "</main></html>"


def main():
    packet = pd.read_csv(REPORTS / "fede_b2026_manual_adjudication_packet_6_unique_2026-11-30.csv")
    events = pd.read_csv(REPORTS / "fede_b2026_event_review_candidates_132.csv").set_index("event_id", drop=False)
    charts = pd.read_csv(REPORTS / "fede_b2026_priority_chart_index_v2.csv").set_index("event_id")
    history = pd.read_csv(REPORTS / "fede_b2026_liquidity_history_audit_2026-12-03.csv").set_index("event_id")
    archive = {w: pd.read_csv(REPORTS / ("fede_b2026_full_session_target_research" + ("_1x1" if w == 1 else "") + "_132.csv")).set_index("event_id") for w in (2, 1)}
    minute, _ = load_symbol("MNQ")
    minute["_utc"] = minute.timestamp_utc
    if len(packet) != 6 or not all(x.index.is_unique for x in [events, charts, history, *archive.values()]):
        raise ValueError("invalid source identities")
    OUT.mkdir(exist_ok=True)
    cards, rows, secondary_pages = [], [], []
    for group in packet.sort_values(["review_rank", "trading_date"]).itertuples():
        ids = group.source_event_ids.split(";")
        if group.event_id not in ids:
            raise ValueError("missing primary variant")
        primary = None
        link = None
        for eid in sorted(ids, key=lambda x: x != group.event_id):
            e = build_evidence(events.loc[eid], minute, history.loc[eid])
            for width in (2, 1):
                if e["levels"][width] != json.loads(archive[width].loc[eid, "all_candidate_levels"]):
                    raise ValueError(f"{eid}: reconstructed targets disagree with archive {width}x{width}")
            if pd.Timestamp(charts.loc[eid, "ifvg_available_at_et"]) != pd.Timestamp(e["decision"]):
                raise ValueError("chart decision mismatch")
            chart = ROOT / charts.loc[eid, "decision_chart_path"]
            if not chart.is_file():
                raise FileNotFoundError(chart)
            rel = os.path.relpath(chart, OUT).replace(chr(92), "/")
            rows.append(e)
            if eid == group.event_id:
                primary = (e, rel)
            else:
                link = "variant_" + str(e["tf"]) + "m_" + str(group.trading_date) + ".html"
                secondary_pages.append((link, document([render_case(e, rel)])))
        cards.append(render_case(*primary, secondary_link=link))
    if len(rows) != 7 or len(secondary_pages) != 1:
        raise ValueError("unexpected variant count")
    (OUT / "index.html").write_text(document(cards), encoding="utf-8")
    for name, page in secondary_pages:
        (OUT / name).write_text(page, encoding="utf-8")
    (OUT / "evidence.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("14/14 target lists reproduced from decision-only bars; 6 primary cases, 1 separate later variant")
    for e in rows:
        print(e["event_id"][:10], e["tf"], [e["levels"][w][0]["target_proxy_price"] for w in (2,1)], e["original_path"], e["paths"])


if __name__ == "__main__":
    main()
