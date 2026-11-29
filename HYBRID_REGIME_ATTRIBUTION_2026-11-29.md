# Causal regime attribution of frozen A/B/C proxy ledgers

Date: 2026-11-29

Descriptive attribution only. It does not change a signal, choose a regime filter, or establish out-of-sample profitability.

- Sessions: 132
- Trade rows attributed: 2126
- Distinct trade dates: 132
- Causality violations: 0
- Frozen ledger SHA-256: 39305de94fd39e5cb3e4fbce8991e8cc1911fef3bb8d51a9f1934fdc3427cc9b

## Frozen model totals

| Model | Trades | Win rate | PF | Net USD | Mean/trade USD |
|---|---:|---:|---:|---:|---:|
| A_migration_breakout | 827 | 37.73% | 0.7879 | -4526.00 | -5.47 |
| A_value_rejection | 699 | 37.91% | 0.8337 | -2929.00 | -4.19 |
| B_refined_baseline | 518 | 32.82% | 0.6385 | -5145.50 | -9.93 |
| C_migration_context | 61 | 36.07% | 0.7036 | -485.50 | -7.96 |
| C_rejection_context | 21 | 42.86% | 1.0357 | 18.00 | 0.86 |

## Completed 4H 1H 15M Candle Direction

| Model | Regime | Trades | Sessions | Win rate | PF | Net USD |
|---|---|---:|---:|---:|---:|---:|
| A_migration_breakout | 2_of_3_or_more_same_candle_direction | 655 | 105 | 39.69% | 0.8629 | -2244.00 |
| A_migration_breakout | 3_of_3_same_candle_direction | 172 | 27 | 30.23% | 0.5408 | -2282.00 |
| A_value_rejection | 2_of_3_or_more_same_candle_direction | 556 | 105 | 37.41% | 0.8177 | -2581.00 |
| A_value_rejection | 3_of_3_same_candle_direction | 143 | 27 | 39.86% | 0.8993 | -348.00 |
| B_refined_baseline | 2_of_3_or_more_same_candle_direction | 399 | 104 | 32.08% | 0.6268 | -4131.50 |
| B_refined_baseline | 3_of_3_same_candle_direction | 119 | 27 | 35.29% | 0.6795 | -1014.00 |
| C_migration_context | 2_of_3_or_more_same_candle_direction | 41 | 32 | 31.71% | 0.6173 | -450.00 |
| C_migration_context | 3_of_3_same_candle_direction | 20 | 14 | 45.0% | 0.9232 | -35.50 |
| C_rejection_context | 2_of_3_or_more_same_candle_direction | 15 | 14 | 40.0% | 0.9206 | -30.00 |
| C_rejection_context | 3_of_3_same_candle_direction | 6 | 5 | 50.0% | 1.381 | 48.00 |

## Previous Day Candle Direction

| Model | Regime | Trades | Sessions | Win rate | PF | Net USD |
|---|---|---:|---:|---:|---:|---:|
| A_migration_breakout | down | 428 | 68 | 35.51% | 0.7188 | -3220.50 |
| A_migration_breakout | unknown | 6 | 1 | 50.0% | 1.381 | 48.00 |
| A_migration_breakout | up | 393 | 63 | 39.95% | 0.8613 | -1353.50 |
| A_value_rejection | down | 375 | 68 | 36.27% | 0.7896 | -2055.00 |
| A_value_rejection | unknown | 5 | 1 | 20.0% | 0.3452 | -110.00 |
| A_value_rejection | up | 319 | 63 | 40.13% | 0.9005 | -764.00 |
| B_refined_baseline | down | 283 | 67 | 32.51% | 0.6287 | -2924.00 |
| B_refined_baseline | unknown | 1 | 1 | 100.0% | None | 58.00 |
| B_refined_baseline | up | 234 | 63 | 32.91% | 0.6416 | -2279.50 |
| C_migration_context | down | 40 | 29 | 35.0% | 0.6305 | -403.50 |
| C_migration_context | up | 21 | 17 | 38.1% | 0.8498 | -82.00 |
| C_rejection_context | down | 10 | 8 | 50.0% | 1.381 | 80.00 |
| C_rejection_context | unknown | 1 | 1 | 0.0% | 0.0 | -42.00 |
| C_rejection_context | up | 10 | 10 | 40.0% | 0.9206 | -20.00 |

## Previous Day Close Location

