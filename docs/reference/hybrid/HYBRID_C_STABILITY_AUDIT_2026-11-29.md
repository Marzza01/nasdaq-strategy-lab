# Auditor?a de estabilidad del modelo h?brido C ? 2026-11-29

## Alcance

Auditor?a reproducible de los ledgers congelados de `C_migration_context` y `C_rejection_context` en las 132 sesiones de la muestra com?n. No cambia par?metros ni genera nuevas se?ales.

Supuestos heredados: 1 MNQ, $2/punto, comisi?n $1.50 round-trip, 0.25 puntos de deslizamiento por lado, stop 20 puntos, objetivo 30 puntos y stop-first si ambos niveles aparecen en la misma vela.

## Resumen por variante

| Variante | Trades | Win rate | PF | Neto | BE win rate | Neto/trade |
|---|---:|---:|---:|---:|---:|---:|
| C_migration_context | 61 | 36.07% | 0.703602 | $-485.50 | 44.5% | $-7.96 |
| C_rejection_context | 21 | 42.86% | 1.035714 | $18.00 | 42.0% | $0.86 |

## Distribuci?n mensual

| Variante | Mes | Trades | W | L | Neto |
|---|---|---:|---:|---:|---:|
| C_migration_context | 2026-05 | 0 | 0 | 0 | $0.00 |
| C_migration_context | 2026-06 | 12 | 2 | 10 | $-304.00 |
| C_migration_context | 2026-07 | 14 | 9 | 5 | $216.50 |
| C_migration_context | 2026-08 | 6 | 2 | 4 | $-52.00 |
| C_migration_context | 2026-09 | 11 | 3 | 8 | $-190.00 |
| C_migration_context | 2026-10 | 7 | 3 | 4 | $6.00 |
| C_migration_context | 2026-11 | 11 | 3 | 8 | $-162.00 |
| C_rejection_context | 2026-05 | 1 | 0 | 1 | $-42.00 |
| C_rejection_context | 2026-06 | 3 | 3 | 0 | $174.00 |
| C_rejection_context | 2026-07 | 2 | 0 | 2 | $-84.00 |
| C_rejection_context | 2026-08 | 5 | 4 | 1 | $190.00 |
| C_rejection_context | 2026-09 | 4 | 2 | 2 | $32.00 |
| C_rejection_context | 2026-10 | 4 | 0 | 4 | $-168.00 |
| C_rejection_context | 2026-11 | 2 | 0 | 2 | $-84.00 |

## Prueba de exclusi?n de un mes

El c?lculo resta cada mes al total completo para medir cu?nto depende el agregado de ese mes. No es un backtest fuera de muestra.

### C_migration_context
- Excluyendo 2026-06: $-181.50
- Excluyendo 2026-07: $-702.00
- Excluyendo 2026-08: $-433.50
- Excluyendo 2026-09: $-295.50
- Excluyendo 2026-10: $-491.50
- Excluyendo 2026-11: $-323.50

### C_rejection_context
- Excluyendo 2026-05: $60.00
- Excluyendo 2026-06: $-156.00
- Excluyendo 2026-07: $102.00
- Excluyendo 2026-08: $-172.00
- Excluyendo 2026-09: $-14.00
- Excluyendo 2026-10: $186.00
- Excluyendo 2026-11: $102.00

## Costes adicionales hipot?ticos

| Variante | Coste extra/trade | Neto recalculado | PF |
|---|---:|---:|---:|
| C_migration_context | $0.000 | $-485.50 | 0.703602 |
| C_migration_context | $0.500 | $-516.00 | 0.688688 |
| C_migration_context | $0.857 | $-537.79 | 0.678248 |
| C_migration_context | $1.000 | $-546.50 | 0.67412 |
| C_migration_context | $2.000 | $-607.50 | 0.645979 |
| C_migration_context | $5.000 | $-790.50 | 0.56874 |
| C_rejection_context | $0.000 | $18.00 | 1.035714 |
| C_rejection_context | $0.500 | $7.50 | 1.014706 |
| C_rejection_context | $0.857 | $0.00 | 1.0 |
| C_rejection_context | $1.000 | $-3.00 | 0.994186 |
| C_rejection_context | $2.000 | $-24.00 | 0.954545 |
| C_rejection_context | $5.000 | $-87.00 | 0.845745 |

## Diagn?stico y l?mites

- The 132 sessions are exploratory and were already used during model development; they are not an untouched holdout.
- A and C are profile/volume-at-typical-price OHLCV proxies, not verified reproductions of Fabio's proprietary order-flow method.
- Fills are inferred from 1-minute OHLC bars; intrabar path, queue, latency and quote-aware slippage are unavailable.
- Month-exclusion results are sensitivity diagnostics, not independent out-of-sample tests.
- The bootstrap in the source report is descriptive and must not be interpreted as a future profitability probability.

### Sensibilidad direccional del C rechazo

- Excluyendo 2026-05 de los shorts: $170.00
- Excluyendo 2026-06 de los shorts: $12.00
- Excluyendo 2026-07 de los shorts: $170.00
- Excluyendo 2026-08 de los shorts: $-104.00
- Excluyendo 2026-09 de los shorts: $96.00
- Excluyendo 2026-10 de los shorts: $254.00
- Excluyendo 2026-11 de los shorts: $170.00
- Excluyendo juntos los dos meses short m?s rentables (2026-08, 2026-06): $-220.00 en shorts.

No se modifican reglas ni se promueve ninguna variante a dinero real. El siguiente paso es terminar la validaci?n independiente de A y B, definir el router de r?gimen con reglas pre-registradas y comparar C2/C3 con C1 congelado en un tramo cronol?gico intacto.
