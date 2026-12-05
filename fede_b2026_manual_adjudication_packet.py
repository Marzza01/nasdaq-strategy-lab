"""Create a deduplicated, source-linked manual adjudication packet for B-2026."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd
from fede_2026_ifvg import (
    IFVG_RULE_SOURCE_VERSION, IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026,
    IFVG_RULE_STATUS_FOR_DEFINITIVE_2026,
)
ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
CHRONOLOGY = REPORTS / "fede_b2026_priority_chronology_audit_2026-11-30.csv"
CONTEXT = REPORTS / "fede_b2026_priority_event_time_context_2026-11-30.csv"
TEMPLATE = REPORTS / "fede_b2026_manual_adjudication_template_7_v3.csv"
OUT_CSV = REPORTS / "fede_b2026_manual_adjudication_packet_6_unique_2026-11-30.csv"
OUT_JSON = REPORTS / "fede_b2026_manual_adjudication_packet_summary_2026-11-30.json"
OUT_MD = ROOT / "FEDE_B2026_MANUAL_ADJUDICATION_PACKET_6_UNIQUE_2026-11-30.md"

MANUAL_DECISION_FIELDS = [
    "daily_bias", "trade_direction", "day_conditions_good", "htf_clarity",
    "external_liquidity_side", "external_liquidity_level", "internal_or_external",
    "poi_type", "liquidity_context_confirmed", "opportunity_model",
    "manipulation_opportunity_present", "manipulation_sweep_confirmed",
    "manipulation_poi_reaction_confirmed", "continuation_opportunity_present",
    "opening_expansion_confirmed", "continuation_pullback_to_poi_confirmed",
    "pullback_opportunity_present", "pullback_meaningful_zone_confirmed",
    "pullback_model_confirmation", "single_clear_fvg_on_path",
    "ifvg_body_close_confirmed", "ifvg_timeframe_minutes_verified",
    "clear_liquidity_target", "target_type_verified", "entry_trigger",
    "entry_timestamp_verified", "stop_reference", "break_even_rule",
    "take_profit_rule", "risk_percent", "no_trade_reason",
    "source_video_timestamp", "reviewer_confidence", "reviewer_notes",
    "review_status",
]

SOURCE_VIDEO_MATCH_STATUS = "not_matched_in_reviewed_definitive_2026_video"
SOURCE_VIDEO_MATCH_NOTE = (
    "The reviewed 2026-08-27 definitive strategy video supplies methodology and separate "
    "examples dated 17/19/20-Aug-2026; none of these six independent sample events is shown "
    "as a source-matched replay. These charts are local MNQ reconstructions with causal OHLC "
    "context. Keep source_video_timestamp blank; do not attribute the sample events to Fede's video."
)
SOURCE_EVIDENCE_QUALITY = (
    "local reconstructed MNQ chart + causal OHLC context; not source-video matched; "
    "Day-28 body-close detector is a historical proxy, not confirmed 2026 invalidation"
)
SOURCE_IFVG_RULE_NOTE = (
    "Candidate IFVG timestamps use the historical Day-28 strict body-close detector. "
    "The definitive-2026 source says FVG invalidation but does not specify body-close versus "
    "wick-only invalidation; keep this rule manual/unresolved for 2026."
)


CONTEXT_FIELDS = [
    "event_time_context_status", "sweep_level_matches_prior_context",
    "target_level_matches_prior_context", "prev_day_high", "prev_day_low",
    "prev_day_close", "prev_week_high", "prev_week_low", "prev_week_close",
    "tf_15m_bucket_end", "tf_15m_open", "tf_15m_high", "tf_15m_low", "tf_15m_close",
    "tf_60m_bucket_end", "tf_60m_open", "tf_60m_high", "tf_60m_low", "tf_60m_close",
    "tf_240m_bucket_end", "tf_240m_open", "tf_240m_high", "tf_240m_low", "tf_240m_close",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_packet(
    chronology: pd.DataFrame,
    context: pd.DataFrame,
    template: pd.DataFrame,
) -> pd.DataFrame:
    required = {
        "sweep_group_id", "event_id", "trading_date", "ifvg_timeframe_minutes", "review_rank",
        "chronology_class", "penetration_available_at_et", "penetration_window",
        "same_window_sequence", "reclaim_available_at_et", "ifvg_available_at_et", "candidate_window",
        "candidate_trade_direction", "level_name", "level_price",
    }
    if required - set(chronology.columns):
        raise ValueError(f"chronology missing fields: {sorted(required-set(chronology.columns))}")
    if not {"sweep_group_id", "event_id"}.issubset(context.columns):
        raise ValueError("event-time context is missing group/event keys")
    if "event_id" not in template:
        raise ValueError("manual template is missing event_id")

    rows: list[dict[str, Any]] = []
    for group_id, group in chronology.groupby("sweep_group_id", sort=False):
        group = group.sort_values(["ifvg_available_at_et", "ifvg_timeframe_minutes"])
        primary = group.iloc[0].to_dict()
        invariant_fields = [
            "trading_date", "candidate_window", "candidate_trade_direction",
            "level_name", "level_price", "reclaim_available_at_et",
        ]
        for field in invariant_fields:
            if group[field].nunique(dropna=False) != 1:
                raise ValueError(
                    f"inconsistent {field} within sweep group {group_id}"
                )
        ctx_rows = context[context["sweep_group_id"] == group_id]
        manual_rows = template[template["event_id"] == primary["event_id"]]
        if len(ctx_rows) != 1:
            raise ValueError(f"expected exactly one event-time context row for {group_id}")
        if len(manual_rows) != 1:
            raise ValueError(f"expected exactly one manual template row for {primary['event_id']}")
        ctx = ctx_rows.iloc[0].to_dict()
        if str(ctx["event_id"]) != str(primary["event_id"]):
            raise ValueError(
                f"event-time context event_id does not match primary event for {group_id}"
            )
        manual = manual_rows.iloc[0].to_dict()
        alternatives = ";".join(
            str(int(x)) for x in sorted(group["ifvg_timeframe_minutes"].unique())
        )
        source_ids = ";".join(group["event_id"].astype(str).tolist())

        if primary["chronology_class"] == "same_window_same_bar_reclaim":
            reason = "Same-window sweep and reclaim in one bar; verify HTF, POI, IFVG and target visually."
        elif primary["chronology_class"] == "same_window_delayed_reclaim":
            reason = "Same-window delayed reclaim; verify continuity from source examples without inventing a time cutoff."
        else:
            reason = "Penetration is cross-window or outside strategy windows; source-backed manual review is mandatory."

        row = {
            **manual,
            "event_id": primary["event_id"],
            "sweep_group_id": group_id,
            "trading_date": str(primary["trading_date"]),
            "source_event_ids": source_ids,
            "alternative_ifvg_timeframes_minutes": alternatives,
            "review_rank": int(primary["review_rank"]),
            "review_priority_reason": reason,
            "candidate_window": primary["candidate_window"],
            "penetration_window": primary["penetration_window"],
            "chronology_class": primary["chronology_class"],
            "same_window_sequence": bool(primary["same_window_sequence"]),
            "penetration_available_at_et": primary["penetration_available_at_et"],
            "reclaim_available_at_et": primary["reclaim_available_at_et"],
            "penetration_to_reclaim_minutes": primary.get("penetration_to_reclaim_minutes"),
            "same_bar_penetration_reclaim": bool(primary.get("same_bar_penetration_reclaim")),
            "ifvg_available_at_et": primary.get("ifvg_available_at_et"),
            "ifvg_timeframe_minutes": int(primary["ifvg_timeframe_minutes"]),
            "level_name": primary["level_name"],
            "level_price": primary["level_price"],
            "candidate_target_name_proxy": primary["candidate_target_name_proxy"],
            "candidate_target_price_proxy": primary["candidate_target_price_proxy"],
            "chart_path": ctx.get("chart_path") or manual.get("chart_path"),
            "source_video_match_status": SOURCE_VIDEO_MATCH_STATUS,
            "source_video_match_note": SOURCE_VIDEO_MATCH_NOTE,
            "evidence_quality": SOURCE_EVIDENCE_QUALITY,
            "ifvg_detector_source_version": IFVG_RULE_SOURCE_VERSION,
            "ifvg_rule_confirmed_for_definitive_2026": IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026,
            "ifvg_rule_status_for_definitive_2026": IFVG_RULE_STATUS_FOR_DEFINITIVE_2026,
            "ifvg_rule_source_note": SOURCE_IFVG_RULE_NOTE,
        }
        for field in CONTEXT_FIELDS:
            row[field] = ctx.get(field)
        # Never let a pre-filled or stale template imply a completed adjudication.
        for field in MANUAL_DECISION_FIELDS:
            row[field] = None
        row["status"] = "created"
        row["manual_review_required"] = True
        row["review_status"] = None
        rows.append(row)

    packet = pd.DataFrame(rows).sort_values(
        ["review_rank", "trading_date", "penetration_available_at_et"]
    ).reset_index(drop=True)
    if packet["sweep_group_id"].duplicated().any():
        raise ValueError("duplicate sweep group remains in manual packet")
    if packet["event_id"].duplicated().any():
        raise ValueError("duplicate primary event id remains in manual packet")
    return packet


def main() -> int:
    chronology = pd.read_csv(CHRONOLOGY)
    context = pd.read_csv(CONTEXT)
    template = pd.read_csv(TEMPLATE)
    packet = build_packet(chronology, context, template)
    source_hashes = {
        "chronology_csv": sha256(CHRONOLOGY),
        "event_time_context_csv": sha256(CONTEXT),
        "manual_template_csv": sha256(TEMPLATE),
    }
    populated_manual = int(
        packet[MANUAL_DECISION_FIELDS].fillna("").astype(str).apply(
            lambda col: col.str.strip().ne("")
        ).sum().sum()
    )
    summary = {
        "status": "deduplicated_packet_ready_for_manual_adjudication",
        "source_candidate_rows": int(len(chronology)),
        "unique_sweep_events": int(len(packet)),
        "alternative_timeframe_groups": int(packet["alternative_ifvg_timeframes_minutes"].str.contains(";").sum()),
        "manual_decision_fields": len(MANUAL_DECISION_FIELDS),
        "manual_decision_fields_populated": populated_manual,
        "manual_adjudications_completed": 0,
        "trade_signals": 0,
        "backtest_trades": 0,
        "live_trading_authorized": False,
        "source_sha256": source_hashes,
        "outputs": [
            str(OUT_CSV.relative_to(ROOT)),
            str(OUT_JSON.relative_to(ROOT)),
            str(OUT_MD.relative_to(ROOT)),
        ],
    }
    REPORTS.mkdir(parents=True, exist_ok=True)
    packet.to_csv(OUT_CSV, index=False)
    OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        "# B-2026 — paquete de adjudicación manual deduplicado",
        "",
        "Fecha: 2026-11-30",
        "",
        "## Resultado",
        "",
        f"- Filas fuente: {summary['source_candidate_rows']}",
        f"- Eventos únicos: {summary['unique_sweep_events']}",
        f"- Grupos con temporalidades alternativas: {summary['alternative_timeframe_groups']}",
        f"- Campos de decisión manual: {summary['manual_decision_fields']}",
        f"- Campos de decisión ya completados: {summary['manual_decision_fields_populated']}",
        "",
        "## Orden de revisión",
        "",
        "| Prioridad | Fecha | Penetración ET | Clase cronológica | TF principal / alternativas | Contexto causal |",
        "|---:|---|---|---|---|---|",
    ]
    for row in packet.to_dict(orient="records"):
        lines.append(
            f"| {row['review_rank']} | {row['trading_date']} | "
            f"{str(row['penetration_available_at_et'])[11:16]} | "
            f"{row['chronology_class']} | {row['ifvg_timeframe_minutes']}m / "
            f"{row['alternative_ifvg_timeframes_minutes']} | {row['event_time_context_status']} |"
        )
    lines.extend([
        "",
        "## Regla de deduplicación",
        "",
        "Los candidatos 5m y 15m del 25 de septiembre comparten el mismo barrido, nivel y recuperación. Se conservan en un único caso de revisión, con ambas temporalidades documentadas. No se cuentan como dos operaciones.",
        "",
        "## Instrucciones de adjudicación",
        "",
        "1. Abrir el gráfico asociado y contrastarlo con la estrategia definitiva 2026 y las lecciones fuente.",
        "2. Registrar Daily Bias desde estructura y contexto, no desde color de vela o PDCC aislado.",
        "3. Verificar liquidez externa, POI y reacción, modelo de oportunidad e IFVG con cierre de cuerpo.",
        "4. Identificar objetivo real y confirmar entrada, stop, regla BE y TP con timestamps disponibles en ese momento.",
        "5. Si un elemento no está claro o no existe evidencia suficiente, marcar no-trade/pendiente; no rellenar por inferencia.",
        "",
        "El paquete conserva todos los campos de decisión vacíos. La creación del paquete no constituye adjudicación, señal ni backtest.",
        "",
        "## Archivos",
        "",
        f"- {OUT_CSV.relative_to(ROOT)}",
        f"- {OUT_JSON.relative_to(ROOT)}",
        "- fede_b2026_manual_adjudication_packet.py",
        "- test_fede_b2026_manual_adjudication_packet.py",
        "",
    ])
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(packet[[
        "review_rank", "trading_date", "event_id",
        "alternative_ifvg_timeframes_minutes", "chronology_class",
        "event_time_context_status", "chart_path",
    ]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
