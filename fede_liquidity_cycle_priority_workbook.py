"""Build and export a focused Excel adjudication workbook for Fede's first 122 candidates.

The workbook is a human-review aid. It does not assign strategy labels or trade outcomes.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Any

from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

from fede_b2026_review_schema import CHOICES, FIELDS, LABELS

ROOT = Path(__file__).resolve().parent
QUEUE = ROOT / "reports" / "fede_liquidity_cycle_review_queue"
TEMPLATE = QUEUE / "fede_liquidity_cycle_adjudication_template_423.csv"
TRIAGE = QUEUE / "fede_liquidity_cycle_variant_triage_423.csv"
WORKBOOK = QUEUE / "fede_liquidity_cycle_priority_review_122.xlsx"
EXPORTED_CSV = QUEUE / "fede_liquidity_cycle_priority_adjudications_122.csv"
REVIEW_SHEET = "Prioridad 122"
INSTRUCTIONS_SHEET = "Instrucciones"

META_FIELDS = [
    "event_id", "queue_event_id", "trading_date", "window", "priority_bucket",
    "candidate_rank_in_window", "candidate_timestamp", "sweep_level_name",
    "sweep_level_price", "sweep_direction", "candidate_timeframe_minutes",
    "timeframe_variant_count", "review_tier", "single_total_fvg_timeframes",
    "single_untouched_fvg_timeframes", "single_not_fully_filled_fvg_timeframes",
    "minutes_sweep_to_ifvg_inversion", "minutes_ifvg_created_before_sweep",
    "candidate_target_name_proxy", "candidate_target_price_proxy",
    "candidate_target_distance_points_proxy", "fvg_path_count_geometry",
    "fvg_path_count_untouched_proxy", "chart_open",
]
WORKBOOK_FIELDS = META_FIELDS + FIELDS
FINAL_REVIEW_STATUSES = {"adjudicated_valid", "adjudicated_invalid"}


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader), list(reader.fieldnames or [])


def write_csv(path: Path, rows: list[dict[str, str]], headers: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def build_workbook(
    template_csv: Path = TEMPLATE,
    triage_csv: Path = TRIAGE,
    output: Path = WORKBOOK,
    root: Path = ROOT,
    expected_candidates: int | None = 122,
    expected_groups: int | None = 114,
    expected_tie_groups: int | None = 8,
) -> dict[str, Any]:
    template_rows, template_headers = read_csv(template_csv)
    triage_rows, _ = read_csv(triage_csv)
    if len({r.get("event_id", "") for r in template_rows}) != len(template_rows):
        raise ValueError("full adjudication template contains duplicate event IDs")
    if len({r.get("event_id", "") for r in triage_rows}) != len(triage_rows):
        raise ValueError("triage contains duplicate event IDs")
    template_by_id = {r["event_id"]: r for r in template_rows}
    triage_by_id = {r["event_id"]: r for r in triage_rows}
    selected = [
        row for row in template_rows
        if row.get("priority_bucket") in {"first_candidate", "first_candidate_tie"}
    ]
    selected.sort(key=lambda r: (
        r.get("trading_date", ""),
        r.get("window", ""),
        r.get("candidate_timestamp", ""),
        r.get("event_id", ""),
    ))
    ids = [r["event_id"] for r in selected]
    if len(ids) != len(set(ids)):
        raise ValueError("priority workbook selection contains duplicate IDs")
    if expected_candidates is not None and len(selected) != expected_candidates:
        raise ValueError(f"expected {expected_candidates} first/tied candidates; found {len(selected)}")
    groups = {(r["trading_date"], r["window"]) for r in selected}
    ties = {
        (r["trading_date"], r["window"])
        for r in selected if r.get("priority_bucket") == "first_candidate_tie"
    }
    if expected_groups is not None and len(groups) != expected_groups:
        raise ValueError(f"expected {expected_groups} date/window groups; found {len(groups)}")
    if expected_tie_groups is not None and len(ties) != expected_tie_groups:
        raise ValueError(f"expected {expected_tie_groups} exact-time tie groups; found {len(ties)}")

    workbook = Workbook()
    instructions = workbook.active
    instructions.title = INSTRUCTIONS_SHEET
    instructions.sheet_view.showGridLines = False
    instructions.column_dimensions["A"].width = 31
    instructions.column_dimensions["B"].width = 112
    instructions.append(["Fede B-2026 · revisión rápida de candidatos iniciales", ""])
    instructions.append(["Alcance", f"{len(selected)} candidatos iniciales/empatados de {len(template_rows)} eventos totales; {len(groups)} ventanas y {len(ties)} empates exactos."])
    instructions.append(["Objetivo", "Adjudicar primero el primer candidato de cada ventana. No revisar alternativas posteriores hasta que los candidatos anteriores queden finalizados."])
    instructions.append(["Orden de modelos", "Manipulación → continuación → retroceso, según la estrategia 2026. El tercer modelo sigue siendo especialmente dependiente de evidencia visual; no forzar etiquetas."])
    instructions.append(["Cómo revisar", "Abrir el gráfico desde la columna chart_open. Revisar contexto semanal/diario/4H/1H, Daily Bias, liquidez externa, POI, IFVG y objetivo. Registrar solo lo que la evidencia permita confirmar."])
    instructions.append(["Cómo completar", "Usar los desplegables cuando existan. Los campos de texto libre requieren una explicación verificable. Registrar source_video_timestamp y reviewer_notes para cada adjudicación final."])
    instructions.append(["Estado final", "adjudicated_valid = setup validado visualmente; adjudicated_invalid = no-trade o candidato inválido. needs_source e inconclusive no cierran la adjudicación. No dejar un candidato válido sin revisar los empates exactos de su ventana."])
    instructions.append(["Exportar y validar", "Guardar el libro. Ejecutar VALIDAR_PRIORITARIOS_FEDE_122.cmd. El script exporta solo filas con anotaciones y valida contra la plantilla completa de 423 eventos."])
    instructions.append(["Regla cronológica", "Un candidato inicial no espera a los posteriores. En empates exactos, todos deben revisarse; dos candidatos válidos empatados bloquean la sesión. Un candidato válido bloquea las alternativas posteriores de esa misma ventana."])
    instructions.append(["Límites", "La hoja no genera señales, no inventa Daily Bias ni claridad visual, y no calcula P&L. Un PASS incremental solo significa QA de evidencia; no es un backtest ni autoriza dinero real."])
    instructions.append(["Riesgo fuente", "La regla primaria 2026 documenta 0,5–0,7 % de riesgo por operación y máximo un trade por sesión. No fijar un valor distinto ni asumir que el BE/TP tiene un trigger universal."])
    instructions.append(["Campos", f"{len(FIELDS)} campos manuales por evento. Todos empiezan vacíos intencionalmente."])
    instructions.freeze_panes = "A2"
    for cell in instructions[1]:
        cell.font = Font(bold=True, size=15, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="17365D")
    for row in range(2, instructions.max_row + 1):
        instructions.cell(row, 1).font = Font(bold=True, color="17365D")
        instructions.cell(row, 1).fill = PatternFill("solid", fgColor="D9EAF7")
        instructions.cell(row, 2).alignment = Alignment(wrap_text=True, vertical="top")
        instructions.row_dimensions[row].height = 38

    ws = workbook.create_sheet(REVIEW_SHEET)
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "G2"
    ws.append(WORKBOOK_FIELDS)
    ws.auto_filter.ref = f"A1:{ws.cell(1, len(WORKBOOK_FIELDS)).column_letter}{len(selected)+1}"
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF", size=10)
        cell.fill = PatternFill("solid", fgColor="17365D")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[1].height = 48

    for source in selected:
        triage = triage_by_id.get(source.get("queue_event_id") or source["event_id"])
        if triage is None:
            raise ValueError(f"{source['event_id']}: missing cross-timeframe triage row")
        chart_rel = source.get("chart_path", "")
        chart_file = root / chart_rel
        if not chart_file.is_file():
            raise FileNotFoundError(f"{source['event_id']}: missing chart {chart_rel}")
        values: dict[str, Any] = {}
        for field in META_FIELDS:
            if field == "chart_open":
                values[field] = "Abrir gráfico"
            elif field == "event_id":
                values[field] = source.get(field, "")
            elif field in triage:
                values[field] = triage[field]
            else:
                values[field] = source.get(field, "")
        values["chart_open"] = "Abrir gráfico"
        for field in FIELDS:
            values[field] = ""
        row_values = [values.get(field, "") for field in WORKBOOK_FIELDS]
        ws.append(row_values)
        row_num = ws.max_row
        chart_cell = ws.cell(row_num, WORKBOOK_FIELDS.index("chart_open") + 1)
        chart_cell.hyperlink = str(chart_file.resolve())
        chart_cell.style = "Hyperlink"
        chart_cell.alignment = Alignment(horizontal="center")
        for col_num, field in enumerate(WORKBOOK_FIELDS, 1):
            cell = ws.cell(row_num, col_num)
            cell.alignment = Alignment(vertical="top", wrap_text=field in FIELDS or field in {"event_id", "candidate_timestamp"})
            if field in FIELDS:
                cell.fill = PatternFill("solid", fgColor="FFFDF2")
            elif field != "chart_open":
                cell.fill = PatternFill("solid", fgColor="F1F5F9")
        ws.row_dimensions[row_num].height = 34

    widths = {
        "event_id": 43, "queue_event_id": 23, "trading_date": 13, "window": 22,
        "priority_bucket": 22, "candidate_rank_in_window": 13, "candidate_timestamp": 27,
        "sweep_level_name": 20, "sweep_level_price": 15, "sweep_direction": 14,
        "candidate_timeframe_minutes": 12, "timeframe_variant_count": 12,
        "review_tier": 37, "single_total_fvg_timeframes": 17,
        "single_untouched_fvg_timeframes": 20, "single_not_fully_filled_fvg_timeframes": 22,
        "minutes_sweep_to_ifvg_inversion": 16, "minutes_ifvg_created_before_sweep": 17,
        "candidate_target_name_proxy": 24, "candidate_target_price_proxy": 16,
        "candidate_target_distance_points_proxy": 17, "fvg_path_count_geometry": 14,
        "fvg_path_count_untouched_proxy": 15, "chart_open": 17,
    }
    for field in WORKBOOK_FIELDS:
        col = WORKBOOK_FIELDS.index(field) + 1
        ws.column_dimensions[ws.cell(1, col).column_letter].width = widths.get(field, 24 if field in FIELDS else 16)
    for field, choices in CHOICES.items():
        col = WORKBOOK_FIELDS.index(field) + 1
        letter = ws.cell(1, col).column_letter
        if choices:
            formula = '"' + ",".join(str(value) for value in choices) + '"'
            validation = DataValidation(type="list", formula1=formula, allow_blank=True)
            validation.errorTitle = "Valor no permitido"
            validation.error = "Selecciona una opción de la lista o deja el campo vacío."
            validation.promptTitle = LABELS.get(field, field)
            validation.prompt = "Opciones: " + ", ".join(choices)
            ws.add_data_validation(validation)
            validation.add(f"{letter}2:{letter}{len(selected)+1}")
    for field in FIELDS:
        col = WORKBOOK_FIELDS.index(field) + 1
        letter = ws.cell(1, col).column_letter
        comment = LABELS.get(field, field)
        choices = CHOICES.get(field)
        if choices:
            comment += "\nValores permitidos: " + ", ".join(choices)
        else:
            comment += "\nTexto libre: registrar evidencia verificable, no inferencias."
        for row_num in range(2, len(selected)+2):
            ws.cell(row_num, col).comment = Comment(comment, "MEME RADAR / Fede research")
    status_col = ws.cell(1, WORKBOOK_FIELDS.index("review_status")+1).column_letter
    ws.conditional_formatting.add(
        f"{status_col}2:{status_col}{len(selected)+1}",
        FormulaRule(formula=[f'{status_col}2="adjudicated_valid"'], fill=PatternFill("solid", fgColor="C6EFCE"))
    )
    ws.conditional_formatting.add(
        f"{status_col}2:{status_col}{len(selected)+1}",
        FormulaRule(formula=[f'{status_col}2="adjudicated_invalid"'], fill=PatternFill("solid", fgColor="FFC7CE"))
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output)
    return {
        "status": "PASS",
        "workbook": str(output.relative_to(root)),
        "selected_candidates": len(selected),
        "date_window_groups": len(groups),
        "exact_time_tie_groups": len(ties),
        "first_candidate_rows": sum(r.get("priority_bucket") == "first_candidate" for r in selected),
        "tied_first_candidate_rows": sum(r.get("priority_bucket") == "first_candidate_tie" for r in selected),
        "manual_fields_per_candidate": len(FIELDS),
        "manual_fields_all_blank": True,
        "charts_verified_and_linked": len(selected),
        "dropdown_fields": len(CHOICES),
        "source_template_events": len(template_rows),
    }


def export_workbook(
    workbook_path: Path = WORKBOOK,
    template_csv: Path = TEMPLATE,
    output_csv: Path = EXPORTED_CSV,
) -> dict[str, Any]:
    template_rows, headers = read_csv(template_csv)
    template_by_id = {r["event_id"]: r for r in template_rows}
    workbook = load_workbook(workbook_path, data_only=True, read_only=False)
    if REVIEW_SHEET not in workbook.sheetnames:
        raise ValueError(f"missing sheet {REVIEW_SHEET!r}")
    ws = workbook[REVIEW_SHEET]
    workbook_headers = [str(c.value or "") for c in ws[1]]
    missing = sorted(set(META_FIELDS + FIELDS) - set(workbook_headers))
    if missing:
        raise ValueError(f"workbook missing required columns: {missing}")
    col_index = {name: i+1 for i, name in enumerate(workbook_headers)}
    exported: list[dict[str, str]] = []
    seen: set[str] = set()
    expected_ids = {
        r["event_id"] for r in template_rows
        if r.get("priority_bucket") in {"first_candidate", "first_candidate_tie"}
    }
    for row_num in range(2, ws.max_row + 1):
        event_id = str(ws.cell(row_num, col_index["event_id"]).value or "").strip()
        if not event_id:
            continue
        if event_id in seen:
            raise ValueError(f"duplicate event ID in workbook: {event_id}")
        seen.add(event_id)
        if event_id not in expected_ids or event_id not in template_by_id:
            raise ValueError(f"unknown or non-priority event ID in workbook: {event_id}")
        source = template_by_id[event_id]
        for immutable in ("candidate_timestamp", "queue_event_id", "chart_path"):
            if immutable in col_index:
                supplied = str(ws.cell(row_num, col_index[immutable]).value or "").strip()
                expected = str(source.get(immutable, "") or "").strip()
                if supplied != expected:
                    raise ValueError(f"{event_id}: immutable {immutable} was changed")
        output_row = dict(source)
        has_annotation = False
        for field in FIELDS:
            value = ws.cell(row_num, col_index[field]).value
            text = "" if value is None else str(value).strip()
            output_row[field] = text
            has_annotation = has_annotation or bool(text)
        if has_annotation:
            exported.append(output_row)
    if seen != expected_ids:
        missing_ids = sorted(expected_ids - seen)
        raise ValueError(f"workbook is missing priority event rows: {missing_ids[:10]}")
    write_csv(output_csv, exported, headers)
    return {
        "status": "PASS",
        "workbook_rows": len(seen),
        "priority_candidates_expected": len(expected_ids),
        "rows_exported_with_annotations": len(exported),
        "rows_still_blank": len(seen) - len(exported),
        "csv": str(output_csv),
        "template_headers_preserved": len(headers),
        "manual_fields_per_row": len(FIELDS),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--export", action="store_true")
    parser.add_argument("--workbook", type=Path, default=WORKBOOK)
    parser.add_argument("--csv", type=Path, default=EXPORTED_CSV)
    args = parser.parse_args()
    if args.export:
        result = export_workbook(args.workbook, TEMPLATE, args.csv)
    else:
        result = build_workbook()
    print(__import__("json").dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
