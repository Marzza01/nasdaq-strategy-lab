# Fede Bootcamp Days 13, 22 and 26 - liquidity hierarchy and multi-timeframe cross-check

Date: 2026-12-05
F01 questions: F01-01 (relevant swing), F01-02 (liquidity reference relevance), F01-03 (POI reaction), F01-06 (Daily internal/external liquidity)
All three sources use Spanish YouTube automatic captions; no human-verbatim audio review has been completed.

## Source identity

- Day 13, Tomas de Liquidez: https://www.youtube.com/watch?v=66XrQphkgbE ; reports/_source_caption_temp/66XrQphkgbE.es.vtt ; 1338 cues ; SHA-256 6fd3c781056d66beacb9fcd59348d991959645e91eafc1004c0babbbb6dae217
- Day 22, Daily Bias: https://www.youtube.com/watch?v=pF3-VLd0Tgg ; reports/_source_caption_temp/pF3-VLd0Tgg.es.vtt ; 2292 cues ; SHA-256 5c5d995d3da8d973886442a0e126e06fc278ae62dd73e7247e46ce77aa12d9f9
- Day 26, SMT: https://www.youtube.com/watch?v=l568b_-taTY ; reports/_source_caption_temp/l568b_-taTY.es.vtt ; 1152 cues ; SHA-256 0d1b233d56cb7f032dd11e59176f2f4f28d9ca9fec425649129f576814e545cb

## 1. Day 13 - causal swing, internal liquidity and swing-side liquidity

### Causal reference and internal liquidity - 06:39-07:05
- In a bullish structure example, Fede asks which high caused the relevant low, identifies the lower low, and says everything inside is internal liquidity.
- He describes that internal liquidity as liquidity generation that can manipulate traders before price moves in the opposite direction.
- This is a source-specific example of the causal swing and the range inside it; it does not provide a universal pivot width or Daily/4H/1H selector.

### Close, wick and displacement - 07:05-07:44
- The captions distinguish a candle closing above a level from a wick reaching the zone without closing above it.
- The wick reaches the zone and price subsequently displaces below the low in the example; the speaker then identifies the high that caused the lower low as the relevant reference.
- Fede says liquidity is found above swing highs and below swing lows (07:44-07:50).

### Sweep plus structure - 05:31-06:01
- In the example, he waits for a lower-timeframe structure break after the liquidity take before considering the sell; he says not to act before that sequence is present.
- This is a contextual example, not a complete universal entry algorithm.

## 2. Day 22 - explicit Daily internal/external definition and a multi-timeframe example

### Daily reference levels - 14:18-15:17
- Fede names previous-day high, previous-day low and previous-day candle close as important references.
- In the example, he says price failed to displace to a new higher high after taking a swing high; despite the broader trend still being bullish, he considers a move toward the previous-day low.
- He then notes a reaction at an order block, a 4H liquidity take and four highs that remain untaken. The example shows how reference relevance depends on structure and what has or has not been displaced, not simply on one PDCC/PDH/PDL checkbox.

### Explicit Daily definitions - 16:36-17:08
- Fede says price moves from external liquidity to internal liquidity and from internal to external.
- Specifically when speaking about the Daily timeframe, he calls Daily FVGs internal liquidity.
- He calls the highs and lows of the Daily timeframe external liquidity.
- He then describes a 1H structure break, a 4H structure break, reaction to a 4H FVG and a Daily FVG, and an objective toward internal liquidity (17:18-17:53).

This independently corroborates the Day32 Daily definition: internal liquidity = FVGs of that timeframe; external liquidity = that timeframe's highs and lows. It is a 2025 source and remains version-scoped.

## 3. Day 26 - relative importance depends on timeframe

At 18:13-18:24, Fede says a 3-minute swing low may not deserve as much weight as a previous-day low, which is a Daily swing low. He also advises looking for SMTs aligned with higher-timeframe continuation rather than forcing countertrend SMTs (17:42-18:04).

This directly supports a relative relevance hierarchy: a Daily previous-day liquidity reference is not interchangeable with a small 3-minute swing. It does not define exact numeric weights or a universal scoring formula.

## 4. Combined source interpretation for F01

The historical sources now support these bounded statements:
1. On Daily, internal liquidity is a Daily FVG and external liquidity is a Daily high or low (Day22; corroborated by Day32).
2. Liquidity can sit above swing highs and below swing lows; the internal range in the Day13 example is considered relative to a causal swing and lower low.
3. A swing's relevance depends on timeframe; Day26 explicitly contrasts a 3-minute swing low with a previous-day low.
4. PDH, PDL and PDCC are important context references, but Day22's example shows that a prior-day reference does not alone override the broader trend; displacement, structure, POI reaction and unfilled liquidity also matter.
5. The 08:13 Day32 visual still scopes the narrated internal range to the active MNQ Daily chart; the MES Daily comparison panel has no matching labelled FVG boundary pair in that excerpt.

## 5. Remaining limitations

- These are 2025 Bootcamp sources with automatic captions, not human-verified transcripts.
- No universal numeric relevance score, swing/pivot width, tie rule or protected-swing lifecycle is specified.
- Exact price levels and selected Daily/4H/1H swings for the formal event cases remain unadjudicated.
- Day22 does not make PDCC a mandatory rule in the definitive 2026 strategy.
- Day13's sweep-plus-break example does not replace the model-specific 2026 entry sequence.
- The Day32 excerpt does not show an equivalent labelled MES internal FVG range.

## 6. Engineering decision

- Preserve the Daily internal/external definitions as a version-scoped 2025 rule, corroborated by Day22 and Day32.
- Preserve Day26's timeframe-relative relevance as a qualitative source rule; do not invent numeric weights.
- Keep exact swing selection and event-level POI adjudication manual.
- No automatic liquidity ranking, swing detector, trade signal, backtest trade or live order is enabled.
