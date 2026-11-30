"""Descriptive HTF OHLC direction audit for Fede's three priority-1 cases.

This report deliberately does not classify Daily Bias, market structure,
POI quality, model eligibility or a trade. Candle-body direction is not bias.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
MATRIX = REPORTS / "fede_b2026_visual_review" / "fede_b2026_htf_context_matrix_25.csv"
PACKET = REPORTS / "fede_b2026_manual_adjudication_packet_6_unique_2026-11-30.csv"
PATH_AUDIT = REPORTS / "fede_b2026_priority_execution_path_audit_2026-11-30.csv"
OUT_CSV = REPORTS / "fede_b2026_priority_htf_direction_descriptors_2026-11-30.csv"
OUT_JSON = REPORTS / "fede_b2026_priority_htf_direction_descriptors_summary_2026-11-30.json"
OUT_MD = ROOT / "FEDE_B2026_PRIORITY_HTF_DIRECTION_DESCRIPTORS_2026-11-30.md"
TIMEFRAMES = ("4h", "1h", "15m")
DIRECTION_NAMES = {-1: "bearish_candle", 0: "doji", 1: "bullish_candle"}


def direction_alignment(direction, candidate_side):
    if pd.isna(direction):
        return "unknown"
    value = int(direction)
    if value == 0:
        return "neutral_doji"
    return "aligned_candle_direction" if value == candidate_side else "opposed_candle_direction"


def majority_direction(values):
    clean = [int(x) for x in values if not pd.isna(x) and int(x) in {-1, 1}]
    if not clean:
        return None
    bull, bear = clean.count(1), clean.count(-1)
    if bull == bear:
        return None
    return 1 if bull > bear else -1


def build_audit():
    matrix = pd.read_csv(MATRIX)
    packet = pd.read_csv(PACKET)
    paths = pd.read_csv(PATH_AUDIT)
    primary = packet.loc[packet.review_rank == 1].copy()
    if len(primary) != 3 or primary.event_id.duplicated().any():
        raise ValueError("expected exactly three unique priority-1 events")
    rows = []
    for item in primary.to_dict(orient="records"):
        event_id = item["event_id"]
        context_rows = matrix.loc[matrix.event_id == event_id]
        path_rows = paths.loc[(paths.event_id == event_id) & paths.is_primary_review_variant.astype(bool)]
        if len(context_rows) != 1 or len(path_rows) != 1:
            raise ValueError(f"{event_id}: context/path row not unique")
        ctx, path = context_rows.iloc[0], path_rows.iloc[0]
        event_time = pd.Timestamp(ctx.context_as_of_ifvg_available_at)
        path_event_time = pd.Timestamp(path.ifvg_available_at_et)
        if event_time.tzinfo is None or path_event_time.tzinfo is None or event_time != path_event_time:
            raise ValueError(f"{event_id}: HTF matrix timestamp differs from IFVG availability")
        candidate_side = 1 if path.direction == "long" else -1
        row = {
            "event_id": event_id,
            "trading_date": str(ctx.trading_date),
            "window": str(ctx.window),
            "candidate_direction": str(path.direction),
            "ifvg_available_at_et": str(ctx.context_as_of_ifvg_available_at),
            "context_timestamp_matches_ifvg": True,
            "candidate_model_manual": "",
            "daily_bias_manual": "",
            "higher_timeframe_structure_manual": "",
            "poi_manual": "",
            "day_quality_manual": "",
            "manual_review_status": "pending_source_backed_visual_adjudication",
            "prev_day_direction_ohlc_only": int(ctx.prev_day_direction_ohlc_only),
            "prev_day_close_position_ohlc_only": float(ctx.prev_day_close_position_ohlc_only),
            "prev_day_alignment_descriptor": direction_alignment(ctx.prev_day_direction_ohlc_only, candidate_side),
            "prev_week_direction_ohlc_only": int(ctx.prev_week_direction_ohlc_only),
            "prev_week_alignment_descriptor": direction_alignment(ctx.prev_week_direction_ohlc_only, candidate_side),
            "daily_bias_is_not_inferred": True,
            "ohlc_descriptors_are_not_market_structure": True,
        }
        descriptor_alignments = [
            row["prev_day_alignment_descriptor"],
            row["prev_week_alignment_descriptor"],
        ]
        intraday_majorities = []
        for tf in TIMEFRAMES:
            available = int(ctx[f"{tf}_completed_bars_available"])
            if available != 3:
                raise ValueError(f"{event_id}: expected 3 completed {tf} bars, got {available}")
            dirs, positions, ends = [], [], []
            for i in (1, 2, 3):
                end_raw = ctx[f"{tf}_bar_{i}_end"]
                end = pd.Timestamp(end_raw)
                if end > event_time:
                    raise ValueError(f"{event_id}: future {tf} candle in HTF matrix")
                direction = int(ctx[f"{tf}_bar_{i}_direction"])
                dirs.append(direction)
                positions.append(float(ctx[f"{tf}_bar_{i}_close_position"]))
                ends.append(end_raw)
                row[f"{tf}_bar_{i}_end"] = end_raw
                row[f"{tf}_bar_{i}_direction_ohlc_only"] = direction
                row[f"{tf}_bar_{i}_direction_label"] = DIRECTION_NAMES[direction]
                row[f"{tf}_bar_{i}_close_position"] = positions[-1]
                row[f"{tf}_bar_{i}_alignment_descriptor"] = direction_alignment(direction, candidate_side)
            majority = majority_direction(dirs)
            latest = dirs[-1]
            row[f"{tf}_three_bar_direction_sequence"] = ";".join(str(x) for x in dirs)
            row[f"{tf}_three_bar_majority_direction_ohlc_only"] = majority
            row[f"{tf}_three_bar_majority_alignment"] = direction_alignment(majority, candidate_side)
            row[f"{tf}_latest_candle_direction_ohlc_only"] = latest
            row[f"{tf}_latest_candle_alignment"] = direction_alignment(latest, candidate_side)
            row[f"{tf}_latest_close_position"] = positions[-1]
            row[f"{tf}_latest_bar_end"] = ends[-1]
            descriptor_alignments.append(direction_alignment(majority, candidate_side))
            intraday_majorities.append(majority)
        row["intraday_timeframe_majorities_aligned_count"] = sum(x == candidate_side for x in intraday_majorities)
        row["daily_weekly_ohlc_directions_aligned_count"] = sum(
            x == "aligned_candle_direction" for x in descriptor_alignments[:2]
        )
        row["five_descriptor_alignment_count"] = sum(
            x == "aligned_candle_direction" for x in descriptor_alignments
        )
        row["five_descriptor_opposition_count"] = sum(
            x == "opposed_candle_direction" for x in descriptor_alignments
        )
        row["descriptive_alignment_summary"] = (
            "all_recent_intraday_candle_majorities_oppose_candidate"
            if row["intraday_timeframe_majorities_aligned_count"] == 0
            else "all_recent_intraday_candle_majorities_align_candidate"
            if row["intraday_timeframe_majorities_aligned_count"] == 3
            else "mixed_intraday_candle_majorities"
        )
        row["manual_daily_bias_label_count"] = 0
        row["trade_signal_created"] = False
        row["backtest_trade_created"] = False
        row["live_trading_authorized"] = False
        rows.append(row)
    result = pd.DataFrame(rows).sort_values("trading_date").reset_index(drop=True)
    summary = {
        "status": "priority_htf_ohlc_descriptors_complete_manual_structure_review_required",
        "priority_cases": len(result),
        "cases_with_three_completed_bars_each_4h_1h_15m": len(result),
        "cases_with_manual_daily_bias": int(result.daily_bias_manual.fillna("").astype(str).str.strip().ne("").sum()),
        "automatic_daily_bias_labels": 0,
        "cases_with_all_three_intraday_majorities_aligned": int(
            (result.intraday_timeframe_majorities_aligned_count == 3).sum()
        ),
        "cases_with_all_three_intraday_majorities_opposed": int(
            (result.intraday_timeframe_majorities_aligned_count == 0).sum()
        ),
        "trade_signals": 0,
        "backtest_trades": 0,
        "live_trading_authorized": False,
        "source_sha256": {
            "htf_context_matrix": hashlib.sha256(MATRIX.read_bytes()).hexdigest(),
            "manual_adjudication_packet": hashlib.sha256(PACKET.read_bytes()).hexdigest(),
            "execution_path_audit": hashlib.sha256(PATH_AUDIT.read_bytes()).hexdigest(),
        },
        "limitations": [
            "Previous-day and previous-week candle directions are OHLC descriptors, not Daily Bias.",
            "The majority of three completed 4h/1h/15m candle bodies is not protected-swing market structure.",
            "Daily Bias, HTF clarity, day suitability, POI reaction, Order Flow and opportunity model remain manual.",
            "Fede's 2026 video says Models 1 and 2 should ideally align with trend; the trend itself cannot be inferred from candle-body direction alone.",
            "No setup, signal, backtest trade, P&L or live order is created.",
        ],
        "outputs": [str(OUT_CSV.relative_to(ROOT)), str(OUT_JSON.relative_to(ROOT)), str(OUT_MD.relative_to(ROOT))],
    }
    return result, summary


def render_markdown(frame, summary):
    lines = [
        "# B-2026 — descriptores HTF de los tres casos prioritarios",
        "", "Fecha: 2026-11-30", "", "## Resultado", "",
        f"- Casos revisados: {summary['priority_cases']}",
        f"- Casos con 3 velas completas por temporalidad 4H/1H/15m: {summary['cases_with_three_completed_bars_each_4h_1h_15m']}",
        f"- Bias adjudicados manualmente: {summary['cases_with_manual_daily_bias']}",
        "- Bias inferidos automáticamente: 0", "",
        "## Matriz descriptiva (no es Daily Bias)", "",
        "| Fecha | Dirección candidata | Día anterior | Semana anterior | Mayoría 4H | Mayoría 1H | Mayoría 15m | Alineaciones / 5 |",
        "|---|---|---|---|---|---|---|---:|",
    ]
    for r in frame.to_dict(orient="records"):
        def label(v):
            return DIRECTION_NAMES.get(int(v), "unknown") if v is not None and not pd.isna(v) else "unknown"
        lines.append(
            f"| {r['trading_date']} | {r['candidate_direction']} | "
            f"{label(r['prev_day_direction_ohlc_only'])} | {label(r['prev_week_direction_ohlc_only'])} | "
            f"{label(r['4h_three_bar_majority_direction_ohlc_only'])} | "
            f"{label(r['1h_three_bar_majority_direction_ohlc_only'])} | "
            f"{label(r['15m_three_bar_majority_direction_ohlc_only'])} | "
            f"{r['five_descriptor_alignment_count']}/5 |"
        )
    lines += [
        "", "## Lectura prudente", "",
        "- 03/06: las mayorías de las tres temporalidades intradía y las velas diaria/semanal anteriores son alcistas frente a un candidato corto. Es un conflicto direccional fuerte; no se adjudica Daily Bias.",
        "- 07/10: 4H, 1H y 15m muestran mayorías bajistas frente al candidato corto, pero las velas diaria y semanal anteriores son alcistas. Alineación intradía con conflicto de contexto superior.",
        "- 14/10: 4H, 1H y 15m muestran mayorías alcistas frente al candidato largo y la semana anterior es alcista; la vela diaria anterior es bajista. Es el descriptor más favorable de los tres, pero sigue sin ser una adjudicación de estructura.",
        "", "## Reglas de interpretación", "",
        "- La dirección de una vela solo describe si cerró por encima o por debajo de su apertura.",
        "- Una mayoría de tres velas no determina protected high/low, BOS, CHoCH, tendencia ni Daily Bias.",
        "- El Daily Bias debe revisarse mediante estructura y niveles, siguiendo el proceso top-down de Fede.",
        "- Los campos manuales quedan vacíos. No se autoriza el backtest hasta resolver bias, claridad HTF, calidad del día, POI y modelo.",
        "", "## Archivos", "",
        f"- {OUT_CSV.relative_to(ROOT)}", f"- {OUT_JSON.relative_to(ROOT)}",
        "- fede_b2026_priority_htf_direction_descriptors.py",
        "- test_fede_b2026_priority_htf_direction_descriptors.py", "",
    ]
    return "\n".join(lines)


def main():
    frame, summary = build_audit()
    frame.to_csv(OUT_CSV, index=False)
    OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(frame, summary), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(frame[[
        "trading_date", "candidate_direction", "prev_day_direction_ohlc_only",
        "prev_week_direction_ohlc_only", "4h_three_bar_majority_direction_ohlc_only",
        "1h_three_bar_majority_direction_ohlc_only", "15m_three_bar_majority_direction_ohlc_only",
        "five_descriptor_alignment_count",
    ]].to_string(index=False))


if __name__ == "__main__":
    main()
