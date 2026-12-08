# Fede B-2026 — sub-minute data availability audit

Date: 2026-12-04

**Status: local data cannot resolve the three same-1m-bar penetration/reclaim ambiguities. No tick/seconds/15s/30s data is present for the six event dates. Do not infer intrabar order from OHLC.**

## Scope

Six unique B-2026 candidate events were retained after deduplicating seven chart rows:

| Date | Candidate window | Level | Chart timeframe | Chronology status |
|---|---|---|---:|---|
| 2026-06-03 | NY AM 09:30–11:00 | Previous-week high | 1m | Same-bar ambiguous |
| 2026-10-07 | NY AM 09:30–11:00 | Previous-week high | 1m | Same-bar ambiguous |
| 2026-10-14 | Asia 08:00–09:30 | Previous-day low | 1m | Same-bar ambiguous |
| 2026-07-31 | NY AM 09:30–11:00 | Previous-week low | 5m | Distinct-bar chronology candidate |
| 2026-08-07 | NY AM 09:30–11:00 | Previous-day high | 5m | Sweep outside candidate window |
| 2026-09-25 | NY AM 09:30–11:00 | Previous-day high | 5m / 15m | Sweep outside candidate window; two rows are one event |

## Local data inspected

The data folder contains:
- Full-session ES/NQ/MNQ 5m and 15m Parquet datasets.
- A shared NQ/ES 1m dataset and 1m candidate-match datasets.
- MNQ/ES/NQ 1m sample CSVs.
- A separate ESZ6/NQZ6 tick and tape-seconds sample for 2026-11-09 only.

The local data folder contains no tick, tape-seconds, 1-second, 15-second, 30-second or other sub-minute market data for 2026-06-03, 2026-10-07, 2026-10-14, 2026-07-31, 2026-08-07 or 2026-09-25.

The 2026-11-09 tick/tape-seconds sample is unrelated to the six candidate dates and cannot resolve them. The existing tick-reconciliation and tick-execution Python files are code/tests, not historical tick data for these events.

## Three same-bar ambiguities

1. **2026-06-03:** penetration and reclaim both timestamped 09:50 ET on the same 1m OHLC candle; 1m IFVG becomes available at 09:55.
2. **2026-10-07:** penetration and reclaim both timestamped 10:26 ET on the same 1m OHLC candle; 1m IFVG becomes available at 10:28.
3. **2026-10-14:** penetration and reclaim both timestamped 08:36 ET on the same 1m OHLC candle; 1m IFVG becomes available at 08:47.

A single OHLC candle records the high and low but does not reveal whether the penetration happened before the reclaim. No intrabar sequence is inferred.

## Two outside-window exclusions

- **2026-08-07:** penetration occurs at 08:31 ET in the Asia 08:00–09:30 window, outside the candidate NY AM 09:30–11:00 window. Later reclaim/IFVG inside NY AM does not move the original sweep into the candidate window.
- **2026-09-25:** penetration occurs at 01:32 ET outside the strategy windows. Later reclaim/IFVG does not make it an in-window sweep. The 5m and 15m chart rows are alternative timeframes of the same unique event, not two events.

## Data availability conclusion

- The 2026-07-31 event remains the only distinct-bar chronology candidate; it is still not a model pass.
- The three same-bar events require tick/sub-minute data or a source-matched original chart/audio sequence.
- The two outside-window events remain excluded from the NY AM candidate sample.
- The 2026-11-09 tick sample must not be substituted for missing dates.
- Manual model adjudications remain **0**; trade signals, backtest trades and live orders remain **0**.

## Implementation decision

Do not guess the intrabar order, fabricate tick data, or upgrade any same-bar candidate to a pass. Keep the six-event gate open until source-matched chart/audio or correctly dated tick/sub-minute data is available.
