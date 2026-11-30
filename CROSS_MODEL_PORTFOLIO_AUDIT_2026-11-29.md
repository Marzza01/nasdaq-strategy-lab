# Cross-model portfolio compatibility audit

Date: 2026-11-29 | Fixed weights | Daily P&L overlay only

**Purpose:** test whether the five existing A/B/C OHLCV proxies offset one another under two predeclared equal-weight schemes. This is not a portfolio optimizer, trade-level execution simulator, or out-of-sample test.

- Sessions: 132 (2026-05-26 to 2026-11-25)
- Source status: exploratory_ohlcv_profile_proxy_not_fabio_reproduction
- Source SHA-256: 39305de94fd39e5cb3e4fbce8991e8cc1911fef3bb8d51a9f1934fdc3427cc9b

## Standalone model diagnostics

| Proxy | Trades | Net USD | Session PF | Positive sessions | Max daily DD USD |
|---|---:|---:|---:|---:|---:|
| A_migration_breakout | 827 | -4526.00 | 0.477 | 50 | 4574.00 |
| A_value_rejection | 699 | -2929.00 | 0.567 | 52 | 2945.00 |
| B_refined_baseline | 518 | -5145.50 | 0.348 | 44 | 5203.50 |
| C_migration_context | 61 | -485.50 | 0.627 | 19 | 517.50 |
| C_rejection_context | 21 | 18.00 | 1.043 | 9 | 278.00 |

## Fixed-weight portfolio overlays

| Overlay | Weighted trade equivalents | Net USD | Session PF | Positive sessions | Max daily DD USD |
|---|---:|---:|---:|---:|---:|
| equal_five_sleeves | 425.20 | -2613.60 | 0.291 | 37 | 2613.60 |
| equal_A_B_C_families | 440.67 | -3035.58 | 0.280 | 41 | 3037.58 |

## Additional cost sensitivity

| Overlay | +$0/trade | +$1/trade | +$2/trade | +$5/trade |
|---|---:|---:|---:|---:|
| equal_five_sleeves | -2613.60 | -3038.80 | -3464.00 | -4739.60 |
| equal_A_B_C_families | -3035.58 | -3476.25 | -3916.92 | -5238.92 |

## Daily P&L correlation matrix

| Model | A_migration_breakout | A_value_rejection | B_refined_baseline | C_migration_context | C_rejection_context |
|---|---:|---:|---:|---:|---:|
| A_migration_breakout | 1.000 | 0.017 | 0.122 | -0.001 | -0.056 |
| A_value_rejection | 0.017 | 1.000 | 0.041 | 0.179 | -0.022 |
| B_refined_baseline | 0.122 | 0.041 | 1.000 | 0.298 | 0.092 |
| C_migration_context | -0.001 | 0.179 | 0.298 | 1.000 | -0.207 |
| C_rejection_context | -0.056 | -0.022 | 0.092 | -0.207 | 1.000 |

## Monthly net P&L (USD)

| Month | A_migration_breakout | A_value_rejection | B_refined_baseline | C_migration_context | C_rejection_context | Equal five | Equal A/B/C |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-05 | -172.50 | -298.00 | -46.00 | 0.00 | -42.00 | -111.70 | -100.75 |
| 2026-06 | -1930.50 | -356.00 | -1284.00 | -304.00 | 174.00 | -740.10 | -830.75 |
| 2026-07 | -373.00 | -141.00 | -445.00 | 216.50 | -84.00 | -165.30 | -211.92 |
| 2026-08 | -738.50 | -786.50 | -618.00 | -52.00 | 190.00 | -401.00 | -437.17 |
| 2026-09 | -132.50 | -574.50 | -932.00 | -190.00 | 32.00 | -359.40 | -454.83 |
| 2026-10 | -343.50 | 50.00 | -566.50 | 6.00 | -168.00 | -204.40 | -264.75 |
| 2026-11 | -835.50 | -823.00 | -1254.00 | -162.00 | -84.00 | -631.70 | -735.42 |

## Interpretation

- The overlays are fixed, not optimized. No best-weight combination is selected.
- Session profit factor is calculated from positive and negative daily P&L totals; it is not trade-level profit factor.
- Pairwise correlations use daily net P&L, not percentage returns. Low correlation alone does not imply diversification benefit when the components have negative expectancy.
- The portfolio weights normalize exposure to one MNQ-equivalent unit. Fractional MNQ sleeves are not directly executable.
- C_rejection_context is only +USD 18 across 21 trades in the source sample; its small sample and instability do not establish an edge.
- The equal-weight overlays remain materially negative. Combining the proxies does not solve their negative expectancy.
- Review monthly results and the daily CSV before any further hypothesis. Do not promote a model or enable live execution from this diagnostic.

## Limitations

- All 132 sessions were already inspected during development; this is not an untouched holdout or prospective validation.
- The five inputs are OHLCV-based research proxies, not complete reproductions of the proprietary A/B/C strategies.
- This is a daily aggregated P&L overlay. It does not model simultaneous positions, intraday capital conflicts, order priority, margin, or trade-level portfolio drawdown.
- Fractional sleeve weights are analytical exposure normalization; 0.2 MNQ or 1/6 MNQ is not directly executable as a single futures contract.
- The fixed weights were specified for a diagnostic comparison, not optimized or selected from the sample.
- Costs already embedded in the source are retained. Additional-cost sensitivity is linear and uses weighted trade-equivalents; it is not a fill simulation.
- The source data are OHLCV proxies and do not provide multi-day executed order flow, BBO, MBP, or MBO.
- A positive daily overlay would still not establish a tradable edge; a negative overlay cannot be repaired by relabeling the portfolio.

## Reproducibility

Run py -3 cross_model_portfolio_audit.py. Outputs: reports/cross_model_portfolio_audit_2026-11-29.json, reports/cross_model_portfolio_daily_2026-11-29.csv, and this report.
