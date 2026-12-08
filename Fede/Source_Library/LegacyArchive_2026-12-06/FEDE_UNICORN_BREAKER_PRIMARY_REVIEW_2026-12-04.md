# Fede Esses - ICT Unicorn Model x IFVG primary-source review

Date: 2026-12-04

**Status: primary Spanish auto-caption reviewed; partial Breaker definition recovered. Full lifecycle remains open. Historical 2024 source only.**

## Source identity

- YouTube video: https://www.youtube.com/watch?v=o--7Hb4dloA
- Title: ICT Unicorn Model x IFVG En Espanol
- Video ID: o--7Hb4dloA
- Channel/uploader: Fede Esses
- Upload date: 2024-06-09
- Duration: 07:40
- Retrieved track: es-orig (Spanish original automatic captions)
- Caption coverage: 500 cues through 00:07:38
- Caption VTT SHA-256: 1768db1e3ce87d873761c58fdbc967954836ec697a2ce3a11926879683576e8c
- The transcript review is based on original Spanish auto-captions.
- Selected 720p chart frames were extracted and visually reviewed at 00:05:19, 00:05:28, 00:05:38, 00:06:55, 00:07:05 and 00:07:15. Original audio has not been independently transcribed.

## Timestamped primary findings

| Topic | Primary-source statement / demonstration | Time |
|---|---|---|
| Fede's combination | He says he combines his IFVG entry model with a Breaker Block and Fair Value Gap; the alignment is described as a high-quality confluence. | 00:00:09-00:00:48 |
| Unicorn model | Fede says the Unicorn Model comes from ICT, but he combines it with his own IFVG entry model. | 00:01:50-00:01:58 |
| Breaker relevance | He warns viewers not to use just any Breaker Block. He shows a block that coincides with an FVG but says it is not a very relevant Breaker. | 00:04:52-00:05:08 |
| Partial Breaker definition | Asked what a Breaker Block is, he marks the exact block/area where price previously broke structure. He says price often rejects strongly from this area and describes it as a magnet for rejection. | 00:05:19-00:05:38 |
| Breaker + FVG entry sequence | When price touches the Breaker Block and aligns with an FVG, he says to look for an IFVG on lower timeframes, with a single gap on the path toward liquidity; this becomes the entry opportunity. | 00:06:52-00:07:08 |
| Example target | He describes aiming for the first 15-minute swing low; one example is closed around 1:3 R:R, while a hypothetical continuation could have been larger. Example-specific, not a universal target rule. | 00:07:08-00:07:18 |
| SMT management | He says he closed one trade early because of a strong SMT with the S&P 500; he believes strong SMT often means price does not reach the target or takes much longer. This is a historical discretionary exit observation, not a quantified threshold. | 00:01:31-00:01:40; 00:05:40-00:05:50 |

## Selected visual review

- 00:05:19: MNQ June 2024, 1-minute chart; a horizontal level is drawn around the prior structure area, but no fully bounded candle rectangle is labeled as the Breaker.
- 00:05:28: MNQ June 2024, 15-minute chart; the example shows a prior high followed by a sharp sell-off and a horizontal reference level, but the exact Breaker candle/zone edges are not identified.
- 00:05:38: MNQ June 2024, 1-hour chart; another horizontal level is visible around the structure area, again without a stated body/wick boundary.
- 00:06:55-00:07:15: MNQ 1-minute and ES daily panels are shown; the MNQ example includes a position box and a 50% retracement marker, while the transcript describes the lower-timeframe IFVG entry and liquidity target.

The selected frames support a structure-break level/area interpretation, but do not reveal a deterministic candle selection or exact zone boundary. Do not derive an automated rectangle from these screenshots.

## Cross-checks across the official Bootcamp

- **Day 31 — Trading plan (00:17:11–00:17:20):** FVG, Order Block and Breaker Block are listed as distinct higher-timeframe POI choices, including 4H, 1H and Daily areas.
- **Day 38 — Mi estrategia de por vida (00:09:09–00:09:20; 00:12:55–00:13:28):** Fede again lists FVG, OB and Breaker as separate POI options. After a relevant liquidity sweep, price may react to one of these areas; a lower-timeframe refinement can isolate a smaller OB.
- **Day 44 — Backtesting My Forex Strategy (00:26:10–00:26:35):** a Forex example explicitly reacts from a Breaker Block. It confirms practical POI use in another market, but does not define formation or lifecycle.

These cross-checks support Breaker as a distinct POI category and show it used after liquidity/structure context. They do not supply the missing qualifying swing, exact candle boundary, retest or invalidation rule.

## What is now primary-supported

1. A Breaker is not merely any block that overlaps geometrically with an FVG.
2. Fede associates it with the exact block/area where price previously broke structure.
3. He expects that area to act as a rejection zone.
4. The Unicorn setup combines Breaker + FVG confluence with a lower-timeframe IFVG entry and a single clear gap on the path to liquidity.
5. Strong SMT with SPX can be a reason to close a trade early in his 2024 examples.

## What remains unresolved

The video does not explicitly define:

- Whether the Breaker must be the last opposing candle / a specific Order Block.
- Which swing or structure break qualifies.
- Whether the break requires candle-body close or can be a wick.
- Exact zone boundaries (open/close/body/wick).
- Required retest depth, touch tolerance or acceptance.
- Invalidation, mitigation, expiry or when a Breaker stops being relevant.
- How to quantify "relevant" versus a coincidental FVG overlap.
- Whether these 2024 details remain the rule set for the definitive 2026 strategy.

The third-party 2024 course-text mirror adds a broken-Order-Block/opposite-side-retest description. That detail is compatible with the primary video at a high level, but the video does not explicitly confirm the full lifecycle. Keep it labeled secondary.

## Implementation decision

Upgrade Breaker from "POI-only mention" to "primary-supported partial definition." Do not enable a detector yet. A source-faithful implementation still needs the qualifying structure break, exact block boundary, retest rule and invalidation/expiry. Keep the 2024 Unicorn method separate from the definitive 2026 model until Fede's 2026 source confirms the same rule.

No signals, backtest trades or live orders were created.
