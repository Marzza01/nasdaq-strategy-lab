# Fede B-2026 - Order Block / Breaker lifecycle audit

Fecha: 2026-12-03

## Alcance

Auditoria causal de las series de velas opuestas y de su geometria, no detector ni adjudicacion de OB/Breaker.
El inventario original se congela en el momento previo a la penetracion y se observa solo hasta la decision IFVG.

## Resultado

- Grupos de barrido independientes: 6
- Variantes de evento: 7 (una variante alternativa del mismo barrido)
- Filas geometricas de los seis eventos principales: 36
- Variantes geometricas alternativas: 6
- Anclas candidatas evaluadas en eventos principales: 48
- Longitud de series opuestas: {'1': 7, '2': 3, '5': 2}

| Observacion geometrica en los eventos principales | Casos |
|---|---:|
| Cierre estricto mas alla de la zona y posterior solapamiento | 24 |
| Zona tocada sin cierre estricto mas alla | 9 |
| Zona sin contacto hasta la decision | 3 |
| Cierre estricto sin solapamiento posterior | 0 |

### Desglose por evento y temporalidad de la serie opuesta

| Fecha | Direccion | TF | Velas opuestas | Cierre + solapamiento | Tocada sin cierre | Sin contacto |
|---|---|---:|---:|---:|---:|---:|
| 2026-06-03 | short | 1m | 2 | 0 | 3 | 0 |
| 2026-06-03 | short | 5m | 1 | 0 | 3 | 0 |
| 2026-07-31 | long | 1m | 5 | 3 | 0 | 0 |
| 2026-07-31 | long | 5m | 1 | 3 | 0 | 0 |
| 2026-08-07 | short | 1m | 5 | 3 | 0 | 0 |
| 2026-08-07 | short | 5m | 1 | 3 | 0 | 0 |
| 2026-09-25 | short | 1m | 1 | 3 | 0 | 0 |
| 2026-09-25 | short | 5m | 1 | 3 | 0 | 0 |
| 2026-10-07 | short | 1m | 1 | 0 | 3 | 0 |
| 2026-10-07 | short | 5m | 2 | 0 | 0 | 3 |
| 2026-10-14 | long | 1m | 2 | 3 | 0 | 0 |
| 2026-10-14 | long | 5m | 1 | 3 | 0 | 0 |

## Diferencias de ancla CISD

Se comparan cuatro niveles candidatos: cierre de la ultima vela opuesta, apertura de la primera, apertura de la ultima y apertura de la vela siguiente. No se selecciona uno.

| Estado del nivel candidato | Casos |
|---|---:|
| level_unavailable | 1 |
| no_postfreeze_close_beyond_by_decision | 22 |
| postfreeze_close_beyond | 25 |

### Sensibilidad por evento y temporalidad

| Fecha | TF de revisi?n | TF IFVG | Anclas cruzadas tras freeze | Sin cruce | Nivel no disponible |
|---|---:|---:|---:|---:|---:|
| 2026-06-03 | 1m | 1m | 4 | 0 | 0 |
| 2026-06-03 | 5m | 1m | 4 | 0 | 0 |
| 2026-07-31 | 1m | 5m | 2 | 2 | 0 |
| 2026-07-31 | 5m | 5m | 2 | 2 | 0 |
| 2026-08-07 | 1m | 5m | 3 | 1 | 0 |
| 2026-08-07 | 5m | 5m | 0 | 4 | 0 |
| 2026-09-25 | 1m | 5m | 4 | 0 | 0 |
| 2026-09-25 | 5m | 5m | 2 | 2 | 0 |
| 2026-10-07 | 1m | 1m | 4 | 0 | 0 |
| 2026-10-07 | 5m | 1m | 0 | 3 | 1 |
| 2026-10-14 | 1m | 1m | 0 | 4 | 0 |
| 2026-10-14 | 5m | 1m | 0 | 4 | 0 |

## Lectura metodologica

- El rulebook primario (Día 34) relaciona el ancla CISD con la ultima vela/serie opuesta antes del desplazamiento y la denomina Order Block.
- La extraccion no resuelve de forma uniforme si el nivel exacto es el cierre, la apertura de la vela siguiente o el rango de varias velas.
- El Breaker aparece nombrado como categoria POI en el material del Bootcamp, pero no hay una regla fuente verificada de formacion, invalidacion y retesteo en el material recuperado.
- Las observaciones de cierre mas alla de una zona y posterior solapamiento sirven para seleccionar ejemplos que merecen inspeccion; no demuestran que Fede los llame Breakers.

## Archivos reproducibles

- reports/fede_b2026_ob_breaker_zone_lifecycle_2026-12-03.csv
- reports/fede_b2026_ob_breaker_anchor_lifecycle_2026-12-03.csv
- reports/fede_b2026_ob_breaker_lifecycle_2026-12-03.json
- fede_b2026_ob_breaker_lifecycle_audit.py
- test_fede_b2026_ob_breaker_lifecycle_audit.py

## Estado

Cero adjudicaciones manuales OB/Breaker/CISD; cero señales, operaciones de backtest u ordenes reales.
La proxima validacion requiere evidencia visual/audio original del Día 34 y ejemplos del Día 38; no se rellenan las brechas por conocimiento generico.


## New primary-caption evidence (Days 18 and 38, 2026-12-03)

The recovered Day 18 Spanish captions (02:57-03:51; 05:58-06:55; 08:16-08:48) describe the historical OB model as the last opposite candle or candle series before the change in trend. Its older high-quality criteria include an associated inefficiency/FVG, a BOS that produces MSS, liquidity taken before price returns to the zone, and no prior mitigation. The lesson distinguishes an extreme OB before the full move from a decisional OB immediately before BOS. The speaker later says he no longer uses the old wait-for-HTF-OB approach as a mandatory entry model because it can leave too few opportunities. These are source-described historical criteria, not automatically imposed B-2026 filters. Exact body/wick boundaries remain visually dependent.

A cross-source keyword audit of all ten recovered Spanish auto-caption VTTs finds Breaker/Breaker block only in Day 38 at 09:09-09:13 and 12:55-12:57. Both contexts list it as a possible POI category, not a lifecycle definition; the other nine recovered captions contain no matching term. This search is limited to the ten recovered VTTs and does not prove that unreviewed lessons or original audio contain no further rules. The 24 close-then-overlap observations remain geometry candidates only and are not labelled Breakers.

The Day 34 captions (03:43-05:31) add that Fede usually marks the close of the last opposite candle before the first candle in the new direction, while also mentioning opening/previous-close alternatives. Body close beyond the level is required. This narrows the source evidence but does not select one universal anchor; the four existing alternatives remain in the manual packet.

## Additional IFVG and current-strategy source cross-check (Day 28 / definitive 2026)

Day 28 confirms that a wick through an FVG does not itself invert it; a body close beyond the relevant boundary is required. It also requires one clear FVG on the path to the target and rejects forcing a choice when several appear. The definitive 2026 strategy makes IFVG part of the core three-element model (manipulation, IFVG, clear objective). This does not add any Breaker lifecycle definition: Day 38 still only names Breaker as a POI category. Formation, invalidation, retest and expiry remain PENDING.
