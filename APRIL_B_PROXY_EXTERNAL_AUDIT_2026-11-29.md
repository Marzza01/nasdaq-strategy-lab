# April external sample audit - 2026-11-29

Five-session diagnostic only. Both tested variants are B-style OHLCV proxies, not Fede's full strategy. Fabio A is not evaluated.

Source SHA-256: f2519651e953edaf543e5dfdcabb4d3d749e46ca7d329e8f3856565902825f6b. Dates: 2026-04-06 to 2026-04-10. MNQ continuous ratio-adjusted series, 120 one-minute bars per day, 09:30-11:29 US/Eastern.

## Campaign metrics

| Model | Trades | Win rate | PF | Net | Expectancy/trade | Closed DD | Max loss streak | Long net | Short net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline_ifvg_invalidation | 44 | 47.73% | 1.1998 | USD 185.52 | USD 4.22 | USD 210.32 | 4 | USD 147.02 | USD 38.50 |
| sweep_inversion_retest | 17 | 52.94% | 1.4773 | USD 160.38 | USD 9.43 | USD 126.00 | 3 | USD 24.94 | USD 135.44 |

## Daily net

| Model | Date | Trades | Wins | Net | Closed DD |
|---|---|---:|---:|---:|---:|
| baseline_ifvg_invalidation | 2026-04-06 | 9 | 5 | USD 89.04 | USD 110.00 |
| baseline_ifvg_invalidation | 2026-04-07 | 12 | 6 | USD 96.00 | USD 126.00 |
| baseline_ifvg_invalidation | 2026-04-08 | 8 | 3 | USD -85.78 | USD 126.00 |
| baseline_ifvg_invalidation | 2026-04-09 | 6 | 3 | USD 85.46 | USD 46.54 |
| baseline_ifvg_invalidation | 2026-04-10 | 9 | 4 | USD 0.80 | USD 168.00 |
| sweep_inversion_retest | 2026-04-06 | 4 | 3 | USD 132.00 | USD 42.00 |
| sweep_inversion_retest | 2026-04-07 | 5 | 2 | USD -23.06 | USD 126.00 |
| sweep_inversion_retest | 2026-04-08 | 4 | 1 | USD -68.00 | USD 84.00 |
| sweep_inversion_retest | 2026-04-09 | 1 | 1 | USD 45.44 | USD 0.00 |
| sweep_inversion_retest | 2026-04-10 | 3 | 2 | USD 74.00 | USD 42.00 |

## Cost stress

| Model | Extra cost/trade | Trades | Net | PF |
|---|---:|---:|---:|---:|
| baseline_ifvg_invalidation | USD 0.00 | 44 | USD 185.52 | 1.1998 |
| sweep_inversion_retest | USD 0.00 | 17 | USD 160.38 | 1.4773 |
| baseline_ifvg_invalidation | USD 0.50 | 44 | USD 163.52 | 1.174 |
| sweep_inversion_retest | USD 0.50 | 17 | USD 151.88 | 1.4467 |
| baseline_ifvg_invalidation | USD 1.00 | 44 | USD 141.52 | 1.1487 |
| sweep_inversion_retest | USD 1.00 | 17 | USD 143.38 | 1.4168 |
| baseline_ifvg_invalidation | USD 2.00 | 44 | USD 97.52 | 1.1001 |
| sweep_inversion_retest | USD 2.00 | 17 | USD 126.38 | 1.359 |
| baseline_ifvg_invalidation | USD 3.00 | 44 | USD 53.52 | 1.0537 |
| sweep_inversion_retest | USD 3.00 | 17 | USD 109.38 | 1.3038 |
| baseline_ifvg_invalidation | USD 5.00 | 44 | USD -34.48 | 0.967 |
| sweep_inversion_retest | USD 5.00 | 17 | USD 75.38 | 1.2005 |

## Slippage stress

| Model | Slippage points/side | Trades | Net | PF |
|---|---:|---:|---:|---:|
| baseline_ifvg_invalidation | 0.25 | 44 | USD 185.52 | 1.1998 |
| sweep_inversion_retest | 0.25 | 17 | USD 160.38 | 1.4773 |
| baseline_ifvg_invalidation | 0.50 | 44 | USD 150.00 | 1.1595 |
| sweep_inversion_retest | 0.50 | 17 | USD 150.88 | 1.4438 |
| baseline_ifvg_invalidation | 0.75 | 44 | USD 125.50 | 1.1318 |
| sweep_inversion_retest | 0.75 | 17 | USD 118.12 | 1.3434 |
| baseline_ifvg_invalidation | 1.00 | 43 | USD 136.58 | 1.1483 |
| sweep_inversion_retest | 1.00 | 17 | USD 22.68 | 1.0579 |
| baseline_ifvg_invalidation | 1.50 | 43 | USD -12.42 | 0.9874 |
| sweep_inversion_retest | 1.50 | 17 | USD -75.14 | 0.8227 |

## Same sweep/inversion proxy across the two datasets

| Dataset | Sessions | Trades | PF | Net |
|---|---:|---:|---:|---:|
| MarketParquet April 6-10 | 5 | 17 | 1.4773 | USD 160.38 |
| MultiAlphas May 26-Nov 25 | 132 | 518 | 0.639 | USD -5145.50 |

The sweep/inversion variant calls the same mnq_multiday.refined function and uses the same backtest simulator and fee/slippage/stop/target assumptions in both runs. The April sample is only five sessions, predates the later development window, and comes from a different continuous futures archive. This disagreement is a warning about sample size, regime and source comparability; it is not evidence of a robust edge or a valid forward holdout.

## Execution and causality checks

- All five sessions contain 120 contiguous MNQ one-minute bars, from 09:30 through 11:29 ET.
- Source timestamps are documented as naive US/Eastern bar opens; conversion uses the America/New_York timezone database, not a hard-coded UTC offset.
- Every prefix of every session was replayed for both variants; earlier signals remained unchanged when later bars were appended.
- Every simulated entry occurs at the next bar open; trade ledgers are chronological and positions do not overlap.
- The OHLCV source has no aggressor-side delta. The Fabio/order-flow component is zero and is excluded from this check.

## Interpretation limits

- Five sessions are too few for a statistical conclusion or robust holdout.
- Both evaluated models are B-style OHLCV proxies, not Fede's complete 2026 strategy.
- No Fabio A model is evaluated because OHLCV contains no aggressor-side delta; the A signal component is zero.
- Continuous ratio-adjusted futures prices are not verified dated-contract fills.
- OHLC bars cannot resolve intrabar path, queue priority, bid/ask spread or latency.
- The sample has already been inspected, predates the May-November development period, and must not be treated as a future untouched holdout.

The April sample is now considered consumed for research and must not be reused as an untouched holdout. A larger, dated-contract sample and a separately reserved chronological holdout are still required.
