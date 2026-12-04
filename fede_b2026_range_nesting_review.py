"""Geometric containment inventory for candidate ranges; does not label external/internal structure."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
SOURCE = REPORTS / "fede_b2026_structure_range_candidates_2026-12-03.csv"
OUTPUT_CSV = REPORTS / "fede_b2026_range_nesting_candidates_2026-12-03.csv"
OUTPUT_JSON = REPORTS / "fede_b2026_range_nesting_review_2026-12-03.json"
OUTPUT_MD = ROOT / "FEDE_B2026_RANGE_NESTING_REVIEW_2026-12-03.md"
TF_ORDER = {"15m": 0, "1h": 1, "4h": 2, "1d": 3, "1w": 4}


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


def write_report():
    ranges, summary = build_nesting()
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
        "## Estado",
        "",
        "Cero adjudicaciones external/internal; cero Protected High/Low; cero señales u operaciones.",
        "",
        f"- CSV: {OUTPUT_CSV.relative_to(ROOT).as_posix()}",
        f"- JSON: {OUTPUT_JSON.relative_to(ROOT).as_posix()}",
        "- Script: fede_b2026_range_nesting_review.py",
        "- Test: test_fede_b2026_range_nesting_review.py",
        "",
    ]
    OUTPUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return ranges, summary


if __name__ == "__main__":
    write_report()
