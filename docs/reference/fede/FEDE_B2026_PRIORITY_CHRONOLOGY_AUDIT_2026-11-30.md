# B-2026 — auditoría de cronología de los siete candidatos

Fecha: 2026-11-30

## Resultado

- Filas candidatas: 7
- Eventos únicos de liquidez: 6
- Filas alineadas con su ventana: 4
- Filas con penetración fuera de ventana o en otra ventana: 3
- Recuperaciones en la misma vela: 3
- Recuperaciones demoradas dentro de la misma ventana: 1
- Filas duplicadas por temporalidad del mismo barrido: 2

## Clasificación por candidato

| Fecha | Ventana | TF IFVG | Penetración ET | Recuperación ET | Diferencia | Clasificación |
|---|---|---:|---|---|---:|---|
| 2026-06-03 | ny_am_0930_1100 | 1m | 09:50 | 09:50 | 0 min | same_window_same_bar_reclaim |
| 2026-10-07 | ny_am_0930_1100 | 1m | 10:26 | 10:26 | 0 min | same_window_same_bar_reclaim |
| 2026-10-14 | asia_0800_0930 | 1m | 08:36 | 08:36 | 0 min | same_window_same_bar_reclaim |
| 2026-07-31 | ny_am_0930_1100 | 5m | 10:07 | 10:21 | 14 min | same_window_delayed_reclaim |
| 2026-08-07 | ny_am_0930_1100 | 5m | 08:31 | 09:58 | 87 min | cross_window_or_outside_penetration |
| 2026-09-25 | ny_am_0930_1100 | 5m | 01:32 | 09:30 | 478 min | cross_window_or_outside_penetration |
| 2026-09-25 | ny_am_0930_1100 | 15m | 01:32 | 09:30 | 478 min | cross_window_or_outside_penetration |

## Criterios y límites

- La alineación de ventana es una comprobación cronológica de ingeniería para priorizar la revisión, no una regla nueva atribuida a Fede.
- Los casos entre ventanas o fuera de ellas quedan en revisión manual; no se descartan automáticamente.
- La fuente no fija un máximo universal para el retraso de recuperación ni para la antigüedad del FVG.
- Dos temporalidades del mismo nivel y recuperación se agrupan como un solo evento de liquidez, respetando el límite de una operación por ventana.
- Cierre del cuerpo del IFVG verificado no significa que Daily Bias, POI, target, modelo, entrada, stop, BE y TP estén validados.
- No se generan señales, operaciones, P&L ni autorización de dinero real.

## Archivos

- reports\fede_b2026_priority_chronology_audit_2026-11-30.csv
- reports\fede_b2026_priority_chronology_summary_2026-11-30.json
- test_fede_b2026_priority_chronology_audit.py
