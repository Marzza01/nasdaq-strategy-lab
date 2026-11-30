# Fede B-2026: ficha objetiva de los siete candidatos

Generado al cruzar tres CSV de investigacion por event_id y timestamp exacto.

**Importante:** este informe no adjudica modelos ni senales. PDH/PDL/PWH/PWL y los pivotes de sesion son familias de proxies distintas; ninguno se presenta como objetivo oficial de Fede. MFE/MAE son excursiones retrospectivas, no P&L.

| Fecha / ventana | IFVG | TF | Barrido | Zona FVG | Cierre IFVG | Objetivo diario/semanal | Tocado | Pivote de sesion alternativo | Tocado | MFE | MAE |
|---|---|---:|---:|---:|---:|---:|---|---|---|---:|---:|
| 2026-06-03 / ny_am_0930_1100 | 2026-06-03T09:55:00-04:00 | 1m | prev_week_high 30535.75 (-1) | 30585.75 - 30593.75 | 30572.5 | prev_day_low (254.75 pt) | No | session_pivot_low (77.0 pt) | No | 40.75 | 167.0 |
| 2026-07-31 / ny_am_0930_1100 | 2026-07-31T10:30:00-04:00 | 5m | prev_week_low 28212.5 (1) | 28192.25 - 28240.5 | 28250.75 | prev_day_high (159.25 pt) | No | session_pivot_high (141.25 pt) | No | 96.5 | 40.0 |
| 2026-08-07 / ny_am_0930_1100 | 2026-08-07T10:00:00-04:00 | 5m | prev_day_high 29686.25 (-1) | 29685.5 - 29738.0 | 29678.75 | prev_day_low (437.75 pt) | No | session_pivot_low (82.75 pt) | Si | 114.5 | 100.25 |
| 2026-09-25 / ny_am_0930_1100 | 2026-09-25T10:05:00-04:00 | 5m | prev_day_high 30827.5 (-1) | 30809.25 - 30838.0 | 30804.0 | prev_day_low (433.25 pt) | No | session_pivot_low (36.75 pt) | Si | 120.0 | 25.5 |
| 2026-09-25 / ny_am_0930_1100 | 2026-09-25T10:15:00-04:00 | 15m | prev_day_high 30827.5 (-1) | 30813.0 - 30846.25 | 30741.25 | prev_day_low (370.5 pt) | No | session_pivot_low (45.75 pt) | Si | 57.25 | 88.25 |
| 2026-10-07 / ny_am_0930_1100 | 2026-10-07T10:28:00-04:00 | 1m | prev_week_high 31282.75 (-1) | 31255.5 - 31260.75 | 31249.0 | prev_week_low (892.5 pt) | No | session_pivot_low (48.25 pt) | No | 42.5 | 31.75 |
| 2026-10-14 / asia_0800_0930 | 2026-10-14T08:47:00-04:00 | 1m | prev_day_low 30591.25 (1) | 30585.25 - 30588.5 | 30593.75 | prev_day_high (311.75 pt) | No | session_pivot_high (21.25 pt) | Si | 45.25 | 56.5 |

## Hallazgos

- Objetivo diario/semanal provisional tocado: 0/7.
- Pivote de sesion alternativo tocado: 4/7.
- Que un pivote alternativo se toque no demuestra que Fede lo utilice ni que existiera una operacion ejecutable y rentable.
- Los conteos FVG y las excursiones posteriores ayudan a priorizar la revision visual; no seleccionan automaticamente una entrada.
- Grupos fecha/ventana duplicados: 2026-09-25 ny_am_0930_1100. La regla de una operacion por ventana exige resolver la prioridad antes de contarlos como operaciones independientes.
- Los siete casos siguen sin adjudicacion. Daily Bias, modelo, POI, entrada, stop, break-even y take-profit permanecen sin confirmar.
