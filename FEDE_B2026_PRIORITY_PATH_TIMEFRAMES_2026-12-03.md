# Fede B-2026 - comparación causal de FVG en temporalidades de camino

Fecha: 2026-12-03

## Alcance

Comparación geométrica del camino entre el precio al cierre exacto del IFVG y el objetivo de liquidez proxy ya registrado en la auditoría de cronología. No selecciona un objetivo, no decide claridad visual y no adjudica un POI.

- Seis barridos principales independientes.
- Siete variantes de evento; la variante 15m del 25-sep pertenece al mismo barrido que la variante 5m.
- Cinco temporalidades de camino: 1m, 2m, 3m, 5m y 15m.
- 35 filas: 30 filas principales y 5 de la variante alternativa.
- 7/7 variantes reconcilian el conteo de su temporalidad IFVG original con el archivo de cronología.
- Todos los tiempos están en America/New_York.

## Control temporal

El cálculo:

1. Exige una secuencia íntegra de velas MNQ de 1m desde la apertura CME de 18:00 ET hasta el cierre de la vela de decisión.
2. Agrega las temporalidades de camino ancladas a esa apertura.
3. Descarta la última vela HTF incompleta para detectar FVGs y calcular la geometría.
4. Usa el último cierre de 1m disponible como precio exacto de decisión.
5. Para el estado de mitigación, combina los cierres HTF completos con las velas de 1m que transcurren dentro de la cola HTF incompleta hasta el cierre de decisión.

Esto evita que una zona aparezca como no tocada simplemente porque el último candle de 15m/3m/2m todavía no había cerrado. Los campos untouched_at_last_bar_close y not_fully_filled_at_last_bar_close se conservan para comparación; untouched_at_decision y not_fully_filled_at_decision incluyen la cola 1m.

Untouched y fully_filled son mediciones distintas: una vela puede abrir y cerrar al otro lado de una zona sin que su rango la interseque. Por eso un FVG puede no registrar toque y, a la vez, alcanzar su borde lejano. No se deben fusionar ambas métricas en una etiqueta única de mitigación.

## Geometría total de FVG en el camino

Conteo de zonas geométricas que intersectan el segmento abierto desde el precio de decisión hasta el objetivo proxy. No significa que sean visualmente claras ni que todas sean POI relevantes.

| Evento principal | 1m | 2m | 3m | 5m | 15m |
|---|---:|---:|---:|---:|---:|
| 2026-06-03 | 3 | 2 | 1 | 0 | 0 |
| 2026-07-31 | 26 | 11 | 10 | 7 | 2 |
| 2026-08-07 | 155 | 89 | 63 | 33 | 6 |
| 2026-09-25 (5m principal) | 92 | 48 | 31 | 18 | 1 |
| 2026-10-07 | 23 | 13 | 6 | 4 | 0 |
| 2026-10-14 | 181 | 80 | 59 | 39 | 8 |

Solo una fila de 3m y una de 15m tienen exactamente una intersección geométrica entre los seis eventos principales. Ninguna temporalidad tiene exactamente una intersección geométrica en los seis eventos. Esto no demuestra que el criterio visual de Fede falle: los conteos no seleccionan relevancia, claridad ni vigencia metodológica.

## Zonas sin toque hasta el instante exacto de decisión

Número de zonas geométricas que no fueron intersecadas por velas posteriores, incluyendo la cola 1m hasta el cierre exacto de decisión.

| Evento principal | 1m | 2m | 3m | 5m | 15m |
|---|---:|---:|---:|---:|---:|
| 2026-06-03 | 1 | 0 | 0 | 0 | 0 |
| 2026-07-31 | 0 | 0 | 1 | 1 | 2 |
| 2026-08-07 | 7 | 5 | 2 | 1 | 0 |
| 2026-09-25 (5m principal) | 3 | 2 | 2 | 1 | 0 |
| 2026-10-07 | 1 | 2 | 0 | 1 | 0 |
| 2026-10-14 | 1 | 1 | 1 | 1 | 0 |

Por temporalidad, el número de eventos con exactamente una zona sin toque al decidir es: 1m 3/6; 2m 1/6; 3m 2/6; 5m 5/6; 15m 0/6. Una sola zona sin toque no equivale a un único FVG total en el camino.

## Efecto de la cola HTF incompleta

En 13 de las 30 filas principales, la decisión cayó dentro de una vela HTF aún incompleta. En esas filas, las velas de 1m de la cola registraron 24 intersecciones de zona y 137 casos en los que se alcanzó el borde lejano. Son observaciones repetidas por evento/temporalidad, no 161 zonas independientes. El conteo de borde lejano puede exceder el de intersecciones porque un gap puede abrir más allá de la zona.

Esta corrección es material para comparar 2m/3m/15m en horas de decisión que no coinciden con sus cierres. Las variantes de 1m y 5m seleccionadas en la cronología original conservan sus cierres exactos y la reconciliación con el archivo previo.

## Limitaciones metodológicas

- El objetivo es el proxy direccional de PDH/PDL/PWH/PWL de la auditoría previa, no una adjudicación del objetivo que Fede habría elegido.
- El proxy PDH del 31-jul ya había sido alcanzado antes del IFVG; no se cambia automáticamente al siguiente objetivo.
- La regla fuente del Día 38 pide un único FVG claro en el camino y cambiar de temporalidad si aparecen varios. La geometría no puede decidir qué gap es visualmente claro o relevante.
- El estado de no toque/no llenado no sustituye la selección visual del POI.
- El 25-sep mantiene una variante 15m alternativa dentro del mismo grupo de barrido; no se suma como una segunda oportunidad.
- No se produce ninguna etiqueta de POI válido, Daily Bias, modelo, señal, operación, backtest ni orden real.

## Archivos reproducibles

- fede_b2026_priority_path_timeframes.py
- test_fede_b2026_priority_path_timeframes.py
- reports/fede_b2026_priority_path_timeframes_2026-12-03.csv
- reports/fede_b2026_priority_path_timeframes_2026-12-03.json

Pruebas focalizadas: 6/6 aprobadas. La suite completa se ejecutará antes del commit.

## Estado

VERIFIED: integridad de la secuencia 1m, corte causal, exclusión de la vela HTF incompleta, medición de la cola 1m, reconciliación de las siete variantes y controles fail-closed.

PROVISIONAL: conteos geométricos del camino a objetivos proxy.

PENDING: objetivo relevante, claridad visual del FVG, selección del POI y adjudicación de cada evento por la fuente original.

Cero señales, cero operaciones de backtest y cero órdenes reales.
