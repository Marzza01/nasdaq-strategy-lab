# Definitive 2026 - M3 IFVG sequence review

Date: 2026-12-08

**Status: RETROSPECTIVE_ANNOTATION_ONLY; unresolved_body_vs_wick.**

Source: https://www.youtube.com/watch?v=IzV6U0RjU7k; cached original 2160p VP9 format 625, hash verified in previous checkpoint 9c40215. This pass examines four 12-second chart-cropped contact sheets (three-second sample interval, four panels per sheet, read left-to-right then top-to-bottom) spanning video 14:48-15:36, and five separately extracted chart crops at 14:55, 15:15, 15:16, 15:27 and 15:28. These are 21 inspected samples, not a continuous frame-by-frame inspection or independent audio verification. Grid windows are approximate video ranges, not exact chart timestamps. The manifest records extraction filters, offsets and hashes.

## Event-level evidence

One underlying chart event dated 20-Aug-2026, not separate trades on each timeframe. At 14:48-15:00, the chart changes from 1m to 30s. The broader lower FVG, horizontal prior low, sell-side sweep and bullish rebound are visible before the narrow zone is drawn. The exact 14:55 frame shows the rectangle selection handles while the rebound candles already exist; its left edge is aligned to the chart label 09:52:00. This is an annotation anchor, not proof of live signal eligibility.

The small bullish rebound candle appears to wick above the narrow zone while its body finishes within the zone; the following large bullish candle body ends above the upper edge. The source changes among 30s, 3m, 1m and back to 30s; these are different aggregations of the same event. The 15:15-15:16 frames show a long-position tool near the narrow zone with a chart time label at 09:54:30 in the latter frame. At 15:27-15:28 the box is adjusted to a higher entry level, near the large bullish candle's upper body end. The chart cursor label is not an execution timestamp. No exact price or first valid trade time is established.

The 14:48-15:00 Descript ASR passage describes a FVG being invalidated and used as an entry. The 15:11-15:28 passage describes possible entries, adding a contract and adjusting the stop. Neither establishes rejection of wick-only inversion or a universal strict close threshold. The position tool is drawn and adjusted after the price path is visible; it cannot establish what was known before the entry. The source provides a retrospective example, not live order evidence.

## Hypothetical position-tool variants

| Video time | Target (points) | Stop (points) | Display R:R | Closed tool value (points) |
|---|---:|---:|---:|---:|
| 15:15 | 32.25 | 32.25 | 1.00 | +32.25 |
| 15:16 | 32.25 | 28.25 | 1.14 | +32.25 |
| 15:27 | 35.00 | 34.50 | 1.01 | -34.50 |

These are visible tool configurations of one retrospective chart, not three independent trades or verified actual results. They supplement the earlier 15:20/15:25 observations (35 target, stops 58.25/41.50, ratios 0.60/0.84). The 15:27 near-1:1 tool setting narrows the earlier apparent numeric discrepancy with the ASR at 15:28 but does not prove which variant the speaker intended, whether it was taken, or what the realized result was. Do not treat any target, stop, displayed result, quantity, or R:R as a universal M3 parameter.

## Decision and next evidence

The 30s wick-before-body geometry remains a candidate discriminating event but the retrospective tool placement does not establish first accepted confirmation. A causal replay with the same source-defined zone, chart OHLC and actual acceptance statement or an explicit primary rule is needed; historical Day 28 cannot silently fill that gap. 17:18-18:11 M2 and 19:30-19:49 M1 remain separate queues.

IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick; B-2026 backtest remains blocked. No detector changes, new signals, trading execution or return estimates.
