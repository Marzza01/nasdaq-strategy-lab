# Fabio Valentini — investigación de order flow 2026

Fecha de revisión: 2026-11-28

## 1. Fuentes públicas localizadas

### A. IQCapital — nueva estrategia Nasdaq Effort (19 agosto 2026)
Video: https://www.youtube.com/watch?v=HUYBdYnXUNc
Transcripción automática consultada: https://prepublish.ai/youtube-transcript/HUYBdYnXUNc

La entrevista presenta un modelo de day trading Nasdaq que Fabio venía construyendo durante aproximadamente seis meses. En la transcripción describe una secuencia de lectura que combina:
- Migración del área de valor para establecer qué lado domina y la dirección del drift.
- Delta para comprobar la agresión compradora/vendedora.
- Absorción: agresión que no consigue progreso de precio, o que es rechazada.
- Grandes operaciones como una capa adicional; cuando hay MBO, distinguir si el volumen corresponde a un participante o a varios.
- Su estudio propietario "NASDAQ Effort" para valorar imbalance, absorción, agresión y camino de menor resistencia.

En el video separa el scalping agresivo del seguimiento del drift intradía. Para el drift explica entradas de 1:1, ocasionalmente 1:2, re-entradas y trailing bajo las últimas áreas de agresión/valor. Explica que el modelo no se automatiza fácilmente porque ajusta el riesgo al observar absorción y la evolución de la sesión. También reconoce que el chop es su punto débil y que en fases laterales puede devolver beneficios.

Fabio afirma que probó al menos tres años de datos y después tres meses fuera de muestra, con aproximadamente 300 operaciones en ese periodo. Es una declaración del entrevistado, no una auditoría independiente que este proyecto haya verificado.

### B. Chart Academy — Complete Order Flow Trading System
https://www.chartacademy.com/masterclass/complete-order-flow-trading-system

La página oficial del curso describe un marco de Direction, Location, Aggression, mercados balanceados frente a desequilibrados, footprint, CVD, volume profile, VWAP, tape, absorción y agotamiento. También anuncia cinco lecciones, incluidas tres familias de modelos de order flow, gestión/position scaling y ejemplos en vivo. La página resume un riesgo de 0,25 % por trade y detenerse tras tres pérdidas; estos parámetros deben confirmarse en la lección original antes de trasladarlos a código.

### C. Pietro Valastro — entrevista extensa (11 octubre 2026)
https://www.youtube.com/watch?v=W3aEIyl6UoQ

La descripción y los capítulos públicos sitúan contenido relevante en 39:58 (operativa por bloques), 43:48 (Big Trades y Deep-M Effort), 47:34 (riesgo diario), 55:13 (escalado de riesgo), 1:01:20 (peor trade), 1:08:26 (mercado 2026) y 1:25:28 (DeepCharts). No se obtuvo aquí una transcripción completa verificable; estos capítulos quedan como pistas para una revisión posterior, no como reglas ya extraídas.

## 2. Relectura del estado del modelo A

Los backtests negativos de 132 sesiones en `amt_ohlcv_multiday_132.json` son de un **proxy OHLCV**, no una reproducción del método real de Fabio. El proxy asigna todo el volumen de cada vela de un minuto al precio típico (H+L+C)/3 y no contiene distribución intrabar, delta, footprint, BBO, profundidad ni MBO.

Por tanto:
- A_migration_breakout: PF 0,788 y -$4.526 en el proxy.
- A_value_rejection: PF 0,834 y -$2.929 en el proxy.

Estos números demuestran que esas hipótesis OHLCV concretas no funcionaron en la muestra. **No demuestran que el método de Fabio sea deficitario.** Deben permanecer como baselines negativos, sin reetiquetarlos como su estrategia auténtica.

## 3. Auditoría del tick sample NQZ6 — 9 noviembre 2026

Fuente local: `data/sample/es-nq-tick-sample-2026-11-09/NQZ6_2026-11-09_ticks.parquet`.

