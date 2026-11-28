# Auditoría de sesiones completas ES/NQ/MNQ — 2026-11-28

## Conclusión
Los CSV locales de 1 minuto no están limitados a 09:30–11:30 ET. Contienen la sesión CME casi completa para ES, NQ y MNQ, del 26 de mayo al 25 de noviembre de 2026. El filtro anterior de investigación RTH era el que recortaba el análisis a dos horas.

Esto permite construir Daily Bias, PDCC, 4H, 1H, 15M, ventanas Asia y NY AM con los datos ya disponibles. No hace falta comprar un paquete adicional para el primer candidato B-2026.

## Convención de sesión
CME Globex para futuros de índices: domingo a viernes, 18:00–17:00 ET, con mantenimiento diario 17:00–18:00 ET. La auditoría asigna cada barra de 18:00 o posterior al siguiente trading date y excluye la pausa de mantenimiento. La conversión UTC → America/New_York usa la base de zonas horarias, incluyendo horario de verano.

Fuente oficial de horarios: https://www.cmegroup.com/markets/equities/nasdaq/e-mini-nasdaq-100.timeAndSales.html

## Integridad observada

| Símbolo | Filas | Trading dates | Sesiones de 1.380 min | Sesiones de 1.140 min | Otras longitudes |
|---|---:|---:|---:|---:|---|
| ES | 181.433 | 132 | 122 | 3 | 7 sesiones con 1.379 min |
| NQ | 181.439 | 132 | 129 | 2 | 1 sesión con 1.139 min |
| MNQ | 181.440 | 132 | 129 | 3 | Ninguna |

Los tres días observados con 1.140 minutos son 2026-06-19, 2026-07-03 y 2026-09-07. No se les atribuye una causa en esta auditoría; se conservan como sesiones cortas observadas. El 2026-07-03, NQ tiene además un minuto faltante (1.139 frente a 1.140).

- Rango: 2026-05-26 a 2026-11-25.
- Nulos en timestamp/OHLCV: 0 en los tres símbolos.
- Timestamps duplicados: 0.
- OHLC inválido o volumen negativo: 0.
- Precios fuera del tick grid de 0,25: 0.
- Timestamps comunes ES/NQ/MNQ: 181.432.
- Diferencias: 7 timestamps aparecen en NQ/MNQ y no en ES; 1 timestamp aparece en ES y no en NQ/MNQ.

No se interpola ni se rellena ninguna barra faltante. Las comparaciones SMT deben utilizar timestamps comunes y las barras incompletas deben quedar excluidas o tratadas explícitamente.

## Barras derivadas
Se generaron 15 archivos Parquet locales en `data/derived/fede_full_session/`:
- ES, NQ y MNQ en 5m, 15m, 1h, 4h y diario.
- Cada barra incluye hora de inicio/fin, trading date, OHLCV, cantidad de minutos observados, cantidad esperada y `complete`.
- Las barras incompletas no se marcan como completas y no se fabrican precios.
- Las barras 4H están ancladas a 18:00 ET. En sesiones completas hay cinco barras de 4h y una barra final de 3h (14:00–17:00 ET). Esta convención de anclaje debe compararse con la plataforma de gráficos antes de fijar reglas de swing.

Calidad de barras 4H:

| Símbolo | Barras 4H | Completas | Incompletas |
|---|---:|---:|---:|
| ES | 789 | 782 | 7 |
| NQ | 789 | 788 | 1 |
| MNQ | 789 | 789 | 0 |

Reporte estructurado: `reports/fede_full_session_audit_132.json`.

## Uso para Fede B-2026
Ya es posible derivar:
- Previous Day High/Low y Previous Day Candle Close.
- Estructura diaria, 4H y 1H.
- 15m/5m para contexto y CISD.
- 1m/2m/3m para ejecución, derivando 2m/3m cuando se necesite.
- Ventanas 08:00–09:30 ET y 09:30–11:00 ET que aparecen en su video de estrategia definitiva 2026.

El análisis debe seguir separado de los backtests previos: las reglas B-2025 y B-2026 no se mezclan. Los baselines anteriores se mantienen congelados.

## Limitaciones que siguen abiertas
- La página del proveedor declara timestamps UTC y bar-start, pero no identifica los contratos fechados ni documenta el método de rollover/ajuste.
- OHLCV no contiene el lado agresor, footprint, BBO ni profundidad. No valida absorción pasiva ni order flow real.
- Los resultados derivados son históricos exploratorios; no constituyen holdout ni forward test.
- El anclaje de 4H a 18:00 ET es una convención de ingeniería y debe validarse frente a TradingView/la plataforma elegida.

## Fuentes
- MultiAlphas: https://multialphas.com/en/tools/free-futures-data/ (muestras públicas 1m ES/NQ/MNQ; timestamps UTC, bar-start).
- CME Group: https://www.cmegroup.com/markets/equities/nasdaq/e-mini-nasdaq-100.timeAndSales.html (horario Globex y pausa diaria).
