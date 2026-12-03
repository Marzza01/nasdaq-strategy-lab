"""Causal full-window review; no inferred model selection or trade."""
from pathlib import Path
from html import escape
import json
import pandas as pd

from fede_full_session_data import load_symbol
from fede_b2026_chart_review_v2 import svg_chart, validate_event_chronology
from fede_b2026_priority_chronology_audit import parse_ts, WINDOWS

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
OUT = REPORTS / "fede_b2026_window_sequence_review"


def window_history(minute, event, chronology):
    validate_event_chronology(event, chronology)
    cutoff = parse_ts(event.ifvg_available_at)
    clock_start, clock_end = WINDOWS[event.window]
    start = pd.Timestamp.combine(pd.Timestamp(event.trading_date).date(), clock_start).tz_localize("America/New_York")
    end = pd.Timestamp.combine(pd.Timestamp(event.trading_date).date(), clock_end).tz_localize("America/New_York")
    if not start < cutoff <= end:
        raise ValueError("decision outside selected window")
    bars = minute.loc[(minute.timestamp_local >= start) & (minute.timestamp_local < cutoff)].copy()
    bars = bars.sort_values("timestamp_local")
    if not pd.DatetimeIndex(bars.timestamp_local).equals(pd.date_range(start, cutoff, freq="min", inclusive="left")):
        raise ValueError("incomplete window history")
    if float(bars.iloc[-1].close) != float(event.inversion_close):
        raise ValueError("window decision close mismatch")
    return start, cutoff, bars


def earlier_candidates(events, event, start, cutoff):
    """Archive presence only, never evidence of absence of a valid model."""
    subset = events[(events.trading_date.astype(str) == str(event.trading_date)) &
                    (events.window == event.window)].copy()
    subset["_available"] = subset.ifvg_available_at.map(parse_ts)
    subset = subset[(subset._available >= start) & (subset._available < cutoff)].sort_values("_available")
    fields = ["event_id", "ifvg_available_at", "candidate_timeframe_minutes", "level_name",
              "level_price", "sweep_available_at", "inversion_close", "visual_review_priority"]
    return subset[fields].to_dict("records")


def evidence(minute, events, event, chronology):
    start, cutoff, bars = window_history(minute, event, chronology)
    pen = parse_ts(chronology["penetration_available_at_et"])
    pre = bars[bars.timestamp_local < pen - pd.Timedelta(minutes=1)]
    earlier = earlier_candidates(events, event, start, cutoff)
    row = dict(event_id=event.event_id, start=start.isoformat(), cutoff=cutoff.isoformat(),
               minutes=len(bars), opening=float(bars.iloc[0].open),
               low=float(bars.low.min()), high=float(bars.high.max()), close=float(bars.iloc[-1].close),
               penetration=pen.isoformat(), penetration_before_window=bool(pen <= start),
               pre_pen_low=float(pre.low.min()) if len(pre) else None,
               pre_pen_high=float(pre.high.max()) if len(pre) else None,
               earlier_archived_candidates=earlier,
               model_classification="pending_source_review", eligible_for_trade_signal=False,
               eligible_for_backtest=False)
    return row, svg_chart(event, bars, chronology=chronology, bar_minutes=1)


def render(row, chart, alternate=None):
    prior = "".join(f"<li>{escape(x['ifvg_available_at'])} | {escape(x['event_id'])} | {escape(x['visual_review_priority'])}</li>"
                    for x in row["earlier_archived_candidates"])
    prior = prior or "<li>Ninguno en el archivo; esto no demuestra ausencia de una oportunidad valida.</li>"
    alt = f'<p><a href="{escape(alternate)}">Variante posterior: abrir despues de evaluar la primaria</a></p>' if alternate else ""
    return (f"<article><h2>{escape(row['event_id'])}</h2>"
            f"<p>{row['minutes']} velas de 1m; apertura {row['opening']:.2f}; maximo {row['high']:.2f}; minimo {row['low']:.2f}; cierre {row['close']:.2f}.</p>"
            f'<img src="{escape(chart)}" alt="Ventana completa al IFVG">'
            "<h3>Candidatos estructurales anteriores en la misma ventana (no operaciones)</h3>"
            f"<ul>{prior}</ul><p>Modelo 1: verificar manipulacion de apertura. Modelo 2: documentar ausencia de Modelo 1, expansion, retroceso y POI. Modelo 3: documentar ausencia de 1 y 2; sigue sin especificacion suficiente.</p>"
            "<p>Sin etiquetas automaticas. La prioridad no se decide por la hora ni por el conteo de candidatos archivados.</p>" + alt + "</article>")


def page(cards):
    return """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fede - secuencia desde apertura</title><style>body{font:16px/1.5 Arial,sans-serif;background:#f5f6f8;color:#172033;margin:24px}main{max-width:1400px;margin:auto}article{background:white;padding:20px;margin:20px 0;border:1px solid #ddd;border-radius:8px}img{width:100%;height:auto}h2{overflow-wrap:anywhere}</style><main><h1>Fede B-2026: secuencia desde apertura hasta IFVG</h1><p>Solo velas cerradas disponibles en la decision. Los candidatos anteriores provienen del archivo estructural de 132 sesiones, que no es un registro exhaustivo de oportunidades validas. No se muestran resultados posteriores ni se adjudican modelos.</p>""" + "".join(cards) + "</main></html>"


def main():
    packet = pd.read_csv(REPORTS / "fede_b2026_manual_adjudication_packet_6_unique_2026-11-30.csv")
    events = pd.read_csv(REPORTS / "fede_b2026_event_review_candidates_132.csv")
    chronology = pd.read_csv(REPORTS / "fede_b2026_priority_chronology_audit_2026-11-30.csv").set_index("event_id", drop=False)
    if events.event_id.duplicated().any() or not chronology.index.is_unique or len(packet) != 6:
        raise ValueError("invalid source identities")
    minute, _ = load_symbol("MNQ")
    OUT.mkdir(exist_ok=True)
    cards, rows = [], []
    for group in packet.sort_values(["review_rank", "trading_date"]).itertuples():
        ids = group.source_event_ids.split(";")
        if group.event_id not in ids:
            raise ValueError("primary missing")
        primary, alt = None, None
        for eid in sorted(ids, key=lambda x: x != group.event_id):
            event = events.loc[events.event_id == eid].iloc[0]
            row, chart = evidence(minute, events, event, chronology.loc[eid].to_dict())
            name = eid.replace("|", "_") + ".svg"
            (OUT / name).write_text(chart, encoding="utf-8")
            rows.append(row)
            if eid == group.event_id:
                primary = (row, name)
            else:
                alt = "variant_" + str(group.trading_date) + ".html"
                (OUT / alt).write_text(page([render(row, name)]), encoding="utf-8")
        cards.append(render(*primary, alternate=alt))
    if len(rows) != 7 or len({r["event_id"] for r in rows}) != 7:
        raise ValueError("unexpected variant coverage")
    (OUT / "index.html").write_text(page(cards), encoding="utf-8")
    (OUT / "evidence.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    for r in rows:
        print(r["event_id"], r["minutes"], len(r["earlier_archived_candidates"]))
    print("6 primary, 1 alternate; all charts end at their IFVG")


if __name__ == "__main__":
    main()
