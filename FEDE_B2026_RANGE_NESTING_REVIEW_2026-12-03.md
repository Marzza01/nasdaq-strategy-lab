# Fede B-2026 - Candidate range nesting review

Fecha: 2026-12-03

Este inventario mide contencion geometrica entre rangos candidatos confirmados de distintas temporalidades. No asigna etiquetas external/internal.

- Rangos candidatos principales: 137
- Eventos principales: 6
- Rangos contenidos por al menos un candidato de TF superior: 78
- Rangos que contienen al menos un candidato de TF inferior: 47
- Rangos con ambas relaciones: 35

| TF | Rangos | Contenidos por TF superior | Contienen TF inferior | Ambas relaciones |
|---|---:|---:|---:|---:|
| 1w | 1 | 0 | 1 | 0 |
| 1d | 22 | 4 | 7 | 0 |
| 4h | 19 | 11 | 11 | 7 |
| 1h | 47 | 31 | 28 | 28 |
| 15m | 48 | 32 | 0 | 0 |

## Interpretacion permitida

- La contencion indica que los limites de un candidato de TF superior abarcan completamente otro rango candidato de TF inferior.
- Esta relacion ayuda a inspeccionar posibles jerarquias de rango, pero no decide cual swing define el dealing range.
- Un candidato puede estar contenido por varios rangos superiores o contener varios rangos inferiores; por eso no se fuerza una jerarquia unica.

## Estado

Cero adjudicaciones external/internal; cero Protected High/Low; cero señales u operaciones.

- CSV: reports/fede_b2026_range_nesting_candidates_2026-12-03.csv
- JSON: reports/fede_b2026_range_nesting_review_2026-12-03.json
- Script: fede_b2026_range_nesting_review.py
- Test: test_fede_b2026_range_nesting_review.py
