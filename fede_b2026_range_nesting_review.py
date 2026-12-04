"""Geometric containment inventory for candidate ranges; does not label external/internal structure."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from fede_b2026_daily_fvg_inventory import build_daily_fvg_inventory

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
SOURCE = REPORTS / "fede_b2026_structure_range_candidates_2026-12-03.csv"
OUTPUT_CSV = REPORTS / "fede_b2026_range_nesting_candidates_2026-12-03.csv"
OUTPUT_JSON = REPORTS / "fede_b2026_range_nesting_review_2026-12-03.json"
OUTPUT_MD = ROOT / "FEDE_B2026_RANGE_NESTING_REVIEW_2026-12-03.md"
OUTPUT_REVIEW_CSV = REPORTS / "fede_b2026_external_internal_review_2026-12-03.csv"
PIVOT_SOURCE = REPORTS / "fede_b2026_structure_pivot_candidates_2026-12-03.csv"
EVENT_SOURCE = REPORTS / "fede_b2026_structure_poi_case_summary_2026-12-03.csv"
FVG_SOURCE = REPORTS / "fede_b2026_fvg_poi_candidates_2026-12-03.csv"
TF_ORDER = {"15m": 0, "1h": 1, "4h": 2, "1d": 3, "1w": 4}
SOURCE_SEMANTICS = {
    "day32_daily_external": "relevant Daily swing high or swing low",
    "day32_daily_internal": "three-candle Daily FVG",
    "day22_4h_example_external": "relevant 4H low at the outer edge of the illustrated last-high/last-low range",
    "day22_4h_example_internal": "price action inside the last relevant 4H high/low range",
    "guard": "external/internal labels are timeframe-scoped; geometric containment is not source adjudication",
}


def build_nesting():
    ranges = pd.read_csv(SOURCE, keep_default_na=False)
    primary = ranges.loc[
        ranges.is_primary_variant.astype(str).str.lower().isin({"true", "1"})
    ].copy()
    if len(primary) != 137 or primary.event_id.nunique() != 6:
        raise ValueError("candidate range inventory changed; review before nesting analysis")
    if not set(primary.timeframe_label).issubset(TF_ORDER):
        raise ValueError("unsupported timeframe in candidate range inventory")
    primary["tf_rank"] = primary.timeframe_label.map(TF_ORDER)
    rows = []
    for event_id, group in primary.groupby("event_id", sort=True):
        for _, candidate in group.iterrows():
            higher = group.loc[group.tf_rank > candidate.tf_rank]
            lower = group.loc[group.tf_rank < candidate.tf_rank]
            higher_contains = higher.loc[
                (higher.low_price.astype(float) <= float(candidate.low_price))
                & (higher.high_price.astype(float) >= float(candidate.high_price))
            ]
            lower_contained = lower.loc[
                (lower.low_price.astype(float) >= float(candidate.low_price))
                & (lower.high_price.astype(float) <= float(candidate.high_price))
            ]
            higher_tfs = sorted(set(higher_contains.timeframe_label), key=TF_ORDER.get)
            lower_tfs = sorted(set(lower_contained.timeframe_label), key=TF_ORDER.get)
            higher_count = int(len(higher_contains))
            lower_count = int(len(lower_contained))
            if higher_count and lower_count:
                relation = "contains_and_is_contained_across_timeframes"
            elif higher_count:
                relation = "contained_by_higher_tf_candidate"
            elif lower_count:
                relation = "contains_lower_tf_candidates"
            else:
                relation = "no_cross_timeframe_containment"
            range_id = "|".join((
                str(event_id), str(candidate.timeframe_label), str(int(candidate.pivot_width)),
                str(candidate.low_pivot_et), str(candidate.high_pivot_et),
            ))
            rows.append({
                "candidate_range_id": range_id,
                "event_id": str(event_id),
                "trading_date": str(candidate.trading_date),
                "sweep_group_id": str(candidate.sweep_group_id),
                "timeframe_label": str(candidate.timeframe_label),
                "pivot_width": int(candidate.pivot_width),
                "low_price": float(candidate.low_price),
                "high_price": float(candidate.high_price),
                "low_pivot_et": str(candidate.low_pivot_et),
                "high_pivot_et": str(candidate.high_pivot_et),
                "range_height_points": float(candidate.range_height_points),
                "higher_tf_container_count": higher_count,
                "higher_tf_containing_timeframes": ";".join(higher_tfs),
                "lower_tf_contained_candidate_count": lower_count,
                "lower_tf_contained_timeframes": ";".join(lower_tfs),
                "nesting_observation": relation,
                "external_internal_adjudication": None,
                "eligible_for_trade_signal": False,
            })
    result = pd.DataFrame(rows)
    if result.candidate_range_id.duplicated().any():
        raise ValueError("candidate range IDs are not unique")
    by_tf = {}
    for tf, group in result.groupby("timeframe_label", sort=False):
        by_tf[tf] = {
            "candidate_ranges": int(len(group)),
            "contained_by_higher_tf_candidate": int((group.higher_tf_container_count > 0).sum()),
            "contains_lower_tf_candidates": int((group.lower_tf_contained_candidate_count > 0).sum()),
            "both_relations": int((group.nesting_observation == "contains_and_is_contained_across_timeframes").sum()),
        }
    summary = {
        "status": "geometric_range_nesting_inventory_only",
        "primary_candidate_ranges": int(len(result)),
        "unique_primary_events": int(result.event_id.nunique()),
        "candidate_ranges_contained_by_any_higher_tf_candidate": int((result.higher_tf_container_count > 0).sum()),
        "candidate_ranges_containing_any_lower_tf_candidate": int((result.lower_tf_contained_candidate_count > 0).sum()),
        "candidate_ranges_with_both_relations": int((result.nesting_observation == "contains_and_is_contained_across_timeframes").sum()),
        "by_timeframe": by_tf,
        "source_external_internal_adjudications": 0,
        "trade_signals": 0,
        "limitations": [
            "A geometric containing range is not automatically the source-defined external range.",
            "A contained range is not automatically source-defined internal structure.",
            "Pivot widths 1 and 2 remain candidate-generation sensitivities, not Fede rules.",
            "Several candidate ranges can contain one another; no unique range hierarchy is selected.",
            "The June 3 event has only one prior completed weekly candle and no weekly range candidate.",
        ],
    }
    return result, summary


def build_external_internal_review():
    """Build a source-scoped manual worksheet; never infer reviewer labels."""
    events = pd.read_csv(EVENT_SOURCE, keep_default_na=False)
    pivots = pd.read_csv(PIVOT_SOURCE, keep_default_na=False)
    candidate_ranges = pd.read_csv(SOURCE, keep_default_na=False)
    fvg = pd.read_csv(FVG_SOURCE, keep_default_na=False)
    if len(events) != 6 or events.event_id.nunique() != 6:
        raise ValueError("expected six unique primary events for external/internal review")
    primary_pivots = pivots.loc[
        pivots.is_primary_variant.astype(str).str.lower().isin({"true", "1"})
        & pivots.snapshot.eq("pre_penetration")
        & pivots.timeframe_label.isin(["1d", "1w"])
    ].copy()
    primary_ranges = candidate_ranges.loc[
        candidate_ranges.is_primary_variant.astype(str).str.lower().isin({"true", "1"})
    ].copy()
    primary_fvg = fvg.loc[
        fvg.is_primary_variant.astype(str).str.lower().isin({"true", "1"})
    ].copy()
    intraday_fvg_tfs = sorted({int(x) for x in primary_fvg.poi_tf.unique()})
    daily_fvgs, daily_context, daily_event_summary, daily_fvg_summary = build_daily_fvg_inventory()
    daily_fvg_status = "separate_1380m_daily_inventory_available_history_truncated"

    rows = []
    for event in events.to_dict("records"):
        event_id = str(event["event_id"])
        event_pivots = primary_pivots.loc[primary_pivots.event_id.eq(event_id)].copy()
        event_ranges = primary_ranges.loc[primary_ranges.event_id.eq(event_id)].copy()
        refs = []
        event_pivots = event_pivots.sort_values(
            ["timeframe_label", "pivot_et", "side", "pivot_width"],
            key=lambda col: col.map(TF_ORDER) if col.name == "timeframe_label" else col,
        )
        for pivot in event_pivots.to_dict("records"):
            refs.append(
                f"{pivot['timeframe_label']}:w{pivot['pivot_width']}:{pivot['side']}:"
                f"{float(pivot['price']):.2f}@{pivot['pivot_et']}"
            )
        range_counts = {
            tf: int(event_ranges.timeframe_label.eq(tf).sum())
            for tf in ("1w", "1d", "4h", "1h", "15m")
        }
        event_daily_fvgs = daily_context.loc[daily_context.event_id.astype(str).eq(event_id)].copy()
        daily_fvg_counts = {symbol: int(event_daily_fvgs.symbol.eq(symbol).sum()) for symbol in ("MNQ", "NQ", "ES")}
        daily_fvg_refs = {
            symbol: ";".join(event_daily_fvgs.loc[event_daily_fvgs.symbol.eq(symbol), "daily_fvg_id"].astype(str))
            for symbol in ("MNQ", "NQ", "ES")
        }
        row = {
            "event_id": event_id,
            "trading_date": str(event["trading_date"]),
            "decision_et": str(event["decision_et"]),
            "direction": str(event["direction"]),
            "weekly_context_status": str(event["weekly_context_status"]),
            "weekly_bar_count": int(event["weekly_bar_count"]),
            "candidate_daily_weekly_pivot_count": int(len(event_pivots)),
            "candidate_daily_weekly_pivot_refs": ";".join(refs),
            "candidate_range_count_1w": range_counts["1w"],
            "candidate_range_count_1d": range_counts["1d"],
            "candidate_range_count_4h": range_counts["4h"],
            "candidate_range_count_1h": range_counts["1h"],
            "candidate_range_count_15m": range_counts["15m"],
            "daily_fvg_inventory_status": daily_fvg_status,
            "candidate_daily_fvg_count_mnq": daily_fvg_counts["MNQ"],
            "candidate_daily_fvg_count_nq": daily_fvg_counts["NQ"],
            "candidate_daily_fvg_count_es": daily_fvg_counts["ES"],
            "candidate_daily_fvg_refs_mnq": daily_fvg_refs["MNQ"],
            "candidate_daily_fvg_refs_nq": daily_fvg_refs["NQ"],
            "candidate_daily_fvg_refs_es": daily_fvg_refs["ES"],
            "daily_fvg_sample_history_start": daily_fvg_summary["sample_history_start"],
            "daily_fvg_sample_history_complete": daily_fvg_summary["sample_history_complete"],
            "daily_fvg_inventory_total_candidates": daily_fvg_summary["total_daily_fvg_candidates"],
            "daily_fvg_event_context_rows": daily_fvg_summary["event_context_rows"],
            "daily_fvg_inventory_path": "reports/fede_b2026_daily_fvg_candidates_2026-12-03.csv",
            "daily_fvg_event_context_path": "reports/fede_b2026_daily_fvg_event_context_2026-12-03.csv",
            "current_fvg_poi_timeframes_minutes": ";".join(str(x) for x in intraday_fvg_tfs),
            "source_scope_reference": "Day32 Daily definitions; Day22 4H worked example; retain timeframe",
            "manual_analysis_timeframe": "",
            "manual_selected_external_swing_ref": "",
            "manual_selected_internal_liquidity_ref": "",
            "manual_structure_break_ref": "",
            "source_frame_reference": "",
            "source_audio_timestamp": "",
            "reviewer_rationale": "",
            "review_status": "pending",
        }
        rows.append(row)
    review = pd.DataFrame(rows)
    manual_fields = [
        "manual_analysis_timeframe", "manual_selected_external_swing_ref",
        "manual_selected_internal_liquidity_ref", "manual_structure_break_ref",
        "source_frame_reference", "source_audio_timestamp", "reviewer_rationale",
    ]
    if review[manual_fields].astype(str).apply(lambda col: col.str.strip().ne("")).any().any():
        raise ValueError("manual external/internal review fields must remain blank")
    if not review.review_status.eq("pending").all():
        raise ValueError("external/internal review rows must remain pending")
    summary = {
        "rows": int(len(review)),
        "manual_fields": int(len(manual_fields)),
        "manual_fields_populated": 0,
        "daily_fvg_inventory_available": True,
        "daily_fvg_inventory_candidates": int(len(daily_fvgs)),
        "daily_fvg_event_context_rows": int(len(daily_context)),
        "daily_fvg_history_complete": bool(daily_fvg_summary["sample_history_complete"]),
        "daily_fvg_sample_history_start": daily_fvg_summary["sample_history_start"],
        "current_fvg_poi_timeframes_minutes": intraday_fvg_tfs,
        "source_semantics": SOURCE_SEMANTICS,
    }
    return review, summary


def write_report():
    ranges, summary = build_nesting()
    review, review_summary = build_external_internal_review()
    OUTPUT_REVIEW_CSV.parent.mkdir(exist_ok=True)
    review.to_csv(OUTPUT_REVIEW_CSV, index=False, lineterminator="\n")
    summary["source_semantics"] = SOURCE_SEMANTICS
    summary["external_internal_review_worksheet"] = review_summary
    REPORTS.mkdir(exist_ok=True)
    ranges.to_csv(OUTPUT_CSV, index=False)
    OUTPUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [
        "# Fede B-2026 - Candidate range nesting review",
        "",
        "Fecha: 2026-12-03",
        "",
        "Este inventario mide contencion geometrica entre rangos candidatos confirmados de distintas temporalidades. No asigna etiquetas external/internal.",
        "",
        f"- Rangos candidatos principales: {summary['primary_candidate_ranges']}",
        f"- Eventos principales: {summary['unique_primary_events']}",
        f"- Rangos contenidos por al menos un candidato de TF superior: {summary['candidate_ranges_contained_by_any_higher_tf_candidate']}",
        f"- Rangos que contienen al menos un candidato de TF inferior: {summary['candidate_ranges_containing_any_lower_tf_candidate']}",
        f"- Rangos con ambas relaciones: {summary['candidate_ranges_with_both_relations']}",
        "",
        "| TF | Rangos | Contenidos por TF superior | Contienen TF inferior | Ambas relaciones |",
        "|---|---:|---:|---:|---:|",
    ]
    for tf in ("1w", "1d", "4h", "1h", "15m"):
        item = summary["by_timeframe"].get(tf, {})
        lines.append(
            f"| {tf} | {item.get('candidate_ranges', 0)} | "
            f"{item.get('contained_by_higher_tf_candidate', 0)} | "
            f"{item.get('contains_lower_tf_candidates', 0)} | {item.get('both_relations', 0)} |"
        )
    lines += [
        "",
        "## Interpretacion permitida",
        "",
        "- La contencion indica que los limites de un candidato de TF superior abarcan completamente otro rango candidato de TF inferior.",
        "- Esta relacion ayuda a inspeccionar posibles jerarquias de rango, pero no decide cual swing define el dealing range.",
        "- Un candidato puede estar contenido por varios rangos superiores o contener varios rangos inferiores; por eso no se fuerza una jerarquia unica.",
        "",
        "## Definiciones de fuente por temporalidad (no inferidas por contencion)",
        "",
        "- Day 32, marco diario: liquidez externa = swing high/low diario relevante; liquidez interna = FVG diario de tres velas.",
        "- Day 22, ejemplo 4H: el low 4H relevante es externo; el movimiento dentro del ultimo high/low relevante de 4H es interno.",
        "- Conservar la temporalidad en cada etiqueta. Un rango que contiene otro no se convierte automaticamente en estructura externa, y el rango contenido no se convierte automaticamente en liquidez interna.",
        "- Day 22 dice que una compra contratendencia espera un quiebre relevante en 1H/4H o un quiebre 15m que venga de una zona muy relevante; el ejemplo favorece mientras tanto la tendencia demostrada.",
        "",
        "## Hoja manual por evento", "",
        f"- Filas de eventos: {review_summary['rows']}",
        f"- Campos manuales: {review_summary['manual_fields']}; completados: {review_summary['manual_fields_populated']}",
        f"- Inventario Daily FVG separado disponible: {review_summary['daily_fvg_inventory_available']} ({review_summary['daily_fvg_inventory_candidates']} candidatos; {review_summary['daily_fvg_event_context_rows']} contextos evento)",
        f"- Historial Daily FVG completo: {review_summary['daily_fvg_history_complete']}; comienza {review_summary['daily_fvg_sample_history_start']}",
        f"- Temporalidades del extracto FVG POI intrad?a (minutos): {', '.join(str(x) for x in review_summary['current_fvg_poi_timeframes_minutes'])}",
        f"- CSV: {OUTPUT_REVIEW_CSV.relative_to(ROOT).as_posix()}",
        "",
        "## Estado",
        "",
        "Cero adjudicaciones external/internal; cero Protected High/Low; cero señales u operaciones.",
        "",
        f"- CSV: {OUTPUT_CSV.relative_to(ROOT).as_posix()}",
        f"- JSON: {OUTPUT_JSON.relative_to(ROOT).as_posix()}",
        "- Script: fede_b2026_range_nesting_review.py",
        "- Test: test_fede_b2026_range_nesting_review.py",
        f"- Hoja manual external/internal: {OUTPUT_REVIEW_CSV.relative_to(ROOT).as_posix()}",
        "",
    ]
    OUTPUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return ranges, summary


if __name__ == "__main__":
    write_report()
