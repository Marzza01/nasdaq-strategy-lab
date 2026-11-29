# Fede B-2026 - paquete de revision visual

Estado: material de revision solamente. Sin senales ni backtest.

- Pares estructurales sweep/IFVG: 41
- Fechas de negociacion: 24
- Casos seleccionados para revision: 25
- Sweeps con confirmacion multi-TF: 9 (22 pares)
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

Se incluyen todos los candidatos con prioridad geometrica de FVG en el camino, todos los IFVG creados mas de 60 minutos antes del sweep y todos los pares de los sweeps confirmados en mas de un timeframe. La confluencia multi-TF es un criterio de revision, no una regla de entrada de Fede.

## Perfil temporal de los sweeps multi-TF

| Fecha | TF | Edad IFVG min-max (min) | Perfil temporal |
|---|---|---:|---|
| 2026-06-18 | 1,5,15 | 5 to 61 | mixed_fresh_and_old |
| 2026-06-24 | 1,5 | 4 to 8 | all_created_after_or_within_15m |
| 2026-07-27 | 1,5 | -20 to -13 | all_created_after_or_within_15m |
| 2026-07-30 | 1,5 | 3 to 3 | all_created_after_or_within_15m |
| 2026-07-31 | 1,5 | 11 to 16 | all_created_within_60m |
| 2026-08-07 | 1,5,15 | 73 to 117 | all_ifvg_older_than_60m |
| 2026-08-14 | 1,5,15 | 15 to 65 | mixed_fresh_and_old |
| 2026-09-23 | 1,5 | 1 to 3 | all_created_after_or_within_15m |
| 2026-09-25 | 1,5,15 | 465 to 479 | all_ifvg_older_than_60m |

## Casos seleccionados para revision

| Fecha | TF | Sweep ET | IFVG ET | Antiguedad al sweep (min) | Confirmaciones TF | Motivo |
|---|---:|---|---|---:|---:|---|
| 2026-06-03 | 1m | 09:50 | 09:55 | -3 | 1 | geometry_priority |
| 2026-06-18 | 1m | 09:31 | 09:34 | 5 | 3 | multi_timeframe_sweep_confirmation |
| 2026-06-18 | 5m | 09:31 | 09:35 | 16 | 3 | multi_timeframe_sweep_confirmation |
| 2026-06-18 | 15m | 09:31 | 09:45 | 61 | 3 | ifvg_over_60m_before_sweep;multi_timeframe_sweep_confirmation |
| 2026-06-24 | 1m | 09:49 | 09:51 | 8 | 2 | multi_timeframe_sweep_confirmation |
| 2026-06-24 | 5m | 09:49 | 09:55 | 4 | 2 | multi_timeframe_sweep_confirmation |
| 2026-07-27 | 1m | 10:22 | 10:46 | -20 | 2 | multi_timeframe_sweep_confirmation |
| 2026-07-27 | 5m | 10:22 | 10:55 | -13 | 2 | multi_timeframe_sweep_confirmation |
| 2026-07-30 | 1m | 10:03 | 10:08 | 3 | 2 | multi_timeframe_sweep_confirmation |
| 2026-07-30 | 5m | 10:03 | 10:10 | 3 | 2 | multi_timeframe_sweep_confirmation |
| 2026-07-31 | 1m | 10:21 | 10:36 | 16 | 2 | multi_timeframe_sweep_confirmation |
| 2026-07-31 | 5m | 10:21 | 10:30 | 11 | 2 | geometry_priority;multi_timeframe_sweep_confirmation |
| 2026-08-07 | 1m | 09:58 | 10:05 | 117 | 3 | ifvg_over_60m_before_sweep;multi_timeframe_sweep_confirmation |
| 2026-08-07 | 5m | 09:58 | 10:00 | 83 | 3 | geometry_priority;ifvg_over_60m_before_sweep;multi_timeframe_sweep_confirmation |
| 2026-08-07 | 15m | 09:58 | 10:00 | 73 | 3 | ifvg_over_60m_before_sweep;multi_timeframe_sweep_confirmation |
| 2026-08-14 | 1m | 08:05 | 08:12 | 19 | 3 | multi_timeframe_sweep_confirmation |
| 2026-08-14 | 5m | 08:05 | 08:15 | 15 | 3 | multi_timeframe_sweep_confirmation |
| 2026-08-14 | 15m | 08:05 | 08:15 | 65 | 3 | ifvg_over_60m_before_sweep;multi_timeframe_sweep_confirmation |
| 2026-09-23 | 1m | 10:21 | 10:35 | 3 | 2 | multi_timeframe_sweep_confirmation |
| 2026-09-23 | 5m | 10:21 | 10:35 | 1 | 2 | multi_timeframe_sweep_confirmation |
| 2026-09-25 | 1m | 09:30 | 09:31 | 479 | 3 | ifvg_over_60m_before_sweep;multi_timeframe_sweep_confirmation |
| 2026-09-25 | 5m | 09:30 | 10:05 | 475 | 3 | geometry_priority;ifvg_over_60m_before_sweep;multi_timeframe_sweep_confirmation |
| 2026-09-25 | 15m | 09:30 | 10:15 | 465 | 3 | geometry_priority;ifvg_over_60m_before_sweep;multi_timeframe_sweep_confirmation |
| 2026-10-07 | 1m | 10:26 | 10:28 | 4 | 1 | geometry_priority |
| 2026-10-14 | 1m | 08:36 | 08:47 | -6 | 1 | geometry_priority |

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
- fede_b2026_htf_context_matrix_25.csv: OHLC de las ultimas tres velas 4H/1H/15m completas disponibles al IFVG; descriptores, no clasificacion de bias. Los graficos agregan seis semanas y doce sesiones diarias previas completas.
- fede_b2026_multitimeframe_sweep_clusters_28.csv: 28 sweeps unicos agrupados por las temporalidades IFVG que los corroboran; descriptivo, no requisito de estrategia.
- No se producen estadisticas de operaciones ni afirmaciones de rendimiento.
