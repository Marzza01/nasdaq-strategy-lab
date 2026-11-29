# Fabio ES/NQ cross-market effort study - 2026-11-09

Descriptive one-day research only. No entries, P&L, or strategy selection.

| TF | Common events | Same delta | Opposed delta | Neutral | Both rejected | NQ-only rejected | ES-only rejected | Neither rejected |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3m | 130 | 87 | 43 | 0 | 10 | 21 | 25 | 74 |
| 5m | 78 | 48 | 30 | 0 | 6 | 13 | 16 | 43 |

## NQ forward return in NQ delta direction

Points are close-to-close diagnostics, not executable fills. Outcomes are not independent.

| TF | Horizon | Delta relation | Events | Mean aligned points | Positive fraction |
|---:|---:|---|---:|---:|---:|
| 3m | 1m | same_direction | 87 | 1.2787 | 0.4713 |
| 3m | 1m | opposed | 43 | 2.4524 | 0.5476 |
| 3m | 5m | same_direction | 87 | 4.9511 | 0.5862 |
| 3m | 5m | opposed | 43 | 5.6463 | 0.561 |
| 3m | 15m | same_direction | 87 | 3.2202 | 0.5714 |
| 3m | 15m | opposed | 43 | 7.372 | 0.5122 |
| 5m | 1m | same_direction | 48 | -1.6094 | 0.4583 |
| 5m | 1m | opposed | 30 | 1.7586 | 0.5862 |
| 5m | 5m | same_direction | 48 | 2.9062 | 0.5625 |
| 5m | 5m | opposed | 30 | -8.0776 | 0.3103 |
| 5m | 15m | same_direction | 48 | -1.8207 | 0.5652 |
| 5m | 15m | opposed | 30 | -7.4569 | 0.4138 |

## Both markets reject aggression

Small event counts; included to show the sample size rather than promote a filter.

| TF | Horizon | Events | Mean NQ aligned points | Positive fraction |
|---:|---:|---:|---:|---:|
| 3m | 1m | 10 | -2.9 | 0.2 |
| 3m | 5m | 10 | -3.5 | 0.5 |
| 3m | 15m | 10 | -9.05 | 0.3 |
| 5m | 1m | 6 | -0.5833 | 0.3333 |
| 5m | 5m | 6 | -17.4167 | 0.1667 |
| 5m | 15m | 6 | -51.1667 | 0.1667 |

## Interpretation limits

- Only one trading day and one dated contract per market; no statistical or profitability conclusion.
- Events and forward horizons overlap and are not independent.
- Future minute closes are not executable fills; no spread, latency, queue, commissions or slippage simulation.
- Executed bid/ask volume is not resting depth or proof of passive absorption.
- The study tests descriptive ES/NQ confluence, not Fabio's proprietary NASDAQ Effort indicator.

The next valid step is to obtain more multi-day dated-contract trade data and quote data before assessing whether cross-market agreement adds predictive information.
## Sensibilidad de dependencia y movimiento extremo - 2026-11-29

El nuevo informe FABIO_EVENT_DEPENDENCE_AUDIT_2026-11-29.md agrega subconjuntos de ventanas no solapadas, medianas, medias recortadas, leave-one-30m-block-out y exclusion de eventos cuyo horizonte cruza un minuto extremo.

El impulso comun de 14:38 ET en NQ/ES esta confirmado por ticks y coincide exactamente con el OHLCV de ambos minutos. Para ES/NQ 5m con rechazo de agresion en ambos mercados, el horizonte 15m tiene 6 eventos, media NQ +34,25 puntos y mediana +30,125; al excluir el unico evento cuyo horizonte cruza el minuto extremo quedan 5 eventos y la media baja a +16,15. No es una se?al ni un filtro; n=5 no soporta inferencia.

La auditoria tambien confirma que las observaciones solapadas pueden cambiar la lectura de algunos subgrupos. No se promueve confluencia ES/NQ, rechazo de agresion ni alineacion de delta como regla. Se requiere replicacion en multiples semanas de ticks fechados y datos BBO/MBP para evaluar respuesta de cotizaciones.
