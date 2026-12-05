"""Chronology and session-alignment audit for Fede B-2026 priority cases.

This is an evidence triage layer, not a Fede rule, signal, trade or backtest.
Cross-window cases are flagged for manual source review, never auto-rejected.
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import time
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "reports" / "fede_b2026_priority_reclaim_latency_audit_2026-11-29.json"
OUT_CSV = ROOT / "reports" / "fede_b2026_priority_chronology_audit_2026-11-30.csv"
OUT_JSON = ROOT / "reports" / "fede_b2026_priority_chronology_summary_2026-11-30.json"
OUT_MD = ROOT / "FEDE_B2026_PRIORITY_CHRONOLOGY_AUDIT_2026-11-30.md"
ET = ZoneInfo("America/New_York")
WINDOWS = {
    "asia_0800_0930": (time(8, 0), time(9, 30)),
    "ny_am_0930_1100": (time(9, 30), time(11, 0)),
}


def parse_ts(value: str):
    if not value:
        raise ValueError("timestamp cannot be empty")
    stamp = pd.Timestamp(value)
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise ValueError(f"timestamp must be timezone-aware: {value}")
    return stamp.tz_convert(ET)


def window_for(value: str) -> str:
    stamp = parse_ts(value)
    clock = stamp.time().replace(tzinfo=None)
    for name, (start, end) in WINDOWS.items():
        if start <= clock < end:
            return name
    return "outside_strategy_windows"


def candidate_window(event_id: str) -> str:
    parts = event_id.split("|")
    if len(parts) < 2 or parts[1] not in WINDOWS:
        raise ValueError(f"unsupported candidate window in event_id: {event_id}")
    return parts[1]


def _bool(value) -> bool:
    return bool(value) if value is not None else False


def _float_or_none(value):
    return None if value is None else float(value)


def _group_key(row: dict) -> str:
    # A 5m and 15m IFVG attached to the same level/reclaim are one sweep event,
    # not two opportunities under the one-trade-per-window source rule.
    return "|".join([
        str(row["trading_date"]),
        str(row["level_name"]),
        str(row["level_price"]),
        str(row["reclaim_available_at_et"]),
    ])


def audit_candidate(row: dict) -> dict:
    event_id = row["event_id"]
    selected_window = candidate_window(event_id)
    penetration_window = window_for(row["penetration_available_at_et"])
    reclaim_window = window_for(row["reclaim_available_at_et"])
    ifvg_window = window_for(row["ifvg_available_at_et"])
    same_window = (
        penetration_window == selected_window
        and reclaim_window == selected_window
        and ifvg_window == selected_window
    )
    same_bar = _bool(row.get("same_bar_penetration_reclaim"))
    if same_window and same_bar:
        chronology_class = "same_window_same_bar_reclaim"
        review_rank = 1
    elif same_window:
        chronology_class = "same_window_delayed_reclaim"
        review_rank = 2
    else:
        chronology_class = "cross_window_or_outside_penetration"
        review_rank = 3

    penetration = parse_ts(row["penetration_available_at_et"])
    reclaim = parse_ts(row["reclaim_available_at_et"])
    fvg_created = parse_ts(row["fvg_created_available_at_et"])
    ifvg = parse_ts(row["ifvg_available_at_et"])
    if not (penetration <= ifvg and reclaim <= ifvg):
        raise ValueError(f"IFVG is earlier than penetration/reclaim: {event_id}")
    if fvg_created > ifvg:
        raise ValueError(f"FVG creation occurs after IFVG confirmation: {event_id}")

    if fvg_created < reclaim:
        fvg_relation = "fvg_existed_before_reclaim"
    elif fvg_created == reclaim:
        fvg_relation = "fvg_created_at_reclaim"
    else:
        fvg_relation = "fvg_created_after_reclaim"

    notes = []
    if not same_window:
        notes.append(
            "Penetration, reclaim and IFVG are not all inside the candidate's selected strategy window; "
            "do not count as same-window opening-manipulation evidence without manual source justification."
        )
    elif same_bar:
        notes.append(
            "Penetration and close-back-inside occur in one bar within the selected window; "
            "verify the chart, POI, IFVG and target manually."
        )
    else:
        notes.append(
            "Penetration and reclaim are in the selected window but separated in time; "
            "the source does not define a universal maximum reclaim delay."
        )

    if _bool(row.get("penetration_bar_close_outside")):
        notes.append(
            "The penetration candle closed beyond the level; compare with the primary example's "
            "wick-through/recovery description, but do not turn that example into an unverified universal veto."
        )
    if fvg_relation == "fvg_existed_before_reclaim":
        notes.append(
            "The FVG existed before reclaim; record its age and confirm visually whether it remains the relevant POI."
        )
    elif fvg_relation == "fvg_created_after_reclaim":
        notes.append(
            "The FVG was created after reclaim; verify that the later IFVG is still causally linked to this sweep."
        )

    return {
        "event_id": event_id,
        "trading_date": row["trading_date"],
        "candidate_window": selected_window,
        "level_name": row["level_name"],
        "level_price": row["level_price"],
        "candidate_trade_direction": row["candidate_trade_direction"],
        "ifvg_timeframe_minutes": int(row["ifvg_timeframe_minutes"]),
        "penetration_available_at_et": row["penetration_available_at_et"],
        "penetration_window": penetration_window,
        "penetration_bar_close_outside": _bool(row.get("penetration_bar_close_outside")),
        "reclaim_available_at_et": row["reclaim_available_at_et"],
        "reclaim_window": reclaim_window,
        "penetration_to_reclaim_minutes": _float_or_none(row.get("penetration_to_reclaim_minutes")),
        "same_bar_penetration_reclaim": same_bar,
        "ifvg_available_at_et": row["ifvg_available_at_et"],
        "ifvg_window": ifvg_window,
        "fvg_created_available_at_et": row["fvg_created_available_at_et"],
        "fvg_relation_to_reclaim": fvg_relation,
        "fvg_age_minutes_at_reclaim": _float_or_none(row.get("fvg_age_minutes_at_reclaim")),
        "reclaim_to_ifvg_minutes": _float_or_none(row.get("reclaim_to_ifvg_minutes")),
        "ifvg_body_close_confirmed": _bool(row.get("ifvg_body_close_confirmed")),
        "same_window_sequence": same_window,
        "chronology_class": chronology_class,
        "review_rank": review_rank,
        "sweep_group_id": _group_key(row),
        "candidate_target_name_proxy": row.get("candidate_target_name_proxy"),
        "candidate_target_price_proxy": row.get("candidate_target_price_proxy"),
        "fvg_path_count_geometric": int(row.get("fvg_path_count_geometric") or 0),
        "fvg_path_count_untouched_proxy": int(row.get("fvg_path_count_untouched_proxy") or 0),
        "fvg_path_count_not_fully_filled_proxy": int(row.get("fvg_path_count_not_fully_filled_proxy") or 0),
        "manual_source_review_required": True,
        "eligible_for_trade_signal": False,
        "eligible_for_backtest": False,
        "review_notes": " ".join(notes),
    }


def build_audit(source: dict) -> pd.DataFrame:
    rows = [audit_candidate(row) for row in source["candidate_rows"]]
    out = pd.DataFrame(rows)
    counts = out.groupby("sweep_group_id")["event_id"].transform("count")
    out["same_sweep_timeframe_count"] = counts.astype(int)
    out["same_sweep_alternative_timeframe"] = counts > 1
    out = out.sort_values(
        ["review_rank", "trading_date", "penetration_available_at_et", "ifvg_available_at_et", "ifvg_timeframe_minutes"]
    ).reset_index(drop=True)
    return out


def summarize(source: dict, audit: pd.DataFrame) -> dict:
    groups = audit.drop_duplicates("sweep_group_id")
    classes = Counter(audit["chronology_class"])
    group_classes = groups["chronology_class"].value_counts().to_dict()
    return {
        "status": "chronology_audit_complete_manual_adjudication_only",
        "candidate_rows": int(len(audit)),
        "unique_sweep_groups": int(audit["sweep_group_id"].nunique()),
        "same_window_candidate_rows": int(audit["same_window_sequence"].sum()),
        "cross_window_or_outside_candidate_rows": int((~audit["same_window_sequence"]).sum()),
        "same_bar_reclaim_rows": int(audit["same_bar_penetration_reclaim"].sum()),
        "same_window_delayed_reclaim_rows": int(classes.get("same_window_delayed_reclaim", 0)),
        "cross_window_or_outside_rows": int(classes.get("cross_window_or_outside_penetration", 0)),
        "duplicate_timeframe_rows": int(audit["same_sweep_alternative_timeframe"].sum()),
        "unique_sweep_groups_by_chronology": {str(k): int(v) for k, v in group_classes.items()},
        "ifvg_body_close_verified_rows": int(audit["ifvg_body_close_confirmed"].sum()),
        "manual_review_required_rows": int(audit["manual_source_review_required"].sum()),
        "trade_signals": 0,
        "backtest_trades": 0,
        "live_trading_authorized": False,
        "interpretation": [
            "Session alignment is an engineering chronology check, not a newly asserted Fede rule.",
            "Cross-window or outside-window penetration is flagged for manual source review, not automatically rejected.",
            "No universal maximum reclaim delay or FVG age is inferred from the source.",
            "Alternative timeframes attached to the same level/reclaim are one liquidity event, not multiple trades.",
            "A confirmed IFVG body close is necessary evidence for the studied pattern, not proof of a complete setup.",
            "Targets and FVG counts remain proxies; no P&L, win rate or profitability is inferred.",
        ],
        "source_counts": {
            "priority_candidates": source.get("priority_candidates"),
            "unique_penetration_reclaim_events": source.get("unique_penetration_reclaim_events"),
            "source_delayed_reclaims": source.get("delayed_reclaims"),
        },
        "outputs": [
            str(OUT_CSV.relative_to(ROOT)),
            str(OUT_JSON.relative_to(ROOT)),
            str(OUT_MD.relative_to(ROOT)),
        ],
    }


def main():
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    audit = build_audit(source)
    report = summarize(source, audit)
    audit.to_csv(OUT_CSV, index=False)
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = [
        "# B-2026 — auditoría de cronología de los siete candidatos",
        "",
        "Fecha: 2026-11-30",
        "",
        "## Resultado",
        "",
        f"- Filas candidatas: {report['candidate_rows']}",
        f"- Eventos únicos de liquidez: {report['unique_sweep_groups']}",
        f"- Filas alineadas con su ventana: {report['same_window_candidate_rows']}",
        f"- Filas con penetración fuera de ventana o en otra ventana: {report['cross_window_or_outside_candidate_rows']}",
        f"- Recuperaciones en la misma vela: {report['same_bar_reclaim_rows']}",
        f"- Recuperaciones demoradas dentro de la misma ventana: {report['same_window_delayed_reclaim_rows']}",
        f"- Filas duplicadas por temporalidad del mismo barrido: {report['duplicate_timeframe_rows']}",
        "",
        "## Clasificación por candidato",
        "",
        "| Fecha | Ventana | TF IFVG | Penetración ET | Recuperación ET | Diferencia | Clasificación |",
        "|---|---|---:|---|---|---:|---|",
    ]
    for row in audit.to_dict(orient="records"):
        delta = row["penetration_to_reclaim_minutes"]
        lines.append(
            f"| {row['trading_date']} | {row['candidate_window']} | {row['ifvg_timeframe_minutes']}m | "
            f"{row['penetration_available_at_et'][11:16]} | {row['reclaim_available_at_et'][11:16]} | "
            f"{delta:g} min | {row['chronology_class']} |"
        )
    lines += [
        "",
        "## Criterios y límites",
        "",
        "- La alineación de ventana es una comprobación cronológica de ingeniería para priorizar la revisión, no una regla nueva atribuida a Fede.",
        "- Los casos entre ventanas o fuera de ellas quedan en revisión manual; no se descartan automáticamente.",
        "- La fuente no fija un máximo universal para el retraso de recuperación ni para la antigüedad del FVG.",
        "- Dos temporalidades del mismo nivel y recuperación se agrupan como un solo evento de liquidez, respetando el límite de una operación por ventana.",
        "- Cierre del cuerpo del IFVG verificado no significa que Daily Bias, POI, target, modelo, entrada, stop, BE y TP estén validados.",
        "- No se generan señales, operaciones, P&L ni autorización de dinero real.",
        "",
        "## Archivos",
        "",
        f"- {OUT_CSV.relative_to(ROOT)}",
        f"- {OUT_JSON.relative_to(ROOT)}",
        "- test_fede_b2026_priority_chronology_audit.py",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print("\nREVIEW ORDER:")
    print(audit[[
        "trading_date", "candidate_window", "ifvg_timeframe_minutes",
        "penetration_available_at_et", "reclaim_available_at_et",
        "penetration_to_reclaim_minutes", "chronology_class",
        "same_sweep_alternative_timeframe",
    ]].to_string(index=False))


if __name__ == "__main__":
    main()
