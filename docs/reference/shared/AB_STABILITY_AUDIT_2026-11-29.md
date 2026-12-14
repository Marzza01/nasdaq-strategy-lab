# A/B proxy stability audit - 2026-11-29

Frozen ledger audit only. No model parameters or signals were changed.

Source SHA-256: 39305de94fd39e5cb3e4fbce8991e8cc1911fef3bb8d51a9f1934fdc3427cc9b. Sessions: 132. Dates: 2026-05-26 to 2026-11-25.

## Aggregate results

| Model | Trades | Win rate | PF | Net | Mean/trade | Closed DD | Max loss streak |
|---|---:|---:|---:|---:|---:|---:|---:|
| A_migration_breakout | 827 | 37.73% | 0.7879 | USD -4526.00 | USD -5.47 | USD 4700.00 | 12 |
| A_value_rejection | 699 | 37.91% | 0.8337 | USD -2929.00 | USD -4.19 | USD 3019.00 | 11 |
| B_refined_baseline | 518 | 32.82% | 0.6385 | USD -5145.50 | USD -9.93 | USD 5227.00 | 10 |

## Monthly results

| Model | Month | Trades | Win rate | PF | Net |
|---|---|---:|---:|---:|---:|
| A_migration_breakout | 2026-05 | 26 | 38.46% | 0.7433 | USD -172.50 |
| A_migration_breakout | 2026-06 | 165 | 30.3% | 0.5924 | USD -1930.50 |
| A_migration_breakout | 2026-07 | 147 | 40.14% | 0.8973 | USD -373.00 |
| A_migration_breakout | 2026-08 | 102 | 36.27% | 0.7262 | USD -738.50 |
| A_migration_breakout | 2026-09 | 120 | 44.17% | 0.9523 | USD -132.50 |
| A_migration_breakout | 2026-10 | 115 | 40.87% | 0.8768 | USD -343.50 |
| A_migration_breakout | 2026-11 | 152 | 36.84% | 0.7928 | USD -835.50 |
| A_value_rejection | 2026-05 | 19 | 26.32% | 0.4932 | USD -298.00 |
| A_value_rejection | 2026-06 | 124 | 38.71% | 0.8834 | USD -356.00 |
| A_value_rejection | 2026-07 | 126 | 40.48% | 0.9538 | USD -141.00 |
| A_value_rejection | 2026-08 | 105 | 33.33% | 0.7181 | USD -786.50 |
| A_value_rejection | 2026-09 | 107 | 38.32% | 0.7863 | USD -574.50 |
| A_value_rejection | 2026-10 | 111 | 43.24% | 1.0197 | USD 50.00 |
| A_value_rejection | 2026-11 | 107 | 34.58% | 0.716 | USD -823.00 |
| B_refined_baseline | 2026-05 | 13 | 38.46% | 0.8631 | USD -46.00 |
| B_refined_baseline | 2026-06 | 96 | 29.17% | 0.543 | USD -1284.00 |
| B_refined_baseline | 2026-07 | 90 | 38.89% | 0.8074 | USD -445.00 |
| B_refined_baseline | 2026-08 | 79 | 35.44% | 0.6962 | USD -618.00 |
| B_refined_baseline | 2026-09 | 83 | 31.33% | 0.5822 | USD -932.00 |
| B_refined_baseline | 2026-10 | 74 | 33.78% | 0.7159 | USD -566.50 |
| B_refined_baseline | 2026-11 | 83 | 27.71% | 0.5024 | USD -1254.00 |

## Directional results

| Model | Direction | Trades | Win rate | PF | Net |
|---|---|---:|---:|---:|---:|
| A_migration_breakout | long | 369 | 39.02% | 0.7983 | USD -1879.50 |
| A_migration_breakout | short | 458 | 36.68% | 0.7799 | USD -2646.50 |
| A_value_rejection | long | 393 | 36.13% | 0.7706 | USD -2348.00 |
| A_value_rejection | short | 306 | 40.2% | 0.9212 | USD -581.00 |
| B_refined_baseline | long | 282 | 31.91% | 0.6193 | USD -2979.00 |
| B_refined_baseline | short | 236 | 33.9% | 0.6619 | USD -2166.50 |

## Leave-one-month-out sensitivity

