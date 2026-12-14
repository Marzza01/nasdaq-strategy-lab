# Docs Modelo de Fede — v14 extracted package

This directory preserves the extracted v14 Fede source package. It is a reference/research package and is not automatically part of the root project's runtime.

## Package inventory
- 548 files: 539 Markdown documents, 8 Python files and one JSON template.
- `MASTER_AUDIT.md`: consolidated source/methodology audit record.
- `PROGRESS.md`: consolidated package progress record.
- `Fede_Source_Coverage_Matrix_v*.md`: versioned source-coverage matrix history. Use `PROGRESS.md` and the active GitHub Issue #1 for the current project state; do not assume the highest-numbered historical matrix is automatically authoritative.
- `Fede_Day*` and `Fede_Bootcamp_Day*`: Bootcamp day-by-day source reviews.
- `Fede_2024*` and `Fede_2025*`: historical methodology reviews; keep separate from definitive 2026 rules.
- `Fede_2026*` and `Fede_B2026*`: definitive-2026 and B2026 source/reconciliation records.

## Python source and tests preserved here
Four source modules:
- `fede_2026_model_adjudication.py`
- `fede_2026_risk_guard.py`
- `fede_2026_strategy_guard.py`
- `fede_b2026_10s_1m_source_reconciliation.py`

Four associated tests:
- `test_fede_2026_model_adjudication.py`
- `test_fede_2026_risk_guard.py`
- `test_fede_2026_strategy_guard.py`
- `test_fede_b2026_10s_1m_source_reconciliation.py`

These modules/tests remain in the v14 package. They have not been moved into `src/` or the root test suite. Audit their imports, data paths and dependencies before any integration.

## Provenance
The original v14 ZIP is preserved at the parent `Fede_2026_Integrated_Updated_2026-12-06_v14.zip`; source snapshot and hash details are recorded in `docs/REPOSITORY_COMPLETENESS_AUDIT_2026-12-07.md` and the parent package README.
