# Fede Protected Swing - F01 source-bounded cross-check

Date: 2026-12-05
Questions: F01-01 (external/causal swing), F01-02 (liquidity relevance), F01-04 (internal retracement vs structure change)

## Source identity and scope

- Bootcamp Day 26, **SMT**, video l568b_-taTY: https://www.youtube.com/watch?v=l568b_-taTY
  - Caption file: reports/_source_caption_temp/l568b_-taTY.es.vtt
  - SHA-256: 0d1b233d56cb7f032dd11e59176f2f4f28d9ca9fec425649129f576814e545cb
  - Spanish YouTube automatic captions; not independently human-verbatim verified.
- 2025 checklist, **The Checklist That Will Make Me Rich**, video 1lyqcNHUeo8: https://www.youtube.com/watch?v=1lyqcNHUeo8
  - Caption file: reports/_source_caption_temp/1lyqcNHUeo8.es-orig.vtt
  - SHA-256: 0fcf02f451be7cd2355daedc99e997bd0c51dcad73082025cfeedb9ecab2dee9
  - Spanish original caption track; not independently human-verbatim verified.

## 1. Protected High - Day 26 example (15:31-16:38)

Fede says he likes to think of the illustrated high as protected when these contextual pieces align:
1. SMT is in favor of the higher-timeframe trend.
2. A downside structure break occurs.
3. Price reacts from another FVG / relevant POI.
4. The POI reaction is on a medium timeframe and aligned with the higher-timeframe direction, while SMT is observed on a lower timeframe.

In this example he calls the high protected and places the stop above it.

**Boundary:** this is one bearish Protected High example. It does not say every SMT makes a high protected, does not define the external swing selector, and does not establish a general protected-high invalidation or expiry rule.

## 2. Protected Low - separate 2025 checklist examples

- **Positive example (15:00-16:00):** price sweeps a low, reacts from a 5m FVG and forms a lower-timeframe IFVG; Fede says that low becomes protected.
- **Negative example (21:00-22:00):** a different low is not protected because there was no prior liquidity take; Fede questions entering a buy without the sweep.

The positive example supports this source-scoped sequence: relevant sell-side liquidity sweep -> 5m FVG reaction -> lower-timeframe IFVG -> the swept low is treated as protected.

**Boundary:** this is a separate 2025 Protected Low example. It is not proven to be the symmetric inverse of the Day 26 Protected High.

## 3. SMT relevance lifecycle - distinct from protected-swing lifecycle (17:15-18:04)

Day 26 says SMT is not kept active indefinitely:
- SMT remains relevant until the intended movement/objective being sought is reached.
- After that objective, the SMT is no longer kept marked as active.
- The former SMT level becomes liquidity that may be taken later.

This clarifies the expiry of the SMT confluence; it does not resolve the invalidation or expiry of the Protected High/Protected Low swing itself. The two lifecycles must not be conflated.

## 4. What this adds to F01

- F01-01: protected-swing examples qualify particular highs/lows after contextual confluences; they do not define a universal Daily/4H/1H external-swing selector or causal-swing algorithm.
- F01-02: SMT has a source-described relevance endpoint when its intended objective is reached; after that, the former SMT level is treated as liquidity. This is not a numeric relevance score or standalone trade trigger.
- F01-04: a protected high/low example is not interchangeable with a BOS/MSS definition. Day 26's bearish Protected High and the 2025 checklist's bullish Protected Low are distinct, version-scoped examples. Do not reverse one to manufacture the other.

## 5. Still unresolved

1. Exact deterministic swing selection by timeframe, pivot width and equal-high/low handling.
2. Whether SMT is mandatory, optional or version-specific for protected swings.
3. Exact price action that invalidates a protected high/low.
4. The protected-swing expiry is not established: whether protection expires after a later sweep, structure break, POI failure, objective or session/day boundary.
5. Whether either historical example remains part of the definitive 2026 model.
6. Human-verbatim audio review and source-matched six-event chart adjudication.

## 6. Engineering decision

Keep Protected High, Protected Low, and SMT confluence expiry as separate evidence records. The historical examples are useful for manual review but do not authorize a detector, automatic swing promotion, bias flip, trade signal, backtest trade or live order. F01 remains partial; F02 remains pending.