| Model | Excluded month | Remaining trades | Remaining net | PF |
|---|---|---:|---:|---:|
| A_migration_breakout | 2026-05 | 801 | USD -4353.50 | 0.7893 |
| A_migration_breakout | 2026-06 | 662 | USD -2595.50 | 0.8437 |
| A_migration_breakout | 2026-07 | 680 | USD -4153.00 | 0.7654 |
| A_migration_breakout | 2026-08 | 725 | USD -3787.50 | 0.7968 |
| A_migration_breakout | 2026-09 | 707 | USD -4393.50 | 0.7633 |
| A_migration_breakout | 2026-10 | 712 | USD -4182.50 | 0.7745 |
| A_migration_breakout | 2026-11 | 675 | USD -3690.50 | 0.7868 |
| A_value_rejection | 2026-05 | 680 | USD -2631.00 | 0.8454 |
| A_value_rejection | 2026-06 | 575 | USD -2573.00 | 0.8233 |
| A_value_rejection | 2026-07 | 573 | USD -2788.00 | 0.8085 |
| A_value_rejection | 2026-08 | 594 | USD -2142.50 | 0.8554 |
| A_value_rejection | 2026-09 | 592 | USD -2354.50 | 0.8422 |
| A_value_rejection | 2026-10 | 588 | USD -2979.00 | 0.8023 |
| A_value_rejection | 2026-11 | 592 | USD -2106.00 | 0.8569 |
| B_refined_baseline | 2026-05 | 505 | USD -5099.50 | 0.6331 |
| B_refined_baseline | 2026-06 | 422 | USD -3861.50 | 0.662 |
| B_refined_baseline | 2026-07 | 428 | USD -4700.50 | 0.6058 |
| B_refined_baseline | 2026-08 | 439 | USD -4527.50 | 0.6289 |
| B_refined_baseline | 2026-09 | 435 | USD -4213.50 | 0.649 |
| B_refined_baseline | 2026-10 | 444 | USD -4579.00 | 0.6259 |
| B_refined_baseline | 2026-11 | 435 | USD -3891.50 | 0.6678 |

## Cost stress

| Model | Extra cost/trade | Net | PF |
|---|---:|---:|---:|
| A_migration_breakout | USD 0.00 | USD -4526.00 | 0.7879 |
| A_migration_breakout | USD 0.50 | USD -4939.50 | 0.7713 |
| A_migration_breakout | USD 1.00 | USD -5353.00 | 0.755 |
| A_migration_breakout | USD 2.00 | USD -6180.00 | 0.7237 |
| A_migration_breakout | USD 5.00 | USD -8661.00 | 0.638 |
| A_value_rejection | USD 0.00 | USD -2929.00 | 0.8337 |
| A_value_rejection | USD 0.50 | USD -3278.50 | 0.8161 |
| A_value_rejection | USD 1.00 | USD -3628.00 | 0.799 |
| A_value_rejection | USD 2.00 | USD -4327.00 | 0.7658 |
| A_value_rejection | USD 5.00 | USD -6424.00 | 0.6753 |
| B_refined_baseline | USD 0.00 | USD -5145.50 | 0.6385 |
| B_refined_baseline | USD 0.50 | USD -5404.50 | 0.6249 |
| B_refined_baseline | USD 1.00 | USD -5663.50 | 0.6116 |
| B_refined_baseline | USD 2.00 | USD -6181.50 | 0.586 |
| B_refined_baseline | USD 5.00 | USD -7735.50 | 0.516 |

## Interpretation

- A_migration_breakout: 0 positive months and 7 negative months; long net USD -1879.50, short net USD -2646.50.
- A_value_rejection: 1 positive months and 6 negative months; long net USD -2348.00, short net USD -581.00.
- B_refined_baseline: 0 positive months and 7 negative months; long net USD -2979.00, short net USD -2166.50.

## Limitations

- All 132 sessions were used during model development; this is not an untouched holdout.
- A variants are OHLCV profile proxies, not Fabio's proprietary order-flow method.
- B_refined_baseline is a mechanical IFVG/invalidation proxy, not Fede's complete 2026 strategy.
- Fills are simulated from one-minute OHLC; intrabar order, spread, queue, latency and true fills are unknown.
- Monthly and directional splits are diagnostics, not permission to select a profitable subset.

No direction-only or month-only variant is promoted. A/B remain frozen research proxies; validation requires the actual strategy definitions, reliable fills, and a new untouched chronological sample.