| Model | Regime | Trades | Sessions | Win rate | PF | Net USD |
|---|---|---:|---:|---:|---:|---:|
| A_migration_breakout | lower_third | 295 | 44 | 33.22% | 0.6319 | -2995.00 |
| A_migration_breakout | middle_third | 205 | 35 | 34.63% | 0.6699 | -1830.00 |
| A_migration_breakout | unknown | 6 | 1 | 50.0% | 1.381 | 48.00 |
| A_migration_breakout | upper_third | 321 | 52 | 43.61% | 1.0333 | 251.00 |
| A_value_rejection | lower_third | 234 | 44 | 35.04% | 0.7525 | -1523.50 |
| A_value_rejection | middle_third | 196 | 35 | 39.8% | 0.8808 | -573.50 |
| A_value_rejection | unknown | 5 | 1 | 20.0% | 0.3452 | -110.00 |
| A_value_rejection | upper_third | 264 | 52 | 39.39% | 0.8885 | -722.00 |
| B_refined_baseline | lower_third | 182 | 43 | 31.87% | 0.6101 | -1967.00 |
| B_refined_baseline | middle_third | 134 | 35 | 30.6% | 0.5992 | -1511.00 |
| B_refined_baseline | unknown | 1 | 1 | 100.0% | None | 58.00 |
| B_refined_baseline | upper_third | 201 | 52 | 34.83% | 0.6816 | -1725.50 |
| C_migration_context | lower_third | 29 | 19 | 41.38% | 0.841 | -113.50 |
| C_migration_context | middle_third | 15 | 14 | 33.33% | 0.6238 | -158.00 |
| C_migration_context | upper_third | 17 | 13 | 29.41% | 0.5754 | -214.00 |
| C_rejection_context | lower_third | 7 | 6 | 28.57% | 0.5524 | -94.00 |
| C_rejection_context | middle_third | 4 | 4 | 75.0% | 4.1429 | 132.00 |
| C_rejection_context | unknown | 1 | 1 | 0.0% | 0.0 | -42.00 |
| C_rejection_context | upper_third | 9 | 8 | 44.44% | 1.1048 | 22.00 |

## Previous Day Range Tercile Vs Prior 20

| Model | Regime | Trades | Sessions | Win rate | PF | Net USD |
|---|---|---:|---:|---:|---:|---:|
| A_migration_breakout | high | 256 | 39 | 37.89% | 0.8088 | -1263.00 |
| A_migration_breakout | insufficient_history | 159 | 21 | 33.33% | 0.6652 | -1459.00 |
| A_migration_breakout | low | 191 | 36 | 39.79% | 0.8335 | -797.00 |
| A_migration_breakout | middle | 221 | 36 | 38.91% | 0.8197 | -1007.00 |
| A_value_rejection | high | 227 | 39 | 38.33% | 0.8414 | -903.00 |
| A_value_rejection | insufficient_history | 109 | 21 | 33.94% | 0.7136 | -826.00 |
| A_value_rejection | low | 198 | 36 | 40.91% | 0.9251 | -356.00 |
| A_value_rejection | middle | 165 | 36 | 36.36% | 0.8028 | -844.00 |
| B_refined_baseline | high | 143 | 38 | 31.47% | 0.5993 | -1617.50 |
| B_refined_baseline | insufficient_history | 89 | 21 | 30.34% | 0.5738 | -1090.00 |
| B_refined_baseline | low | 137 | 36 | 39.42% | 0.8929 | -350.00 |
| B_refined_baseline | middle | 149 | 36 | 29.53% | 0.5224 | -2088.00 |
| C_migration_context | high | 21 | 15 | 42.86% | 0.7907 | -105.50 |
| C_migration_context | insufficient_history | 11 | 8 | 18.18% | 0.3069 | -262.00 |
| C_migration_context | low | 15 | 11 | 40.0% | 0.9206 | -30.00 |
| C_migration_context | middle | 14 | 12 | 35.71% | 0.7672 | -88.00 |
| C_rejection_context | high | 3 | 3 | 0.0% | 0.0 | -126.00 |
| C_rejection_context | insufficient_history | 4 | 4 | 75.0% | 4.1429 | 132.00 |
| C_rejection_context | low | 6 | 5 | 50.0% | 1.381 | 48.00 |
| C_rejection_context | middle | 8 | 7 | 37.5% | 0.8286 | -36.00 |

## Interpretation limits

- Prior-day candle direction and close location are descriptions, not a Daily Bias rule.
- The prior-day range bucket is ranked only against the 20 completed sessions before yesterday; fewer than 20 observations are labeled insufficient.
- The 4H/1H/15m candle directions use the last completed bars available at the window open; they are not trend or SMT direction labels.
- Every regime is assigned before the trade signal. No current-session post-entry price is used to define a regime.
- The 132 sessions are a development sample already seen; subgroup results are exploratory and may not be used to promote filters.
- A and B remain OHLCV proxies, not authenticated reproductions of Fabio or Fede. C1 is a fragile exploratory consensus proxy.
- No strategy parameters, baselines, entry/exit rules, or real-money settings were changed.

## Next gate

Use this atlas only to formulate one pre-registered regime hypothesis. Validate A and B independently, then compare C2 router and C3 parallel portfolio on a new untouched chronological sample. Do not tune against these 132 sessions.
