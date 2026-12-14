# Fabio data coverage inventory - 2026-11-29

## Data currently present

| Source | Coverage | Fields | Appropriate use |
|---|---|---|---|
| NQZ6 trade ticks, 2026-11-09 | One UTC calendar day; 710,815 records; 766,017 contracts | Price, volume, bid-executed size, ask-executed size, trade count, feed-receipt timestamp | One-day executed-aggression and profile feature study |
| ESZ6 trade ticks, 2026-11-09 | One UTC calendar day; 1,481,669 records; 1,861,062 contracts | Same trade fields | ES/NQ comparison for that day |
| MultiAlphas ES/NQ/MNQ 1m | 132 trading dates, 2026-05-26 to 2026-11-25 | OHLCV | Price structure and multi-session context; no aggressor delta |
| MNQ 10s bars | September-November 2026 | OHLCV bars | Higher-resolution price path; not trade-side order flow |
| MarketParquet sample ZIP | Five trading days, 2026-04-06 to 2026-04-10 | Continuous, ratio-adjusted futures OHLCV at 1m/5m/30m/1h | Separate price-only cross-check; not an extension of NQZ6 tick data |

## Important finding

The MarketParquet archive is not multi-day tick/order-flow data. Its own README identifies the futures series as continuous and ratio-adjusted and lists only timestamp, symbol, asset type, OHLC, and volume. It has no bid/ask executed volume, quote prices, resting depth, or participant/order identifiers. It cannot extend the Fabio delta/effort study.

The existing NQZ6/ESZ6 tick sample remains one day only. Its bid/ask executed volumes reconcile to trade volume, but those fields do not provide resting liquidity or prove passive absorption. Timestamps are feed-receipt timestamps, not independently verified exchange-event latency.

## What is still required for a multi-day Fabio study

1. Trade prints for multiple dated NQ contracts with timestamp, traded price, contracts, trade count, and source-classified bid/ask executed volume.
2. BBO or MBP quote updates with bid/ask prices and displayed sizes to investigate quote response and liquidity changes.
3. MBO/order-level data with order identifiers and sequence numbers if queue or passive absorption is to be studied.
4. Contract, timezone, session, rollover, and timestamp provenance for every source.
5. At least several independent weeks across different volatility/regime conditions before statistical conclusions; one day remains descriptive only.

## Acquisition and use policy

Do not purchase or subscribe to additional data without explicit user approval. The existing tick sample license permits private/internal evaluation and research only; it does not include redistribution, resale, commercial use, or shared access.

This inventory changes no strategy parameters and produces no entries, exits, P&L, or live execution.


## Cross-market check added on 2026-11-29

The one-day ES/NQ confluence study aligned 130 complete 3m candles and 78 complete 5m candles. Delta direction matched in 87/130 and 48/78; both markets rejected aggression in 10 and 6 events. Forward NQ responses at 1/3/5/10/15 minutes were mixed. This is not an independent multi-day sample and does not validate a filter. See FABIO_CROSS_MARKET_STUDY_2026-11-29.md.
## Auditoria de dependencia y movimiento extremo - 2026-11-29

Se agrego fabio_event_dependence_audit.py para comparar resultados completos con subconjuntos cronologicos de ventanas futuras no solapadas, medianas, medias recortadas al 10%, concentracion por bloques de 30 minutos y sensibilidad leave-one-block-out. Tambien identifica velas minuto extremas con robust z >= 8 y verifica su OHLCV contra los prints originales.

El 2026-11-09 a las 14:38 ET se detecta un impulso comun:
- NQ: cierre +87,75 puntos, rango 124,75 puntos, volumen 24,90 veces la mediana diaria, 5.895 prints.
- ES: cierre +16,75 puntos, rango 23,75 puntos, volumen 59,93 veces la mediana diaria, 20.102 prints.
- OHLCV de ambos minutos coincide exactamente con sus ticks. El evento se conserva; no se etiqueta como error ni se elimina del resultado original.

En 23 de las 80 combinaciones de familia/temporalidad/horizonte/grupo, al menos un outcome futuro cruza el minuto extremo. Ejemplo: ES/NQ 5m both_rejected, horizonte 15m, baja de 6 a 5 eventos al excluir las ventanas que cruzan el impulso; la media NQ baja de +34,25 a +16,15 puntos. El grupo sigue siendo demasiado pequeno para conclusiones.

La reduccion por no-solapamiento cambia algunas medianas y reduce notablemente el n efectivo descriptivo. En NQ 3m rejected_aggression a 15m, la mediana pasa de -1,75 puntos en 29 eventos a +11,50 en 15 eventos no solapados; la sensibilidad de signo demuestra que no hay una regla estable.

Artefactos: FABIO_EVENT_DEPENDENCE_AUDIT_2026-11-29.md, reports/fabio_event_dependence_audit_2026-11-09.csv y .json. Sigue siendo una auditoria de un dia, no un backtest ni evidencia de edge. No se cambiaron senales ni parametros.
## Puerta de ingesta multi-dia - 2026-11-29

Se agrego fabio_multiday_intake.py para validar archivos de prints fechados por contrato antes de ampliar la investigacion. Comprueba timestamps timezone-aware, orden monotono, symbol/contrato, tick size, no negatividad, reconciliacion bid/ask con volumen, fecha RTH y emparejamiento NQ/ES por codigo de contrato. Tambien calcula cobertura de minutos RTH con prints; un minuto sin trades no se interpreta automaticamente como gap de feed.

Ejecucion sobre los archivos actuales:
- 2 archivos validados, 1 fecha (2026-11-09), 1 semana ISO y 1 par NQZ6/ESZ6.
- NQ RTH: 488.749 prints, 526.348 contratos, delta ejecutado -1.302; 390/390 minutos con prints.
- ES RTH: 1.141.432 prints, 1.444.967 contratos, delta ejecutado -15.579; 390/390 minutos con prints.
- Estado: one_session_only_descriptive; la puerta multiweek permanece cerrada.

La presencia de 132 dias de OHLCV no amplia la muestra de delta ejecutado: el validador solo cuenta ticks fechados por contrato. Artefactos: FABIO_MULTIDAY_DATA_INTAKE_2026-11-29.md, reports/fabio_multiday_intake_2026-11-29.csv y .json. Ocho pruebas enfocadas cubren timestamps, symbol, reconciliacion, contratos emparejados, muestra de un dia y delta negativo.


## Source sample-pack integrity check - 2026-12-01

The retained `data/sample.zip` contains 10 archive members. Its `manifest.json` lists 8 data/support files with expected byte lengths and SHA-256 hashes. A bounded independent check compared all 8 manifest-listed files both in the extracted directory and directly inside the ZIP:
- Extracted copy: 8/8 sizes and SHA-256 hashes match the manifest.
- ZIP copy: all 8 manifest-listed members are present; 8/8 sizes and SHA-256 hashes match the manifest.
- No mismatch found. ZIP size: 10,451,614 bytes; ZIP SHA-256: `0393ec579d453d016b5a838392349a0e6f21f3ddd211f3e7c24bb5c8cb63fc72`.

Scope limitation: the vendor `verify_samples.py` full semantic check was started but did not complete within the bounded run; it was terminated to avoid leaving a long-running process. Therefore this check establishes archive/member integrity against the supplied manifest, not independent reconstruction of every one-minute OHLCV bar. The source pack still covers one UTC calendar day only and contains no BBO, resting depth, or MBO. No additional market history or strategy validation is claimed.
