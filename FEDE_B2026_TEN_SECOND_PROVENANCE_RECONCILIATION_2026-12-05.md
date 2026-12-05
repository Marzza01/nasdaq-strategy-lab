# Fede B-2026 - procedencia y reconciliacion de barras MNQ de 10 segundos

Fecha: 2026-12-05

## Identificacion de fuente

Los archivos locales de septiembre, octubre y noviembre usan exactamente el patron de nombres y la cobertura de las tres muestras mensuales MNQ de 10 segundos publicadas por Historical Futures Data. La identificacion es fuerte por catalogo, nomenclatura y cobertura; no se pudo cotejar el SHA-256 local contra una descarga publica byte por byte.

Catalogo: https://historicalfuturesdata.com/en/browse/MNQ
Documentacion: https://historicalfuturesdata.com/es/docs
Registro de roll: https://historicalfuturesdata.com/MNQ/rolls/MNQ_rolls.json
Planes: https://historicalfuturesdata.com/en/pricing

## Naturaleza de la serie

El proveedor clasifica estas barras como OHLCV de una serie continua ajustada. No son ticks ni identifican por si mismas un contrato fechado. Los ticks por contrato conservan precios brutos; los continuos incorporan ajustes de rollover.

## Contratos y ajustes

| Evento | Contrato | Ajuste al ancla MNQZ26 | Cobertura de ticks del catalogo |
|---|---|---:|---|
| 2026-06-03 | MNQM26-CME (MNQM6) | +592.5 | 2025-04 a 2026-06; 123,406,112 filas |
| 2026-10-07 | MNQZ26-CME (MNQZ6) | 0 | 2025-10 a 2026-11; 147,000,124 filas |
| 2026-10-14 | MNQZ26-CME (MNQZ6) | 0 | 2025-10 a 2026-11; 147,000,124 filas |

El registro publico fija MNQZ26-CME como ancla. El 15-jun-2026 el roll MNQM26 a MNQU26 tuvo diferencia 303.0; el 15-sep-2026 el roll MNQU26 a MNQZ26 tuvo diferencia 289.5. Por eso MNQM26 acumula +592.5 frente al ancla actual y MNQZ26 tiene ajuste cero.

Para junio, se deben reconstruir el nivel y el evento sobre MNQM26 antes de comparar ticks brutos. Para octubre, el contrato MNQZ26 coincide con el ancla y no requiere ajuste.

## Reconciliacion con MultiAlphas 1m

Se agregaron seis velas 10s por minuto UTC y se compararon OHLCV con la muestra local MNQ de 1 minuto.

| Segmento | Minutos comparados | OHLC exacto | OHLC con +289.5 | Volumen exacto |
|---|---:|---:|---:|---:|
| Septiembre antes del roll | 14726 | 0 | 12049 | 12048 |
| Septiembre despues del roll | 15298 | 15298 | 0 | 15289 |
| Octubre | 30238 | 30238 | 0 | 30220 |
| Noviembre | 24840 | 24840 | 0 | 24818 |

En octubre, los 30238 minutos comparables tienen OHLC identico; 18 minutos presentan diferencia de volumen. En noviembre, los 24840 minutos comparables tambien tienen OHLC identico; 22 presentan diferencia de volumen.

La mayoria de las barras de septiembre anteriores al roll difieren en +289.5 puntos, el mismo ajuste publicado para el 15-sep. Esto demuestra que ambas series no usan la misma base de precios historica. La metodologia de rollover de MultiAlphas no esta documentada, por lo que no se debe asumir equivalencia general.

## Minutos de los eventos de octubre

| Evento | OHLC exacto | Volumen exacto | OHLCV exacto |
|---|---|---|---|
| 2026-10-07 10:25:00 ET | True | True | True |
| 2026-10-14 08:35:00 ET | True | True | True |

Los dos minutos objetivo coinciden exactamente en OHLCV entre las barras de 10 segundos agregadas y la muestra MultiAlphas de 1 minuto. Esto valida consistencia de barras, no el orden de trades dentro de una vela de 10 segundos.

## Disponibilidad de ticks

El catalogo publica un paquete gratuito MNQZ6 del 2026-11-09, que no cubre los eventos. El proyecto local contiene una muestra NQZ6 de ese dia, no la muestra MNQZ6. Los archivos por contrato MNQM6 y MNQZ6 aparecen en el catalogo para las fechas objetivo, pero no estan presentes localmente. No se compro acceso ni se desbloquearon descargas pagadas.

## Decision y limites

- La fuente de las barras 10s queda identificada con alta confianza por patron y cobertura; falta el cotejo binario.
- El 7-oct conserva la secuencia en dos velas 10s; el 14-oct conserva la ambiguedad dentro de una vela 10s.
- Los dos minutos de octubre tienen base de precio compatible con MNQZ26 y concilian exactamente en OHLCV.
- Para el 3-jun, el tick correcto es MNQM26; el nivel debe reconstruirse sobre ese contrato antes de adjudicarlo.
- La disponibilidad en catalogo no equivale a tener los ticks descargados y validados.
- No se completan campos manuales de Daily Bias, HTF, POI, M1/M2/M3, entry, stop, BE o TP.
- Senales: 0; backtest: 0; ordenes reales: 0.

## Archivos locales

- cme.mnq.bars.10s.2026-09.parquet - 180608 filas; 3082506 bytes; SHA-256 9c5ae7ca3b6e0ed636f421a7e1ad01da26db3a1c0b8a916d2615b5758683da67.
- cme.mnq.bars.10s.2026-10.parquet - 181438 filas; 3206485 bytes; SHA-256 85fe0e8944059f6110cd3b8bcacb7784abbbf683c61f6818697584a61d342f86.
- cme.mnq.bars.10s.2026-11.parquet - 157779 filas; 2904901 bytes; SHA-256 27982d03da7384a5ba210edffe3640c29c836ea2cdd331d1bae88ce614d8a2a2.

El siguiente paso de datos es obtener y validar los ticks por contrato MNQM26 y MNQZ26 sin mezclar precios continuos ajustados con precios brutos.
