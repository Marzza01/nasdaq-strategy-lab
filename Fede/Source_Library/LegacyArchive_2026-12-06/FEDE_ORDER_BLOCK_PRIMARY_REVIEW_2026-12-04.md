# Fede Esses - Order Block primary-source review

Date: 2026-12-04

**Status: historical primary Order Block criteria are partially documented. The definitive 2026 candle boundary, mitigation and invalidation rules remain open; do not enable an automated OB detector.**

## Primary sources

### Bootcamp Day 18 — Order Block
- Video ID: \`cxOu2bcgDjo\`
- URL: https://www.youtube.com/watch?v=cxOu2bcgDjo
- Duration: 32:30.32
- Track: Spanish YouTube auto-captions (\`es\`)
- Caption cues: 2,100
- VTT SHA-256: \`28231b6a342005fb89ee3848461927df1516cb32f02643138566d49113db97c5\`

### Bootcamp Day 31 — Trading plan
- Video ID: \`8-gG13AyuSA\`
- Duration: 22:54.16
- Track: Spanish YouTube auto-captions (\`es\`)
- Caption cues: 1,314
- VTT SHA-256: \`0228cbf748902a021f2ebe6177e70b177b84732e43802b05b38020bec39e44c1\`

### Bootcamp Day 38 — Mi estrategia de por vida
- Video ID: \`VYPi2B-B7aw\`
- Duration: 37:59.20
- Track: Spanish YouTube auto-captions (\`es\`)
- Caption cues: 2,350
- VTT SHA-256: \`177feda8e4380e7b0f02ee08b8af62f08dcad21e77eb886eae00a8a03ea3386b\`

These are primary Fede Bootcamp caption tracks. Findings are transcript-grounded; chart-level candle boundaries were not manually adjudicated in this review.

## Day 18 — historical definition and quality criteria

### Basic identification
- Fede describes an Order Block as the last candle opposing the new directional move before a market-structure shift / CHoCH (00:02:31–00:02:50; 00:03:24–00:03:46).
- In a bearish shift, the example is the last bullish candle before the bearish break; in a bullish shift, the inverse.
- He also describes the block as the origin/starting area of the impulse and as a zone associated with liquidity-taking and a later return (00:01:45–00:02:50).
- This is a historical identification rule, not proof that every last opposing candle is a valid high-quality OB.

### High-quality OB checklist
Fede lists the following historical quality conditions (00:05:41–00:07:14):
1. The block should leave an inefficiency / FVG that price is expected to revisit or fill.
2. The OB should lead to a BOS that produces an MSS.
3. Liquidity should have been taken before the OB is created and/or before price returns to touch the OB. The caption wording describes both relationships; the exact event ordering needs chart adjudication.
4. The OB must be unmitigated. Once it has been used, Fede says it is no longer considered an area of interest.
5. If price does not reach the OB and instead reacts to an imbalance, the intermediate move may be treated as liquidity/inducement on the way to the block.

Fede warns that price does not always react to an OB; it may react to an FVG instead (00:07:27–00:07:46). Therefore an OB is a POI candidate, not a guaranteed reaction level.

### Zone boundaries changed within the lesson
- At 00:02:57–00:03:09, he says to draw a rectangle around the wick of the last candle before the trend change; the rectangle may include the body only or the body plus wick, at the trader's discretion.
- At 00:13:34–00:13:41, he says his current practice in that lesson is to mark the body only; earlier he sometimes marked the entire candle.
- At 00:13:19–00:13:34, he describes refining an OB by moving down from 4H to 1H and 30m to identify the smaller sub-zone that actually reacts.
- At 00:16:46–00:17:03, he says price may react to a broader area even when the exact body-only zone is not the whole reaction; refinement and relevance still need judgment.

These statements are not one universal boundary rule. Preserve the body-only preference as the stated practice in that lesson, while keeping wick/full-candle alternatives as historical variants. Exact 2026 boundary remains open.

### Decisional and extreme Order Blocks
Day 18 distinguishes two historical references (00:07:49–00:09:58; 00:14:12–00:14:32):
- **Decisional OB:** the last opposing candle immediately before the BOS.
- **Extreme OB:** the last opposing candle before the larger trend change / full impulse.
- Price may use or sweep the decisional block and then continue to the extreme block; they can be separate POI levels.
- Fede says the older high-timeframe extreme-block approach could produce too few trades and that he no longer operated that approach at the time of this lesson (around 00:09:54–00:10:10).

Do not assume both zones are always valid or that the older extreme-only method is the definitive 2026 model.

### Historical use and directional filter
- A worked example combines 15m structure break, 30m FVG reaction, a swing-high liquidity take, an unmitigated OB and a move toward the relevant low (00:15:14–00:16:06).
- A separate strategy slide lists higher-timeframe OB, inducement and FVG or MSS as components (00:24:50–00:25:05).
- Fede says POIs should be aligned with trend and used for continuation; he warns against countertrend Order Blocks (00:27:10–00:27:31).

## Cross-checks from Days 31 and 38

- **Day 31 (00:17:11–00:17:20):** FVG, Order Block and Breaker Block are listed as possible higher-timeframe POIs, including 4H, 1H and Daily areas. This supports their POI role, not a common boundary or interchangeable lifecycle.
- **Day 38 (00:09:09–00:09:20):** FVG, Order Block and Breaker Block are again listed as possible POI types.
- **Day 38 (00:12:55–00:13:28):** after a relevant liquidity sweep, price may react to an FVG, OB or Breaker; a lower-timeframe refinement identifies a smaller OB area. This confirms contextual use alongside liquidity and SMT, not a deterministic OB detector.

## Keep related concepts separate

- The 2024 strategy video uses FVG/OB as historical retracement-entry areas, including a 50% entry example; it does not define the full OB lifecycle.
- The 2022 ICT-model video uses "Reject Block" as a wick-oriented rejection label. This does not make Reject Block, ordinary Order Block and Breaker Block interchangeable.
- The 2024 Unicorn source partially defines Breaker as the area where price previously broke structure and often rejects; its lifecycle remains a separate open task.
- Day 38 lists FVG, OB and Breaker as distinct POI options. Do not collapse them into one detector.

## Unresolved for the definitive 2026 model

1. Exact OB candle selection when there are multiple opposing candles or a multi-candle series.
2. Whether the canonical 2026 boundary is body-only, wick-to-body, or full candle, and whether it varies by timeframe/model.
3. Deterministic decisional vs extreme selection and the qualifying BOS/MSS swing.
4. Exact ordering and scope of prior liquidity take relative to OB formation and first retest.
5. Mitigation definition: whether any touch consumes the zone, how refinement affects mitigation, and whether partial fills count.
6. Price invalidation, expiry, and treatment of OBs that fail to react.
7. Whether Day 18's FVG/BOS/MSS/liquidity quality checklist remains mandatory in the definitive 2026 strategy.

## Implementation decision

- Keep OB selection manual and version-scoped.
- Do not promote the historical Day 18 quality checklist into definitive 2026 filters without chart/event adjudication.
- Do not merge OB, Reject Block and Breaker Block.
- Keep the automated OB detector disabled until exact 2026 candle selection, zone boundary, mitigation and invalidation are confirmed.

No trade signals, backtest trades or live orders were created.
