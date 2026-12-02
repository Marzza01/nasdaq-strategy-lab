# Fede B-2026 — reconciliación de artefactos

Fecha de auditoría: 2026-12-01

- Eventos únicos reconciliados: 6
- Comprobaciones aprobadas: 48/48
- Eventos dentro de ventana candidata: 4/6
- Eventos fuera de ventana candidata: 2/6
- Contexto diario/semanal completo: 6/6
- Snapshots HTF causales al IFVG: 6/6
- Daily Bias adjudicados: 0
- Adjudicaciones manuales completadas: 0
- Señales / trades / P&L: 0 / 0 / no calculado

| Fecha | Ventana candidata | Ventana penetración | IFVG | Estado ventana | Relación FVG/reclaim |
|---|---|---|---:|---|---|
| 2026-06-03 | ny_am_0930_1100 | ny_am_0930_1100 | 1m | misma | fvg_created_after_reclaim |
| 2026-07-31 | ny_am_0930_1100 | ny_am_0930_1100 | 5m | misma | fvg_existed_before_reclaim |
| 2026-08-07 | ny_am_0930_1100 | asia_0800_0930 | 5m | FUERA | fvg_existed_before_reclaim |
| 2026-09-25 | ny_am_0930_1100 | outside_strategy_windows | 5m | FUERA | fvg_existed_before_reclaim |
| 2026-10-07 | ny_am_0930_1100 | ny_am_0930_1100 | 1m | misma | fvg_existed_before_reclaim |
| 2026-10-14 | asia_0800_0930 | asia_0800_0930 | 1m | misma | fvg_created_after_reclaim |

## Hallazgos que permanecen abiertos

- 2026-08-07 penetration is in Asia while the candidate is labelled NY AM; it remains outside-window.
- 2026-09-25 penetration is outside both candidate windows; the later reclaim/IFVG does not repair this.
- 2026-06-03 is a same-bar penetration/reclaim and the FVG was created after reclaim; chart-level causal linkage remains manual.
- Daily/weekly context and causal HTF snapshots being complete do not constitute Daily Bias, structure, POI, or setup adjudication.
- No signal, historical P&L, backtest trade, or live authorization is produced.

## Archivos

- reports\fede_b2026_artifact_reconciliation_2026-12-01.csv
- reports\fede_b2026_artifact_reconciliation_2026-12-01.json
- FEDE_B2026_ARTIFACT_RECONCILIATION_2026-12-01.md

## Endurecimiento de pruebas (2026-12-01)

La función de reconciliación acepta ahora rutas de artefactos inyectadas para pruebas. Se agregaron pruebas de mutación que alteran copias temporales de los insumos y verifican que la auditoría falle cerrada ante: discrepancia de timestamp IFVG, snapshot HTF no causal y estado Daily Bias adjudicado sin revisión. No se modificaron los artefactos fuente ni se añadieron decisiones manuales.

- Pruebas específicas de reconciliación: 10/10 aprobadas.
- Suite completa tras el cambio: 717/717 aprobadas.
- `git diff --check`: correcto.
- Sin señales, operaciones, P&L ni autorización de trading.
