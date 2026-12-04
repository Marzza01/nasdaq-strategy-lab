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

## Definiciones de fuente por temporalidad (no inferidas por contencion)

- Day 32, marco diario: liquidez externa = swing high/low diario relevante; liquidez interna = FVG diario de tres velas.
- Day 22, ejemplo 4H: el low 4H relevante es externo; el movimiento dentro del ultimo high/low relevante de 4H es interno.
- Conservar la temporalidad en cada etiqueta. Un rango que contiene otro no se convierte automaticamente en estructura externa, y el rango contenido no se convierte automaticamente en liquidez interna.
- Day 22 dice que una compra contratendencia espera un quiebre relevante en 1H/4H o un quiebre 15m que venga de una zona muy relevante; el ejemplo favorece mientras tanto la tendencia demostrada.

## Hoja manual por evento

- Filas de eventos: 6
- Campos manuales: 7; completados: 0
- Inventario Daily FVG separado disponible: True (88 candidatos; 242 contextos evento)
- Historial Daily FVG completo: False; comienza 2026-05-26
- Temporalidades del extracto FVG POI intrad?a (minutos): 5, 15, 60, 240
- CSV: reports/fede_b2026_external_internal_review_2026-12-03.csv

## Estado

Cero adjudicaciones external/internal; cero Protected High/Low; cero señales u operaciones.

- CSV: reports/fede_b2026_range_nesting_candidates_2026-12-03.csv
- JSON: reports/fede_b2026_range_nesting_review_2026-12-03.json
- Script: fede_b2026_range_nesting_review.py
- Test: test_fede_b2026_range_nesting_review.py
- Hoja manual external/internal: reports/fede_b2026_external_internal_review_2026-12-03.csv
