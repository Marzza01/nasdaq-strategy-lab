# Fede Esses - 2025 IFVG primary-source review

Date: 2026-12-04

**Status: primary 2025 IFVG rules recovered. Keep this version separate from the 2024 strategy and definitive 2026 model.**

## Primary sources

### 1. Que es un iFVG y como usarlo para mejorar tus entradas?

- Video: https://www.youtube.com/watch?v=VKhWcTvovCc
- Video ID: VKhWcTvovCc
- Uploader: Fede Esses
- Upload date: 2025-07-07
- Duration: 23:35
- Caption track: es-orig (Spanish original automatic captions)
- Caption cues: 1,457 through 00:23:34.039
- VTT SHA-256: 0c512affa9d0cd7bfa3dc538099af18bcf9077631dcd740ce7a3d44137660491

### 2. Las 2 formas mas efectivas de operar con IFVG

- Video: https://www.youtube.com/watch?v=4pTAGalGa9U
- Video ID: 4pTAGalGa9U
- Uploader: Fede Esses
- Upload date: 2025-08-28
- Duration: 15:32
- Caption track: es-orig
- Caption cues: 1,035 through 00:15:31.399
- VTT SHA-256: 6985bc7ad266c284e30a37597c509a8829aab426ff5bed096b57c47dcb38d3dc

A third primary source in the same playlist, The Checklist That Will Make Me Rich (1lyqcNHUeo8; 23:43; 1,414 es-orig cues), consolidates the 2025 method into four steps: Daily Bias, liquidity sweep, reaction to a 5m+ FVG and lower-timeframe IFVG. Its full review is FEDE_2025_FOUR_STEP_CHECKLIST_PRIMARY_REVIEW_2026-12-04.md.

All three sources use original Spanish auto-caption tracks, not manually transcribed audio.

## 2025 IFVG definition and entry rules

The July 2025 explainer states:

1. **FVG geometry:** a three-candle imbalance exists when the relevant wick of the first candle and wick of the third candle do not touch. If they overlap, the example is not treated as an FVG.
2. **IFVG inversion:** the FVG is invalidated when a candle body closes through the zone. A wick-only penetration is not sufficient.
3. **Directional implication:** after the FVG is inverted, Fede expects price to seek the nearest liquidity area. The concept is described as applicable across timeframes.
4. **Liquidity condition:** the example requires liquidity to be taken from an area and one unique FVG on the path to the target.
5. **Single-gap filter:** if several FVGs appear on the 1m chart, move to another execution timeframe (the example scales through 2m/3m) until one clear FVG remains. Do not force a trade when the path still contains multiple gaps.
6. **Entry:** the 2025 tutorial shows market entry at the close of the candle that invalidates the FVG.
7. **Stop:** for a long, place the stop below the last swing low; the candle that creates the IFVG is mentioned as an alternative, but Fede says he prefers the last low. Reverse the logic for shorts.
8. **Target:** aim for the nearest relevant liquidity/high/low. The target and stop location vary with the structure; the source does not give a universal fixed distance.
9. **Bias:** do not take an IFVG against the day's directional bias. The tutorial requires Daily Bias but does not define how to calculate it.
10. **Slow invalidation caution:** an example where a 1m FVG takes roughly 15-20 candles to invalidate is described as slow/choppy rather than a clean directional move. This is a qualitative caution, not a hard time threshold.

## Two 2025 IFVG models

The August 2025 video formalizes two distinct situations.

### A. Continuation trade

- Establish a clear Daily Bias and choose the day's target, which Fede calls Dragon Liquidity. Examples include London High, Previous Day High or Previous Day Low.
- Wait for opposing liquidity to be taken.
- Require a reaction to a higher-timeframe FVG of at least 5 minutes (or another relevant POI).
- Move to lower timeframes (1m/2m/3m) and wait for an internal liquidity take plus an IFVG.
- Keep one unique FVG on the path to the selected target.
- Enter when the IFVG invalidation candle closes.
- Prefer a target with no intervening FVG/POI obstacle likely to cause a reaction. The first or second clear swing can be considered; target selection remains contextual.

### B. Rebalance trade

- This is not simply a consolation trade when no continuation entry appeared.
- It is considered after the day's Dragon Liquidity target has been reached without the market rebalancing relevant inefficiencies along the way, while additional liquidity has accumulated.
- Wait for the target-area liquidity to be taken, a reaction to a relevant FVG of at least 5 minutes, an internal liquidity take and a lower-timeframe IFVG.
- The target is commonly the first clear 5m FVG/inefficiency with no obstacle in the path.
- Fede warns against forcing this model on 30-second charts. He says he lost three of four August trades after forcing a rebalance on 30-second charts; he frames this as a selection mistake, not a universal failure rate.
- He notes these trades may not offer 1:3 or 1:4 R multiples; that is not a universal win-rate or risk guarantee.

## Additional terminology and limits

- **Dragon Liquidity:** Fede's selected daily target; examples include London High and PDH/PDL. No single calculation formula is provided.
- **Obstacles:** intervening FVGs/POIs where price may react before reaching the target.
- **CISD:** the August video's auto-caption contains the phrase "changing state of delivery," which may refer to CISD, as a possible additional confirmation. It does not spell out the acronym or define the rule/anchor. The 2025 Day 34 source remains the primary CISD definition reference.
- **Daily Bias:** required by both videos, but the 2025 videos do not explain its calculation. Do not assume the 2024 Previous Day Candle Close rule automatically remains current.
- **Risk:** the videos show personal account results and examples, but do not establish a universal risk percentage, daily loss limit or fixed R multiple.

## Version comparison

- **2024 public strategy video:** Previous Day Candle Close bias, 09:30-11:00 ET, HTF discount/POI, IFVG body-close inversion, optional MSS confirmation and a 50% FVG/OB retracement entry.
- **2025 IFVG tutorial:** market entry at the close of the IFVG invalidation candle, liquidity sweep, one unique FVG on path, last-swing stop and nearest-liquidity target.
- **2025 two-model video:** separates continuation and rebalance, adds a minimum 5m HTF FVG reaction, lower-timeframe IFVG, Dragon Liquidity and no-obstacle target selection.
- **2025 checklist:** consolidates the method into four required confluences: Daily Bias, liquidity sweep, 5m+ FVG reaction and lower-timeframe IFVG. It does not make SMT or CISD mandatory.
- **Definitive 2026 model:** remains a separate source version. Do not copy 2024/2025 rules into the 2026 implementation without explicit confirmation.

**Implementation decision:** preserve these as a versioned 2025 IFVG model. They improve the historical rulebook but do not authorize changing the definitive 2026 detector or generating trades.
