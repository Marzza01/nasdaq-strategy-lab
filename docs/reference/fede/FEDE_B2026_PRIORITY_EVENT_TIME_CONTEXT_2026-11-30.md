# B-2026 — contexto HTF causal en el momento del barrido

Fecha: 2026-11-30

## Resultado

- Eventos únicos: 6
- Eventos con contexto causal y mapeo de niveles completo: 6
- Eventos con contexto incompleto: 0
- Barridos que coinciden con su nivel previo: 6
- Objetivos proxy que coinciden con el nivel previo: 6
- Eventos con velas HTF completas anteriores al barrido: 6

## Matriz por evento

| Fecha | Penetración ET | Ventana real | 15m cerrado | 60m cerrado | 240m cerrado | Sweep/target | Estado |
|---|---|---|---|---|---|---|---|
| 2026-06-03 | 09:50 | ny_am_0930_1100 | 09:45 | 09:00 | 06:00 | ambos coinciden | causal_context_and_level_mapping_complete |
| 2026-07-31 | 10:07 | ny_am_0930_1100 | 10:00 | 10:00 | 10:00 | ambos coinciden | causal_context_and_level_mapping_complete |
| 2026-08-07 | 08:31 | asia_0800_0930 | 08:30 | 08:00 | 06:00 | ambos coinciden | causal_context_and_level_mapping_complete |
| 2026-09-25 | 01:32 | outside_strategy_windows | 01:30 | 01:00 | 22:00 | ambos coinciden | causal_context_and_level_mapping_complete |
| 2026-10-07 | 10:26 | ny_am_0930_1100 | 10:15 | 10:00 | 10:00 | ambos coinciden | causal_context_and_level_mapping_complete |
| 2026-10-14 | 08:36 | asia_0800_0930 | 08:30 | 08:00 | 06:00 | ambos coinciden | causal_context_and_level_mapping_complete |


## Contexto HTF disponible al cierre del IFVG (entrada candidata)

| Fecha | IFVG disponible ET | 15m cerrado | Edad 15m min | 60m cerrado | Edad 60m min | 240m cerrado | Edad 240m min |
|---|---|---|---:|---|---:|---|---:|
| 2026-06-03 | 09:55 | 09:45 | 10.0 | 09:00 | 55.0 | 06:00 | 235.0 |
| 2026-07-31 | 10:30 | 10:30 | 0.0 | 10:00 | 30.0 | 10:00 | 30.0 |
| 2026-08-07 | 10:00 | 10:00 | 0.0 | 10:00 | 0.0 | 10:00 | 0.0 |
| 2026-09-25 | 10:05 | 10:00 | 5.0 | 10:00 | 5.0 | 10:00 | 5.0 |
| 2026-10-07 | 10:28 | 10:15 | 13.0 | 10:00 | 28.0 | 10:00 | 28.0 |
| 2026-10-14 | 08:47 | 08:45 | 2.0 | 08:00 | 47.0 | 06:00 | 167.0 |

Estos snapshots son datos OHLC completos disponibles al cierre del IFVG. No interpretan estructura ni producen Daily Bias; se presentan para evitar reutilizar como si fuera actual un snapshot tomado al momento de la penetración.

## Reglas de causalidad

- Se selecciona la última vela 15m, 60m y 240m completamente cerrada antes del timestamp de disponibilidad del barrido.
- Se excluyen velas cuyo bucket_end sea posterior al evento, velas incompletas y velas con actual_last_timestamp igual o posterior al evento.
- El contexto diario/semanal procede de la fila de MNQ_daily_context de esa fecha, usando exclusivamente los campos previos y marcados como input-only.
- Los eventos con varias temporalidades IFVG se agrupan por evento de barrido; no se multiplican las oportunidades.
- No se deduce Daily Bias del color de las velas ni de PDCC.

## Limitaciones

- El snapshot entrega datos disponibles, no interpretación de estructura, protected swings, Order Flow ni reacción en POI.
- Un nivel coincidente no valida el setup ni corrige la clasificación de ventana.
- La adjudicación visual y el registro del revisor siguen pendientes para los seis eventos.
- No se habilita señal, backtest ni dinero real.

## Archivos

- reports\fede_b2026_priority_event_time_context_2026-11-30.csv
- reports\fede_b2026_priority_event_time_context_summary_2026-11-30.json
- fede_b2026_priority_event_time_context.py
- test_fede_b2026_priority_event_time_context.py
