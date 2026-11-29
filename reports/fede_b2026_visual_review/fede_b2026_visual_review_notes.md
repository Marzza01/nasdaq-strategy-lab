# Fede B-2026 - paquete de revision visual

Estado: material de revision solamente. Sin senales ni backtest.

- Pares estructurales sweep/IFVG: 41
- Fechas de negociacion: 24
- Casos seleccionados para revision: 12
- IFVG creados mas de 60 minutos antes del sweep: 8
- IFVG creados despues del sweep: 16

## Antiguedad de creacion del IFVG

| Categoria temporal | Casos |
|---|---:|
| 0_to_15m_before_sweep | 14 |
| 15_to_60m_before_sweep | 3 |
| created_after_sweep | 16 |
| over_60m_before_sweep | 8 |

Estas categorias son diagnosticas, no reglas de la estrategia. La fuente revisada no define una edad maxima universal para IFVG; por eso las zonas antiguas no se descartan automaticamente.

## Seleccion de casos

Se incluyen todos los candidatos con prioridad geometrica de FVG en el camino y todos los IFVG creados mas de 60 minutos antes del sweep. Esto amplia la inspeccion visual sin cambiar las reglas del motor.

## Casos seleccionados para revision

| Fecha | TF | Sweep ET | IFVG ET | Antiguedad al sweep (min) | Motivo |
|---|---:|---|---|---:|---|
| 2026-06-03 | 1m | 09:50 | 09:55 | -3 | priority_1_single_untouched_geometric_zone |
| 2026-06-18 | 15m | 09:31 | 09:45 | 61 | standard_review |
| 2026-07-31 | 5m | 10:21 | 10:30 | 11 | priority_1_single_untouched_geometric_zone |
| 2026-08-07 | 1m | 09:58 | 10:05 | 117 | standard_review |
| 2026-08-07 | 5m | 09:58 | 10:00 | 83 | priority_1_single_untouched_geometric_zone |
| 2026-08-07 | 15m | 09:58 | 10:00 | 73 | standard_review |
| 2026-08-14 | 15m | 08:05 | 08:15 | 65 | standard_review |
| 2026-09-25 | 1m | 09:30 | 09:31 | 479 | standard_review |
| 2026-09-25 | 5m | 09:30 | 10:05 | 475 | priority_1_single_untouched_geometric_zone |
| 2026-09-25 | 15m | 09:30 | 10:15 | 465 | priority_2_single_not_fully_filled_geometric_zone |
| 2026-10-07 | 1m | 10:26 | 10:28 | 4 | priority_1_single_untouched_geometric_zone |
| 2026-10-14 | 1m | 08:36 | 08:47 | -6 | priority_1_single_untouched_geometric_zone |

## Revision manual requerida

1. Leer estructura semanal, diaria, 4H y 1H; anotar Daily Bias y si el contexto HTF es claro.
2. Confirmar si el nivel barrido es liquidez externa relevante y no solo un proxy del dia/semana anterior.
3. Identificar el POI real y comprobar si la reaccion coincide con la fuente.
4. Inspeccionar el IFVG en su timeframe y verificar inversion por cierre del cuerpo, no solo por mecha.
5. Determinar si hay un solo FVG visualmente claro en el camino al objetivo de liquidez confirmado; el conteo geometrico no lo sustituye.
6. Clasificar manipulacion, continuacion o retroceso solo despues de revisar explicitamente las oportunidades anteriores.
7. Registrar el timestamp exacto del video fuente o la evidencia grafica y las notas en el CSV de anotaciones.

## Archivos

- index.html: galeria visual de graficos.
- charts/: graficos SVG de cada candidato seleccionado.
- fede_b2026_event_temporal_audit_41.csv: timestamps de creacion, sweep e inversion de los 41 pares.
- fede_b2026_visual_annotations_template.csv: plantilla vacia para etiquetas manuales.
- fede_b2026_htf_context_matrix_12.csv: OHLC de las ultimas tres velas 4H/1H/15m completas disponibles al IFVG; descriptores, no clasificacion de bias.
- No se producen estadisticas de operaciones ni afirmaciones de rendimiento.