Validaciones reproducidas:
- 710.815 registros, 766.017 contratos.
- `bid_sz` = 381.309; `ask_sz` = 384.708; volumen no clasificado = 0.
- `bid_sz + ask_sz == volume` en todas las filas.
- Precios alineados al tick 0,25; timestamps ordenados; sin filas con clasificación incompleta.
- El sample documenta que bid/ask son volúmenes ejecutados, no tamaños resting ni BBO. Las marcas son de recepción del feed, no una medida independiente de latencia del matching engine.

Ventana de análisis técnico 09:30–16:00 ET (solo para esta auditoría; no se afirma que Fabio opere exclusivamente esa franja): 488.749 registros y 526.348 contratos; bid ejecutado 263.825, ask ejecutado 262.523, delta neto ask-bid = -1.302.

## 4. Features construidas desde trades reales

Script: `fabio_orderflow_features.py`.

Parquet locales en `data/derived/fabio_orderflow/`:
- NQZ6 3m: 130 velas completas.
- NQZ6 5m: 78 velas completas.

Cada vela incluye OHLC, contratos, bid/ask ejecutado, delta y delta ratio, volumen máximo por registro, perfil a nivel de tick de 0,25, POC, VAL y VAH con área de valor del 70 %, desplazamientos de POC/VAL/VAH y una marca exploratoria de divergencia delta/precio.

| Feature | 3m | 5m |
|---|---:|---:|
| Velas completas | 130 | 78 |
| Delta positivo | 52 | 35 |
| Delta negativo | 78 | 43 |
| Divergencia delta/precio | 31 | 19 |
| Área de valor sube (consenso POC/VAL/VAH) | 56 | 36 |
| Área de valor baja (consenso POC/VAL/VAH) | 52 | 30 |
| Delta y consenso de valor alineados | 73 | 44 |
| Media de |delta/volumen| | 0,0569 | 0,0417 |

Estas cifras describen un único día. La divergencia delta/precio no prueba absorción pasiva; el consenso de migración es una variable de ingeniería, no una regla/umbral oficial de Fabio. El volumen máximo de un registro no identifica a un participante.

### Effort versus result (extension 2026-11-28)
New separate measures distinguish delta aligned with net price change, net aggressive flow rejected (delta and close-open price change in opposite directions), and delta with zero close progress. In the Nov 9 sample: 3m has 31 rejected-aggression bars and 0 bars with nonzero delta plus exactly zero close-open change; 5m has 19 and 0, respectively. These labels describe bar-level outcomes; they do not identify passive absorption intrabar or replace footprint/BBO.

The new `effort_result()` function returns delta/price directions, alignment (-1/0/+1), no-progress and rejection flags, and delta per absolute price tick. It applies no arbitrary thresholds and generates no signals.
Se a?adieron medidas separadas para distinguir delta alineado con el cambio neto de precio, agresion neta rechazada (delta y cambio close-open en direcciones opuestas) y delta sin progreso de cierre. En el sample del 9 de noviembre: 3m registra 31 velas con agresion rechazada, 0 con delta distinto de cero y cambio close-open exactamente cero; 5m registra 19 y 0, respectivamente. Estas etiquetas describen el resultado de la vela, no identifican absorcion pasiva intrabar ni sustituyen footprint/BBO.

La nueva funcion `effort_result()` devuelve las direcciones de delta/precio, alineacion (-1/0/+1), bandera de no-progreso, bandera de rechazo y delta por tick de desplazamiento. No aplica umbrales arbitrarios ni genera se?ales.

Reporte: `reports/fabio_orderflow_features_2026-11-28.json`.

## 5. Lo que los datos permiten y lo que no

