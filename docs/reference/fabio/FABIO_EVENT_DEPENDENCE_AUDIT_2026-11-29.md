# Fabio one-day event dependence and impulse audit

Date: 2026-11-29 | Sample date: 2026-11-09 | Timezone: America/New_York

Descriptive methodology audit only. No strategy rule, signal, entry, exit, P&L or profitability claim.

## Dependence-aware event summaries

Raw outcomes are compared with a greedy chronological subset whose forward windows do not overlap within each timeframe/horizon/category. This reduces repeated counting but does not create a statistically independent sample.

| Family | TF | Horizon | Group | Raw n | Non-overlap n | Reduction | Shock-overlap n | n without shock | Median primary | Non-overlap median | Mean primary | Trimmed mean | Mean without shock | LOBO mean range |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NQ_executed_orderflow | 3m | 1m | aligned_progress | 99 | 99 | 0.0% | 0 | 99 | 0.75 | 0.75 | 1.2727 | 0.825 | 1.2727 | 0.4335 to 2.0167 |
| NQ_executed_orderflow | 3m | 1m | rejected_aggression | 30 | 30 | 0.0% | 0 | 30 | -0.25 | -0.25 | 2.9417 | 1.6146 | 2.9417 | 0.9712 to 4.2685 |
| NQ_executed_orderflow | 3m | 3m | aligned_progress | 99 | 99 | 0.0% | 1 | 98 | 3.0 | 3.0 | 6.3384 | 3.9146 | 5.3699 | 3.6436 to 7.5245 |
| NQ_executed_orderflow | 3m | 3m | rejected_aggression | 30 | 30 | 0.0% | 0 | 30 | -10.125 | -10.125 | -4.3333 | -5.9896 | -4.3333 | -6.319 to -1.8056 |
| NQ_executed_orderflow | 3m | 5m | aligned_progress | 99 | 57 | 42.42% | 1 | 98 | 5.25 | 4.5 | 7.5631 | 4.7437 | 6.2628 | 3.4867 to 9.3342 |
| NQ_executed_orderflow | 3m | 5m | rejected_aggression | 29 | 24 | 17.24% | 0 | 29 | 4.5 | 5.0 | -2.9828 | -2.7283 | -2.9828 | -5.8393 to -0.0385 |
| NQ_executed_orderflow | 3m | 10m | aligned_progress | 97 | 31 | 68.04% | 3 | 94 | 3.5 | 9.75 | 9.2268 | 5.4383 | 8.7979 | 2.4565 to 11.4806 |
| NQ_executed_orderflow | 3m | 10m | rejected_aggression | 29 | 17 | 41.38% | 0 | 29 | 5.0 | -7.25 | -3.0948 | 1.337 | -3.0948 | -6.125 to 0.4712 |
| NQ_executed_orderflow | 3m | 15m | aligned_progress | 96 | 24 | 75.0% | 5 | 91 | 5.75 | 14.875 | 8.8854 | 7.0691 | 12.0082 | -0.3791 to 12.8592 |
| NQ_executed_orderflow | 3m | 15m | rejected_aggression | 29 | 15 | 48.28% | 0 | 29 | -1.75 | 11.5 | -9.6638 | -5.7609 | -9.6638 | -15.3462 to -3.43 |
| NQ_executed_orderflow | 5m | 1m | aligned_progress | 59 | 59 | 0.0% | 0 | 59 | 1.0 | 1.0 | -0.2331 | 0.3617 | -0.2331 | -0.8955 to 0.8333 |
| NQ_executed_orderflow | 5m | 1m | rejected_aggression | 18 | 18 | 0.0% | 0 | 18 | -1.125 | -1.125 | -0.6944 | -0.8393 | -0.6944 | -2.3438 to 0.3125 |
| NQ_executed_orderflow | 5m | 3m | aligned_progress | 59 | 59 | 0.0% | 0 | 59 | 1.25 | 1.25 | 4.6314 | 2.8032 | 4.6314 | 2.0045 to 5.8864 |
| NQ_executed_orderflow | 5m | 3m | rejected_aggression | 18 | 18 | 0.0% | 0 | 18 | -7.0 | -7.0 | -7.0694 | -7.8929 | -7.0694 | -9.0938 to -3.9688 |
| NQ_executed_orderflow | 5m | 5m | aligned_progress | 59 | 59 | 0.0% | 1 | 58 | 2.5 | 2.5 | 3.8771 | 1.0532 | 1.9181 | 0.8482 to 5.3472 |
| NQ_executed_orderflow | 5m | 5m | rejected_aggression | 18 | 18 | 0.0% | 0 | 18 | -12.875 | -12.875 | -17.9722 | -14.8214 | -17.9722 | -20.8281 to -11.1406 |
| NQ_executed_orderflow | 5m | 10m | aligned_progress | 58 | 34 | 41.38% | 2 | 56 | 1.375 | -1.0 | 1.8103 | -0.7989 | 2.7366 | -4.3682 to 5.5991 |
| NQ_executed_orderflow | 5m | 10m | rejected_aggression | 18 | 15 | 16.67% | 0 | 18 | -10.75 | -9.75 | -22.2639 | -16.0179 | -22.2639 | -27.875 to -13.7656 |
| NQ_executed_orderflow | 5m | 15m | aligned_progress | 57 | 23 | 59.65% | 2 | 55 | 9.5 | 9.75 | 6.693 | 4.6556 | 7.7909 | -0.7037 to 9.8798 |
| NQ_executed_orderflow | 5m | 15m | rejected_aggression | 18 | 13 | 27.78% | 1 | 17 | -24.75 | -17.75 | -37.8611 | -29.2679 | -32.75 | -44.8594 to -30.4688 |
| ES_NQ_confluence | 3m | 1m | opposed | 42 | 42 | 0.0% | 0 | 42 | -1.625 | -1.625 | -0.5119 | -0.8438 | -0.5119 | -1.6429 to 0.3355 |
| ES_NQ_confluence | 3m | 1m | same_direction | 87 | 87 | 0.0% | 0 | 87 | -1.0 | -1.0 | 1.0891 | -0.3841 | 1.0891 | -0.7195 to 1.8813 |
| ES_NQ_confluence | 3m | 3m | opposed | 42 | 42 | 0.0% | 0 | 42 | 3.125 | 3.125 | 5.494 | 5.6406 | 5.494 | 3.4605 to 7.875 |
| ES_NQ_confluence | 3m | 3m | same_direction | 87 | 87 | 0.0% | 1 | 86 | 0.0 | 0.0 | 4.1753 | 1.4964 | 3.0465 | 0.9085 to 6.0348 |
| ES_NQ_confluence | 3m | 5m | opposed | 41 | 29 | 29.27% | 0 | 41 | 6.75 | 9.75 | 7.3537 | 7.1212 | 7.3537 | 3.1622 to 12.4527 |
| ES_NQ_confluence | 3m | 5m | same_direction | 87 | 51 | 41.38% | 1 | 86 | -2.25 | -2.25 | 6.7385 | 2.5797 | 5.2471 | 3.2622 to 8.6741 |
| ES_NQ_confluence | 3m | 10m | opposed | 41 | 20 | 51.22% | 0 | 41 | 6.0 | 1.75 | 12.7744 | 9.4773 | 12.7744 | 6.7095 to 18.7162 |
| ES_NQ_confluence | 3m | 10m | same_direction | 85 | 28 | 67.06% | 3 | 82 | 4.25 | -6.125 | 13.1706 | 6.7276 | 9.4024 | 7.5875 to 17.019 |
| ES_NQ_confluence | 3m | 15m | opposed | 41 | 16 | 60.98% | 0 | 41 | 20.5 | 10.625 | 21.75 | 18.7273 | 21.75 | 14.3446 to 30.6284 |
| ES_NQ_confluence | 3m | 15m | same_direction | 84 | 24 | 71.43% | 5 | 79 | 6.625 | 13.5 | 19.3631 | 11.0606 | 13.9335 | 10.9051 to 24.4647 |
| ES_NQ_confluence | 5m | 1m | opposed | 29 | 29 | 0.0% | 0 | 29 | -0.25 | -0.25 | 0.431 | 0.4674 | 0.431 | -1.62 to 3.48 |
| ES_NQ_confluence | 5m | 1m | same_direction | 48 | 48 | 0.0% | 0 | 48 | 1.875 | 1.875 | 2.7448 | 1.8947 | 2.7448 | 1.5924 to 3.9667 |
| ES_NQ_confluence | 5m | 3m | opposed | 29 | 29 | 0.0% | 0 | 29 | 0.5 | 0.5 | 1.3621 | 0.5217 | 1.3621 | -2.8365 to 3.43 |
| ES_NQ_confluence | 5m | 3m | same_direction | 48 | 48 | 0.0% | 0 | 48 | 5.375 | 5.375 | 7.4896 | 5.3846 | 7.4896 | 5.3913 to 9.0852 |
| ES_NQ_confluence | 5m | 5m | opposed | 29 | 29 | 0.0% | 0 | 29 | -2.5 | -2.5 | 4.0776 | 0.5543 | 4.0776 | -3.2788 to 6.5577 |
| ES_NQ_confluence | 5m | 5m | same_direction | 48 | 48 | 0.0% | 1 | 47 | 2.375 | 2.375 | 8.9271 | 5.9671 | 6.617 | 6.6413 to 12.1136 |
| ES_NQ_confluence | 5m | 10m | opposed | 29 | 20 | 31.03% | 0 | 29 | 4.75 | 2.25 | 8.9655 | 3.5 | 8.9655 | 0.0962 to 14.3077 |
| ES_NQ_confluence | 5m | 10m | same_direction | 47 | 29 | 38.3% | 2 | 45 | 7.25 | 9.0 | 16.0479 | 10.7703 | 11.6 | 10.8 to 20.2045 |
| ES_NQ_confluence | 5m | 15m | opposed | 29 | 17 | 41.38% | 0 | 29 | 11.5 | 10.75 | 17.3362 | 10.6848 | 17.3362 | 7.4135 to 25.0192 |
| ES_NQ_confluence | 5m | 15m | same_direction | 46 | 22 | 52.17% | 3 | 43 | 12.125 | 32.625 | 20.1467 | 14.9722 | 14.407 | 14.1648 to 25.6221 |
| ES_NQ_confluence | 3m | 1m | both_rejected | 10 | 10 | 0.0% | 0 | 10 | 1.625 | 1.625 | 1.9 | 1.25 | 1.9 | -0.6111 to 3.8333 |
| ES_NQ_confluence | 3m | 1m | es_only_rejected | 25 | 25 | 0.0% | 0 | 25 | 0.5 | 0.5 | 1.03 | 0.75 | 1.03 | -1.3375 to 2.8125 |
| ES_NQ_confluence | 3m | 1m | neither_rejected | 74 | 74 | 0.0% | 0 | 74 | -2.25 | -2.25 | 0.8682 | -0.5733 | 0.8682 | -0.3036 to 1.4118 |
| ES_NQ_confluence | 3m | 1m | nq_only_rejected | 20 | 20 | 0.0% | 0 | 20 | -5.25 | -5.25 | -1.7875 | -3.1875 | -1.7875 | -4.0735 to 0.2206 |
| ES_NQ_confluence | 3m | 3m | both_rejected | 10 | 10 | 0.0% | 0 | 10 | 10.5 | 10.5 | 2.875 | 6.375 | 2.875 | 0.9722 to 9.1111 |
| ES_NQ_confluence | 3m | 3m | es_only_rejected | 25 | 25 | 0.0% | 0 | 25 | 3.0 | 3.0 | 5.58 | 3.5526 | 5.58 | 3.7 to 7.6848 |
| ES_NQ_confluence | 3m | 3m | neither_rejected | 74 | 74 | 0.0% | 1 | 73 | 0.25 | 0.25 | 4.8514 | 2.0819 | 3.5308 | 1.7643 to 6.4412 |
| ES_NQ_confluence | 3m | 3m | nq_only_rejected | 20 | 20 | 0.0% | 0 | 20 | 0.625 | 0.625 | 3.3375 | 2.2344 | 3.3375 | -0.8529 to 7.1471 |
| ES_NQ_confluence | 3m | 5m | both_rejected | 10 | 10 | 0.0% | 0 | 10 | 26.875 | 26.875 | 8.55 | 13.4375 | 8.55 | 3.3889 to 18.0556 |
| ES_NQ_confluence | 3m | 5m | es_only_rejected | 25 | 18 | 28.0% | 0 | 25 | 2.5 | 4.625 | 6.36 | 4.3026 | 6.36 | 3.2935 to 10.0652 |
| ES_NQ_confluence | 3m | 5m | neither_rejected | 74 | 46 | 37.84% | 1 | 73 | 0.0 | -3.5 | 8.1318 | 3.4698 | 6.3938 | 3.4143 to 10.3235 |
| ES_NQ_confluence | 3m | 5m | nq_only_rejected | 19 | 17 | 10.53% | 0 | 19 | -2.25 | -2.25 | 2.1842 | -0.2833 | 2.1842 | -3.7031 to 9.9062 |
| ES_NQ_confluence | 3m | 10m | both_rejected | 10 | 9 | 10.0% | 0 | 10 | -5.375 | 8.0 | -6.15 | -4.375 | -6.15 | -12.4444 to 1.7222 |
| ES_NQ_confluence | 3m | 10m | es_only_rejected | 25 | 14 | 44.0% | 0 | 25 | 4.0 | 4.625 | 9.66 | 3.7 | 9.66 | 1.5625 to 14.0109 |
| ES_NQ_confluence | 3m | 10m | neither_rejected | 72 | 26 | 63.89% | 3 | 69 | 6.875 | 4.5 | 18.1181 | 10.8348 | 13.8551 | 10.4779 to 22.1045 |
| ES_NQ_confluence | 3m | 10m | nq_only_rejected | 19 | 14 | 26.32% | 0 | 19 | -5.0 | 6.625 | 8.3553 | 2.6667 | 8.3553 | -0.1719 to 18.4531 |
| ES_NQ_confluence | 3m | 15m | both_rejected | 10 | 9 | 10.0% | 0 | 10 | 19.125 | 23.75 | 0.55 | 4.3125 | 0.55 | -6.7778 to 11.2222 |
| ES_NQ_confluence | 3m | 15m | es_only_rejected | 25 | 14 | 44.0% | 0 | 25 | 26.75 | 13.75 | 25.09 | 22.1184 | 25.09 | 15.65 to 30.3452 |
| ES_NQ_confluence | 3m | 15m | neither_rejected | 71 | 23 | 67.61% | 5 | 66 | 6.75 | 6.75 | 23.6092 | 14.6886 | 17.4318 | 13.5037 to 29.6174 |
| ES_NQ_confluence | 3m | 15m | nq_only_rejected | 19 | 12 | 36.84% | 0 | 19 | -2.5 | -0.375 | 11.0132 | 3.05 | 11.0132 | -0.0938 to 26.9062 |
| ES_NQ_confluence | 5m | 1m | both_rejected | 6 | 6 | 0.0% | 0 | 6 | 0.75 | 0.75 | 0.0833 | 0.1875 | 0.0833 | -0.95 to 1.2 |
| ES_NQ_confluence | 5m | 1m | es_only_rejected | 16 | 16 | 0.0% | 0 | 16 | 3.375 | 3.375 | 1.3594 | 2.4167 | 1.3594 | -1.7308 to 5.1964 |
| ES_NQ_confluence | 5m | 1m | neither_rejected | 43 | 43 | 0.0% | 0 | 43 | 1.75 | 1.75 | 1.7093 | 0.7273 | 1.7093 | 0.7105 to 3.5256 |
| ES_NQ_confluence | 5m | 1m | nq_only_rejected | 12 | 12 | 0.0% | 0 | 12 | 0.75 | 0.75 | 4.0417 | 1.7812 | 4.0417 | 1.9318 to 6.25 |
| ES_NQ_confluence | 5m | 3m | both_rejected | 6 | 6 | 0.0% | 0 | 6 | 0.25 | 0.25 | 6.9583 | 6.1875 | 6.9583 | 1.75 to 11.55 |
| ES_NQ_confluence | 5m | 3m | es_only_rejected | 16 | 16 | 0.0% | 0 | 16 | 3.0 | 3.0 | 4.25 | 2.8333 | 4.25 | 1.2333 to 6.0536 |
| ES_NQ_confluence | 5m | 3m | neither_rejected | 43 | 43 | 0.0% | 0 | 43 | 3.0 | 3.0 | 5.4128 | 3.8864 | 5.4128 | 2.9573 to 6.6731 |
| ES_NQ_confluence | 5m | 3m | nq_only_rejected | 12 | 12 | 0.0% | 0 | 12 | 7.0 | 7.0 | 4.7083 | 4.625 | 4.7083 | -0.725 to 7.3409 |
| ES_NQ_confluence | 5m | 5m | both_rejected | 6 | 6 | 0.0% | 0 | 6 | 0.625 | 0.625 | 8.5833 | 5.875 | 8.5833 | -0.05 to 15.05 |
| ES_NQ_confluence | 5m | 5m | es_only_rejected | 16 | 16 | 0.0% | 0 | 16 | -2.375 | -2.375 | 1.125 | -1.3333 | 1.125 | -2.6833 to 4.2143 |
| ES_NQ_confluence | 5m | 5m | neither_rejected | 43 | 43 | 0.0% | 1 | 42 | 2.25 | 2.25 | 8.5058 | 5.0985 | 5.9107 | 5.9207 to 11.7115 |
| ES_NQ_confluence | 5m | 5m | nq_only_rejected | 12 | 12 | 0.0% | 0 | 12 | 7.0 | 7.0 | 9.2917 | 3.7812 | 9.2917 | -3.375 to 15.975 |
| ES_NQ_confluence | 5m | 10m | both_rejected | 6 | 6 | 0.0% | 0 | 6 | 9.5 | 9.5 | 14.5 | 9.5 | 14.5 | 5.95 to 19.05 |
| ES_NQ_confluence | 5m | 10m | es_only_rejected | 16 | 14 | 12.5% | 0 | 16 | 1.625 | 1.625 | 8.9844 | 4.2708 | 8.9844 | 4.3333 to 13.625 |
| ES_NQ_confluence | 5m | 10m | neither_rejected | 42 | 29 | 30.95% | 2 | 40 | 7.375 | 8.0 | 16.3155 | 10.4375 | 11.325 | 10.425 to 22.8026 |
| ES_NQ_confluence | 5m | 10m | nq_only_rejected | 12 | 11 | 8.33% | 0 | 12 | 0.0 | 4.75 | 8.1875 | -0.75 | 8.1875 | -8.225 to 16.375 |
| ES_NQ_confluence | 5m | 15m | both_rejected | 6 | 6 | 0.0% | 1 | 5 | 30.125 | 30.125 | 34.25 | 35.75 | 16.15 | 16.15 to 53.55 |
| ES_NQ_confluence | 5m | 15m | es_only_rejected | 16 | 12 | 25.0% | 0 | 16 | 5.625 | 19.375 | 19.75 | 12.5208 | 19.75 | 12.1833 to 24.3667 |
| ES_NQ_confluence | 5m | 15m | neither_rejected | 41 | 19 | 53.66% | 2 | 39 | 22.75 | 22.75 | 20.3537 | 16.0227 | 16.7179 | 13.6154 to 28.8986 |
| ES_NQ_confluence | 5m | 15m | nq_only_rejected | 12 | 10 | 16.67% | 0 | 12 | 1.875 | 6.75 | 6.125 | -3.2188 | 6.125 | -12.05 to 16.15 |

