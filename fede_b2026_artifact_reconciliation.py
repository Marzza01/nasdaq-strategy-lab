"""Cross-artifact integrity audit for the six Fede B-2026 priority events.

This reconciles existing evidence only. It does not interpret charts, assign
Daily Bias, create trades, or authorize P&L/backtesting.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from fede_b2026_manual_adjudication_packet import MANUAL_DECISION_FIELDS, OUT_CSV as PACKET
from fede_b2026_priority_chronology_audit import parse_ts, window_for

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
DATE = "2026-12-01"
FILES = {
    "packet": PACKET,
    "context": REPORTS / "fede_b2026_priority_event_time_context_2026-11-30.csv",
    "path": REPORTS / "fede_b2026_priority_execution_path_audit_2026-11-30.csv",
    "chronology": REPORTS / "fede_b2026_priority_chronology_audit_2026-11-30.csv",
    "bias": REPORTS / "fede_daily_bias_review_264.csv",
}
OUT_CSV = REPORTS / f"fede_b2026_artifact_reconciliation_{DATE}.csv"
OUT_JSON = REPORTS / f"fede_b2026_artifact_reconciliation_{DATE}.json"
OUT_MD = ROOT / f"FEDE_B2026_ARTIFACT_RECONCILIATION_{DATE}.md"


def present(value) -> bool:
    return pd.notna(value) and str(value).strip() != ""


def build_report(files=None):
    """Build the reconciliation from the configured artifacts or test fixtures."""
    files = FILES if files is None else files
    context = pd.read_csv(files["context"])
    path = pd.read_csv(files["path"])
    chronology = pd.read_csv(files["chronology"])
    bias = pd.read_csv(files["bias"])
    packet = pd.read_csv(files["packet"], dtype=str, keep_default_na=False)
    if packet[MANUAL_DECISION_FIELDS].apply(lambda col: col.str.strip().ne("")).any().any():
        raise ValueError("manual decision fields populated in the blank review packet")
    if len(packet) != 6 or packet.event_id.duplicated().any() or set(packet.event_id) != set(context.event_id):
        raise ValueError("packet and context primary events differ")
    owners = {}
    for event in packet.itertuples():
        variants = event.source_event_ids.split(";")
        if event.event_id not in variants:
            raise ValueError(f"{event.event_id}: primary missing from packet variants")
        for variant in variants:
            if not variant or variant in owners:
                raise ValueError(f"invalid or duplicate packet variant: {variant}")
            owners[variant] = event.event_id
    for frame in (chronology, path):
        if len(owners) != 7 or frame.event_id.duplicated().any() or set(frame.event_id) != set(owners):
            raise ValueError("variant coverage differs from the seven packet references")
    chron_by_id = chronology.set_index("event_id")
    for variant in path.itertuples():
        source = chron_by_id.loc[variant.event_id]
        if variant.primary_review_event_id != owners[variant.event_id]:
            raise ValueError(f"{variant.event_id}: variant owner differs from packet")
        for clock in ("penetration", "reclaim", "ifvg"):
            column = f"{clock}_available_at_et"
            if getattr(variant, column) != source[column]:
                raise ValueError(f"{variant.event_id}: {clock}_timestamp_matches failed")
        times = [parse_ts(source[f"{clock}_available_at_et"]) for clock in ("penetration", "reclaim", "ifvg")]
        if not times[0] <= times[1] <= times[2]:
            raise ValueError(f"{variant.event_id}: invalid penetration/reclaim/IFVG chronology")
        if (str(variant.manual_adjudication_required).lower() != "true"
                or any(str(flag).lower() != "false" for flag in
                       (variant.trade_signal_created, variant.backtest_trade_created, variant.live_trading_authorized,
                        source.eligible_for_trade_signal, source.eligible_for_backtest))):
            raise ValueError(f"{variant.event_id}: inconsistent review-only state")

    primary = path[path["is_primary_review_variant"].astype(str).str.lower() == "true"].copy()
    if len(context) != 6 or len(primary) != 6:
        raise ValueError("Expected exactly six unique contexts and six primary path variants")
    if context["event_id"].duplicated().any() or primary["event_id"].duplicated().any():
        raise ValueError("Duplicate event_id in unique-event artifacts")

    rows = []
    for c in context.to_dict("records"):
        event_id = c["event_id"]
        p = primary[primary["event_id"] == event_id]
        ch = chronology[chronology["event_id"] == event_id]
        if len(p) != 1 or len(ch) != 1:
            raise ValueError(f"{event_id}: expected one primary path and one chronology row")
        p, ch = p.iloc[0].to_dict(), ch.iloc[0].to_dict()
        b = bias[
            (bias["trading_date"].astype(str) == str(c["trading_date"]))
            & (bias["window"].astype(str) == str(c["candidate_window"]))
        ]
        if len(b) != 1:
            raise ValueError(f"{event_id}: expected one Daily Bias row for date/window")
        b = b.iloc[0].to_dict()
        cutoff = parse_ts(c["ifvg_available_at_et"])
        snapshots_causal = all(
            str(c[f"tf_{tf}m_entry_complete"]).lower() == "true"
            and parse_ts(c[f"tf_{tf}m_entry_timestamp"]) <= parse_ts(c[f"tf_{tf}m_entry_actual_last_timestamp"])
            < parse_ts(c[f"tf_{tf}m_entry_bucket_end"]) <= cutoff
            for tf in (15, 60, 240)
        )
        penetration_window = window_for(c["penetration_available_at_et"])
        same_window = penetration_window == c["candidate_window"] == window_for(cutoff)

        checks = {
            "penetration_timestamp_matches": c["penetration_available_at_et"] == p["penetration_available_at_et"] == ch["penetration_available_at_et"],
            "ifvg_timestamp_matches": c["ifvg_available_at_et"] == p["ifvg_available_at_et"] == ch["ifvg_available_at_et"],
            "candidate_window_matches": (c["candidate_window"] == ch["candidate_window"]
                                         and penetration_window == c["penetration_window"] == ch["penetration_window"] == p["penetration_window"]
                                         and str(p["sweep_and_ifvg_same_window"]).lower() == str(same_window).lower()),
            "daily_context_complete": str(c["prev_day_complete"]).lower() == "true" and str(c["prev_week_complete"]).lower() == "true" and str(b["prewindow_context_status"]) == "complete",
            "entry_htf_snapshots_causal": str(c["all_entry_time_bars_precede_ifvg"]).lower() == "true" and snapshots_causal,
            "daily_bias_unadjudicated": not present(b["daily_bias_annotation"]) and str(b["bias_label_status"]) == "not_classified",
            "manual_review_still_required": str(p["manual_adjudication_required"]).lower() == "true" and str(c["manual_review_required"]).lower() == "true",
            "no_trade_or_backtest_created": str(p["trade_signal_created"]).lower() == "false" and str(p["backtest_trade_created"]).lower() == "false" and str(c["eligible_for_trade_signal"]).lower() == "false" and str(c["eligible_for_backtest"]).lower() == "false",
        }
        if not all(checks.values()):
            failed = [k for k, v in checks.items() if not v]
            raise ValueError(f"{event_id}: reconciliation check failed: {failed}")

        rows.append({
            "event_id": event_id,
            "trading_date": c["trading_date"],
            "candidate_window": c["candidate_window"],
            "penetration_window": c["penetration_window"],
            "ifvg_timeframe_minutes": c["ifvg_timeframe_minutes"],
            "penetration_available_at_et": c["penetration_available_at_et"],
            "reclaim_available_at_et": p["reclaim_available_at_et"],
            "ifvg_available_at_et": c["ifvg_available_at_et"],
            "sweep_and_ifvg_same_window": same_window,
            "chronology_class": ch["chronology_class"],
            "fvg_relation_to_reclaim": ch["fvg_relation_to_reclaim"],
            "prewindow_context_status": b["prewindow_context_status"],
            "entry_htf_causal": checks["entry_htf_snapshots_causal"],
            "daily_bias_status": b["bias_label_status"],
            "manual_review_required": True,
            "window_review_flag": "" if same_window else "penetration_outside_candidate_window",
            "chronology_review_flag": "same_bar_reclaim_and_fvg_after_reclaim" if ch["chronology_class"] == "same_window_same_bar_reclaim" and ch["fvg_relation_to_reclaim"] == "fvg_created_after_reclaim" else "",
            "checks_passed": sum(checks.values()),
            "checks_total": len(checks),
        })

    result = pd.DataFrame(rows).sort_values("trading_date").reset_index(drop=True)
    summary = {
        "status": "cross_artifact_reconciliation_passed_manual_review_only",
        "as_of": DATE,
        "unique_events_reconciled": len(result),
        "primary_path_variants": len(primary),
        "alternative_timeframe_variants_not_counted_as_new_events": int(len(path) - len(primary)),
        "all_cross_artifact_checks_passed": True,
        "checks_per_event": 8,
        "total_checks_passed": int(result["checks_passed"].sum()),
        "events_inside_candidate_window": int(result["sweep_and_ifvg_same_window"].sum()),
        "events_outside_candidate_window": int((~result["sweep_and_ifvg_same_window"]).sum()),
        "events_with_daily_and_weekly_context_complete": int((result["prewindow_context_status"] == "complete").sum()),
        "events_with_causal_entry_htf_snapshots": int(result["entry_htf_causal"].sum()),
        "daily_bias_adjudications": 0,
        "manual_adjudications_completed": 0,
        "trade_signals": 0,
        "backtest_trades": 0,
        "pnl_calculated": False,
        "live_trading_authorized": False,
        "important_findings": [
            "2026-08-07 penetration is in Asia while the candidate is labelled NY AM; it remains outside-window.",
            "2026-09-25 penetration is outside both candidate windows; the later reclaim/IFVG does not repair this.",
            "2026-06-03 is a same-bar penetration/reclaim and the FVG was created after reclaim; chart-level causal linkage remains manual.",
            "Daily/weekly context and causal HTF snapshots being complete do not constitute Daily Bias, structure, POI, or setup adjudication.",
            "No signal, historical P&L, backtest trade, or live authorization is produced."
        ],
        "outputs": [str(OUT_CSV.relative_to(ROOT)), str(OUT_JSON.relative_to(ROOT)), str(OUT_MD.relative_to(ROOT))],
    }
    return result, summary


def main():
    result, summary = build_report()
    result.to_csv(OUT_CSV, index=False)
    OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [
        "# Fede B-2026 — reconciliación de artefactos",
        "",
        f"Fecha de auditoría: {DATE}",
        "",
        f"- Eventos únicos reconciliados: {summary['unique_events_reconciled']}",
        f"- Comprobaciones aprobadas: {summary['total_checks_passed']}/{summary['unique_events_reconciled'] * summary['checks_per_event']}",
        f"- Eventos dentro de ventana candidata: {summary['events_inside_candidate_window']}/6",
        f"- Eventos fuera de ventana candidata: {summary['events_outside_candidate_window']}/6",
        f"- Contexto diario/semanal completo: {summary['events_with_daily_and_weekly_context_complete']}/6",
        f"- Snapshots HTF causales al IFVG: {summary['events_with_causal_entry_htf_snapshots']}/6",
        "- Daily Bias adjudicados: 0",
        "- Adjudicaciones manuales completadas: 0",
        "- Señales / trades / P&L: 0 / 0 / no calculado",
        "",
        "| Fecha | Ventana candidata | Ventana penetración | IFVG | Estado ventana | Relación FVG/reclaim |",
        "|---|---|---|---:|---|---|",
    ]
    for r in result.to_dict("records"):
        lines.append(f"| {r['trading_date']} | {r['candidate_window']} | {r['penetration_window']} | {r['ifvg_timeframe_minutes']}m | {'misma' if r['sweep_and_ifvg_same_window'] else 'FUERA'} | {r['fvg_relation_to_reclaim']} |")
    lines += ["", "## Hallazgos que permanecen abiertos", ""] + [f"- {x}" for x in summary["important_findings"]]
    lines += ["", "## Archivos", ""] + [f"- {x}" for x in summary["outputs"]]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(result.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
