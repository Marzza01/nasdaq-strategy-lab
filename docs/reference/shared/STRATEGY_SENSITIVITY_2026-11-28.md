# Sensitivity audit ? 2026-11-28

Existing exploratory April MNQ sample; five sessions, not a new holdout. All strategy rules unchanged. Costs in USD per completed round trip, additional to existing modeled fees/slippage.

| Variant | Trades | Net USD | Positive / negative / flat days | Leave-one-session-out net range | Extra $5/trade net | Extra $10/trade net |
|---|---:|---:|---|---:|---:|---:|
| baseline | 44 | 185.52 | 4/1/0 | 89.52 to 271.30 | -34.48 | -254.48 |
| baseline_smt | 7 | 184.80 | 4/1/0 | 90.00 to 226.80 | 149.80 | 114.80 |
| refined | 17 | 160.38 | 3/2/0 | 28.38 to 228.38 | 75.38 | -9.62 |
| refined_smt | 6 | -52.00 | 2/2/1 | -110.00 to 32.00 | -82.00 | -112.00 |

| Session | Baseline | Baseline SMT | Difference | Refined | Refined SMT |
|---|---:|---:|---:|---:|---:|
| 2026-04-06 | 89.04 | 58.00 | -31.04 | 132.00 | 58.00 |
| 2026-04-07 | 96.00 | 16.00 | -80.00 | -23.06 | -84.00 |
| 2026-04-08 | -85.78 | -42.00 | 43.78 | -68.00 | -42.00 |
| 2026-04-09 | 85.46 | 58.00 | -27.46 | 45.44 | 0.00 |
| 2026-04-10 | 0.80 | 94.80 | 94.00 | 74.00 | 16.00 |

Leave-one-session-out is a descriptive sensitivity check, not cross-validation or independent evidence. It excludes one previously inspected session at a time without refitting. Additional flat costs are hypothetical and do not capture fill probability, gaps or latency.

Fabio and hybrid: one known NQ session only; cannot compare absolute USD results with MNQ or infer consistency. No live data, no spend, no orders. Keep candidates unchanged and seek new synchronized sessions.
