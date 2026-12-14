# Fede B-2026 - auditoria causal de objetivos y FVG en el recorrido

Fecha: 2026-12-03

- Barridos unicos: 6
- Variantes temporales: 7
- Objetivos direccionales dia/semana: 13
- Combinaciones objetivo-temporalidad: 65
- Proxies que ya habian sido alcanzados antes del IFVG: 1
- Variantes con exactamente un FVG geometrico: 1/7
- Variantes con exactamente un FVG sin tocar (proxy): 6/7
- Variantes con exactamente un FVG no rellenado por completo (proxy): 2/7

## Seleccion del objetivo

| Fecha | Variante | Direccion | Proxy | Distancia | Ranking | Alcanzado antes del IFVG | Primer toque ET |
|---|---|---|---:|---:|---:|---|---|
| 2026-06-03 | Primaria | short | prev_day_low 30317.75 | 254.75 | 1 | No | - |
| 2026-07-31 | Primaria | long | prev_day_high 28410.00 | 159.25 | 1 | Si | 2026-07-30T18:03:00-04:00 |
| 2026-08-07 | Primaria | short | prev_day_low 29241.00 | 437.75 | 1 | No | - |
| 2026-09-25 | Primaria | short | prev_day_low 30370.75 | 433.25 | 1 | No | - |
| 2026-09-25 | Alternativa | short | prev_day_low 30370.75 | 370.50 | 1 | No | - |
| 2026-10-07 | Primaria | short | prev_week_low 30356.50 | 892.50 | 1 | No | - |
| 2026-10-14 | Primaria | long | prev_day_high 30905.50 | 311.75 | 1 | No | - |

## Single FVG: sensibilidad por temporalidad

| Fecha | Variante | TF candidato | TF recorrido | Objetivo | Geometricos | Sin tocar | No rellenados |
|---|---|---:|---:|---|---:|---:|---:|
| 2026-06-03 | Primaria | 1m | 1m | prev_day_low | 3 | 1 | 2 |
| 2026-06-03 | Primaria | 1m | 2m | prev_day_low | 2 | 1 | 1 |
| 2026-06-03 | Primaria | 1m | 3m | prev_day_low | 1 | 0 | 0 |
| 2026-06-03 | Primaria | 1m | 5m | prev_day_low | 0 | 0 | 0 |
| 2026-06-03 | Primaria | 1m | 15m | prev_day_low | 0 | 0 | 0 |
| 2026-10-07 | Primaria | 1m | 1m | prev_week_low | 23 | 1 | 3 |
| 2026-10-07 | Primaria | 1m | 2m | prev_week_low | 13 | 2 | 3 |
| 2026-10-07 | Primaria | 1m | 3m | prev_week_low | 6 | 1 | 1 |
| 2026-10-07 | Primaria | 1m | 5m | prev_week_low | 4 | 1 | 1 |
| 2026-10-07 | Primaria | 1m | 15m | prev_week_low | 0 | 0 | 0 |
| 2026-10-14 | Primaria | 1m | 1m | prev_day_high | 181 | 1 | 2 |
| 2026-10-14 | Primaria | 1m | 2m | prev_day_high | 80 | 1 | 3 |
| 2026-10-14 | Primaria | 1m | 3m | prev_day_high | 59 | 1 | 3 |
| 2026-10-14 | Primaria | 1m | 5m | prev_day_high | 39 | 1 | 2 |
| 2026-10-14 | Primaria | 1m | 15m | prev_day_high | 8 | 0 | 1 |
| 2026-07-31 | Primaria | 5m | 1m | prev_day_high | 26 | 0 | 0 |
| 2026-07-31 | Primaria | 5m | 2m | prev_day_high | 11 | 0 | 0 |
| 2026-07-31 | Primaria | 5m | 3m | prev_day_high | 10 | 1 | 1 |
| 2026-07-31 | Primaria | 5m | 5m | prev_day_high | 7 | 1 | 1 |
| 2026-07-31 | Primaria | 5m | 15m | prev_day_high | 2 | 2 | 2 |
| 2026-08-07 | Primaria | 5m | 1m | prev_day_low | 155 | 7 | 10 |
| 2026-08-07 | Primaria | 5m | 2m | prev_day_low | 89 | 5 | 8 |
| 2026-08-07 | Primaria | 5m | 3m | prev_day_low | 63 | 2 | 7 |
| 2026-08-07 | Primaria | 5m | 5m | prev_day_low | 33 | 1 | 5 |
| 2026-08-07 | Primaria | 5m | 15m | prev_day_low | 6 | 0 | 3 |
| 2026-09-25 | Primaria | 5m | 1m | prev_day_low | 92 | 3 | 3 |
| 2026-09-25 | Primaria | 5m | 2m | prev_day_low | 48 | 2 | 2 |
| 2026-09-25 | Primaria | 5m | 3m | prev_day_low | 31 | 2 | 2 |
| 2026-09-25 | Primaria | 5m | 5m | prev_day_low | 18 | 1 | 2 |
| 2026-09-25 | Primaria | 5m | 15m | prev_day_low | 1 | 0 | 1 |
| 2026-09-25 | Alternativa | 15m | 1m | prev_day_low | 35 | 2 | 2 |
| 2026-09-25 | Alternativa | 15m | 2m | prev_day_low | 17 | 2 | 2 |
| 2026-09-25 | Alternativa | 15m | 3m | prev_day_low | 12 | 1 | 2 |
| 2026-09-25 | Alternativa | 15m | 5m | prev_day_low | 9 | 1 | 2 |
| 2026-09-25 | Alternativa | 15m | 15m | prev_day_low | 1 | 0 | 1 |

## Sensibilidad del objetivo alternativo del 31-jul

El siguiente nivel favorable es prev_week_high 29363.50; no habia sido tocado antes del IFVG. Los FVG geometricos en el recorrido son {'1': 204, '2': 106, '3': 79, '5': 46, '15': 18} y los no tocados son {'1': 3, '2': 5, '3': 4, '5': 2, '15': 3}. Ninguna de las cinco temporalidades produce exactamente un FVG no tocado bajo esta definicion de ingenieria. No se cambia el objetivo ni se descarta el caso automaticamente; requiere revision visual y de relevancia de liquidez.

## Limites y decisiones pendientes

- The existing proxy generator chooses the nearest favorable prior-day/week high for longs or low for shorts. This is an engineering proxy, not Fede's full discretionary relevant-liquidity selection.
- A target touched before IFVG availability is flagged for human reassessment; it is not automatically replaced or treated as a source-confirmed invalidation.
- FVG counts are geometric intersections. Untouched and not-fully-filled are separate engineering sensitivities; the source does not define clear FVG with either exact algorithm.
- Exactly one geometric/untouched FVG is not a source-rule pass. Visual clarity, relevance, POI, and target choice remain human adjudications.
- The two September 25 variants are one sweep group and one opportunity, not independent trades.
- No backtest, optimization, signal, P&L, or live action is performed.

## Reproduccion

py -3 fede_b2026_target_fvg_path_audit.py

No se relleno ninguna etiqueta de adjudicacion manual. El 31-jul requiere revisar el objetivo porque ya habia sido tocado a las 18:03 ET del inicio de la sesion electr?nica anterior; no se sustituye automaticamente por PWH.