| Elemento de Fabio | Con el sample actual |
|---|---|
| Delta de trades ejecutados | Sí, en NQZ6, un día |
| Volumen por precio / perfil | Sí, aproximado a nivel de tick por vela |
| Migración POC/VAL/VAH | Sí, como features observables |
| Agresión sin progreso de precio | Proxy observable, no absorción confirmada |
| Big prints por registro | Sí, pero no identifica participantes |
| MBO / identidad de órdenes | No |
| BBO, colas y profundidad resting | No |
| Proprietary NASDAQ Effort | No; fórmula/variables propietarias no disponibles |
| Trailing discrecional por áreas de agresión | Falta formalizar una regla objetiva |
| Backtest de 3 años / holdout 3 meses | No; solo hay un día de ticks con delta |

No se ha comprado más información ni se ha configurado una API de pago. El estado de proveedor local confirmó que no hay clave Databento ni paquete instalado.

## 6. Decisiones para el proyecto

1. Mantener los backtests A anteriores como baselines OHLCV negativos; no utilizarlos como veredicto del método de Fabio.
2. Tratar este pipeline como A-2026 order-flow feature prototype, no como sistema de entradas.
3. Formalizar por separado el modelo de drift y el scalping agresivo; no mezclar sus reglas de entrada/salida.
4. No inventar el algoritmo NASDAQ Effort. Sustituirlo por features transparentes solo en un candidato proxy claramente etiquetado.
5. Formalizar la gestión dinámica (break-even, trailing, re-entries y no parciales) como variantes independientes antes de probar P&L.
6. Para validación real se necesita más histórico de trades NQ con bid/ask ejecutado y roll ledger; para reconstruir MBO/colas y validar fills se necesita BBO/MBP/MBO según el nivel de fidelidad. No comprar nada sin estimar coste y autorizarlo.
7. No activar dinero real. La muestra de un día sirve para ingeniería y auditoría de datos, no para afirmar rentabilidad.

## Fuentes técnicas de datos
- https://historicalfuturesdata.com/en/docs
- https://historicalfuturesdata.com/en/guides/tick-data-vs-ohlcv-bars
- https://databento.com/docs/schemas/trades
- https://databento.com/docs/conventions/common-fields-enums-types


## Reconciliaci?n independiente de ticks a velas ? 2026-11-28

Se reconstruyeron las velas UTC de un minuto directamente desde los trades individuales y se compararon con los archivos 1m incluidos en el paquete fuente. NQ: 710.815 trades, 1.380 minutos; ES: 1.481.669 trades, 1.380 minutos. En ambos contratos coinciden exactamente open, high, low, close, volume y trade_count; cero minutos faltantes/adicionales y cero diferencias en los seis campos. La auditor?a queda reproducible en `tick_bar_reconciliation.py`, con reporte `reports/tick_bar_reconciliation_2026-11-09.json` y cinco pruebas sint?ticas. Esto valida consistencia interna del paquete, no completitud independiente del mercado ni exactitud del proveedor.

Se a?adieron adem?s pruebas de causalidad de las features 3m de Fabio: a?adir ticks futuros no puede reescribir velas cerradas anteriores; y volumen, bid/ask ejecutado y delta deben conservarse al agregar.


## Estudio de respuesta posterior al esfuerzo - 2026-11-28

Se a?adi? un estudio descriptivo independiente (`fabio_effort_forward_study.py`) sobre 208 velas Order Flow del 9 de noviembre: 130 de 3m y 78 de 5m. Compara cierres posteriores a 1/3/5/10/15 minutos y separa el retorno en direcci?n del delta del retorno en direcci?n del movimiento close-open original. En 5m, 18 observaciones con forward disponible de agresi?n rechazada mostraron avance en la direcci?n del movimiento de precio previo en 77,8% de casos a 5/10/15m; la agregaci?n 3m no reproduce un patr?n estable. Esto solo justifica ampliar la muestra: un d?a, eventos solapados, sin fills ni costes, no valida absorci?n ni una se?al. Ver `FABIO_EFFORT_FORWARD_STUDY_2026-11-28.md` y `reports/fabio_effort_forward_summary_2026-11-09.csv`.