## High-volatility minute audit

Extreme minute bars are identified with a robust z-score of at least 8, using the session's median close-to-close return and median absolute deviation. Every flagged minute is compared against the original tick prints for exact OHLCV reconciliation.

| Instrument | Timestamp ET | Close return (pts) | Robust z | Range (pts) | Volume / day median | Tick records | Tick OHLCV match |
|---|---|---:|---:|---:|---:|---:|---|
| NQ | 2026-11-09T14:38:00-05:00 | 87.75 | 9.44 | 124.75 | 24.9x | 5895 | True |
| ES | 2026-11-09T14:38:00-05:00 | 16.75 | 11.3 | 23.75 | 59.93x | 20102 | True |

## Interpretation

- NQ executed-orderflow primary returns are delta-direction aligned; ES/NQ confluence primary returns are raw NQ points. Do not compare these columns as if they were the same unit/sign convention.
- Event windows that contain a robust extreme minute are separately excluded as a sensitivity check. The 14:38 ET NQ/ES impulse reconciles exactly to tick-level OHLCV; it is not deleted from the original sample.
- The event study's means can be dominated by a small number of high-volatility intervals; inspect medians, trimmed means, shock-excluded means and leave-one-block-out ranges alongside means.
- A reduced non-overlap subset is a sensitivity check only. The original 3m and 5m bars still describe the same underlying session and are not independent replications.
- Tick-level OHLCV reconciliation supports that flagged minute bars faithfully aggregate the supplied tick file; it does not authenticate the vendor feed or prove exchange-time ordering.
- One session cannot establish that order-flow features predict price or that the effect generalizes to other days/regimes.
- No filter is promoted. No strategy parameters or frozen ledgers are changed.

## Next gate

Repeat the identical frozen methodology on several independent weeks of dated NQ/ES trade prints, and collect BBO/MBP if quote response is to be evaluated. Do not pool continuous ratio-adjusted OHLCV as if it were executed order flow. No data purchase or subscription is authorized by this code.
