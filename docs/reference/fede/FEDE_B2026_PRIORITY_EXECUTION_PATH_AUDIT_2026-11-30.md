# B-2026 — auditoría causal del recorrido después del IFVG

Fecha: 2026-11-30

## Resultado

- Eventos de liquidez únicos: 6
- Variantes IFVG revisadas: 7
- Grupos con variante temporal alternativa: 1
- Recorridos 1m completos hasta el cierre de ventana: 7
- Sweep e IFVG dentro de la misma ventana: 4
- Reclaim e IFVG dentro de la misma ventana: 7

## Recorrido por candidato

| Fecha | Ventana | IFVG | Sweep misma ventana | Stop FVG original | Stop inversión | Target 2x2 | Target 1x1 | MFE / MAE (pts) |
|---|---|---:|---|---|---|---|---|---:|
| 2026-06-03 | ny_am | 1m 09:55 | Sí | 10:02 | 10:02 | — | — | 40.75 / 167.00 |
| 2026-07-31 | ny_am | 5m 10:30 | Sí | — | — | — | 10:31 | 96.50 / 40.00 |
| 2026-08-07 | ny_am | 5m 10:00 | No | — | 10:27 | — | 10:02 | 114.50 / 100.25 |
| 2026-09-25 | ny_am | 5m 10:05 | No | — | — | 10:05 | 10:05 | 120.00 / 25.50 |
| 2026-09-25 | ny_am | 15m 10:15 | No | — | — | — | — | 57.25 / 88.25 |
| 2026-10-07 | ny_am | 1m 10:28 | Sí | 10:40 | 10:32 | — | 10:53 | 42.50 / 31.75 |
| 2026-10-14 | asia | 1m 08:47 | Sí | 08:58 | 08:58 | 08:49 | 08:49 | 45.25 / 56.50 |

## Lectura de los tres casos de prioridad 1

| Fecha | 2x2 + stop FVG original | 1x1 + stop FVG original |
|---|---|---|
| 2026-06-03 | stop_touched_target_not_touched | stop_touched_target_not_touched |
| 2026-10-07 | stop_touched_target_not_touched | stop_before_target |
| 2026-10-14 | target_before_stop | target_before_stop |

## R:R geométrico de los pivotes (solo proxy)

| Fecha | 2x2 / stop FVG | 2x2 / stop inversión | 1x1 / stop FVG | 1x1 / stop inversión |
|---|---:|---:|---:|---:|
| 2026-06-03 | 1.47 | 1.60 | 1.47 | 1.60 |
| 2026-07-31 | 0.94 | 1.56 | 0.15 | 0.26 |
| 2026-08-07 | — | — | 0.29 | 0.42 |
| 2026-09-25 | 0.75 | 0.36 | 0.75 | 0.36 |
| 2026-10-07 | 2.54 | 3.16 | 1.58 | 1.97 |
| 2026-10-14 | 0.67 | 0.92 | 0.67 | 0.92 |

Estos cocientes comparan distancias entre niveles candidatos; no son R realizados ni consideran costos, fills o reglas de gestión.

## Hallazgos

- 03/06: ambos stops de referencia se tocaron antes del cierre de NY AM; los pivotes 2x2/1x1 seleccionados no fueron alcanzados.
- 07/10: ambos stops se tocaron antes del objetivo micro 1x1; el objetivo 2x2 no fue alcanzado.
- 14/10: el pivote 2x2/1x1 de 30,615 se tocó antes de ambos stops. Es el caso más interesante para revisión manual, no una operación aprobada.
- 31/07: el objetivo 1x1 se tocó, pero la distancia al stop proxy es muy grande frente al objetivo.
- 07/08 y 25/09: los barridos y las señales IFVG no comparten la misma ventana; no se promueven a setups válidos por un toque posterior.
- 25/09: 5m y 15m son variantes de un solo barrido. El pivote tocado tras 5m ya no estaba disponible como objetivo para la variante 15m posterior.

## Precauciones

- Los extremos de la vela original que formó el FVG y de la vela de inversión son dos lecturas distintas del stop; la fuente no ha sido resuelta visualmente.
- Los pivotes 2x2 y 1x1 son heurísticas geométricas, no objetivos oficiales adjudicados por Fede.
- Un toque dentro de una vela de un minuto no ofrece el orden intrabar exacto. Si stop y objetivo coinciden en la misma vela, el resultado se marca ambiguo.
- MFE/MAE describen el recorrido completo y pueden ocurrir después de que un stop hipotético habría cerrado la operación. No son P&L.
- No se aplican break-even, comisiones, slippage, fills ni tamaño de contrato.
- Ningún candidato se adjudica automáticamente; no se crea señal ni operación de backtest.

## Archivos

- reports\fede_b2026_priority_execution_path_audit_2026-11-30.csv
- reports\fede_b2026_priority_execution_path_summary_2026-11-30.json
- fede_b2026_priority_execution_path_audit.py
- test_fede_b2026_priority_execution_path_audit.py
