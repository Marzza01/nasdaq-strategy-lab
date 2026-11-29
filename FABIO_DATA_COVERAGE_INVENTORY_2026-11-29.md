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
