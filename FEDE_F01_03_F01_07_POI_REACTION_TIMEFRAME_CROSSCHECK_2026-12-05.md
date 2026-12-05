# F01-03 / F01-07 - POI reaction and timeframe cross-check

Date: 2026-12-05
Status: partial; no rule is promoted to a signal or execution condition.

## Scope and source versioning

- F01-03 primary question window: Bootcamp Day 22, video pF3-VLd0Tgg, 19:00-25:00 (formal window retained).
- Supplementary Day 22 context: 17:20-17:53, covering the higher-timeframe structure/POI explanation.
- Historical corroboration only: Day 13 (66XrQphkgbE), June 2025 entry methods (b3J2WrpJVa8), and July 2025 checklist (1lyqcNHUeo8).
- F01-07 primary source: definitive 2026 strategy (IzV6U0RjU7k, published 2026-08-27).

All caption tracks are automatic. Day 22 has a Descript ASR transcript, but it is not human-verified. The June and July 2025 original audio files are acquired and SHA-256 verified, but were not transcribed because the connected Descript workspace had exhausted its monthly transcription allowance. None of these limitations is represented as human-verbatim audio verification.

## F01-03 - historical 2025 POI reaction and reading sequence

### Day 22: structure and POI context (supplementary 17:20-17:53)

The Spanish caption track describes this order:

1. A 1H structure break is identified (around 17:20-17:33).
2. A 4H structure break is then identified (around 17:34-17:40).
3. Price is described as reacting to a 4H FVG POI (around 17:40-17:43).
4. The Daily timeframe is also described as reacting to a Daily FVG (around 17:43-17:48).
5. The anticipated objective is Daily internal liquidity (around 17:48-17:53).

This is one source-specific example. It does not identify readable numeric POI boundaries or a universal ranking among several FVGs.

### Day 22: formal question window (19:21-19:37 and 24:50)

- Around 19:21-19:28, Fede says the trader can react to a point of interest or to a liquidity take; either can be relevant in the illustrated context.
- Around 19:30-19:37, the described sequence includes a liquidity take, FVG invalidation, and continued reference to 4H/1H structure.
- Around 24:50, the video shows a 4H chart while the narration contrasts a 15m bullish structure break with bearish 4H/1H context and looks for sells toward previous-day lows. The lower-timeframe bullish break alone does not overturn the higher-timeframe bearish reading in this historical example.

The sequence is context-dependent, not a complete universal POI lifecycle or an automatic direction-flip formula.

### Visual manifest correction from original frames

Manual inspection of the original Day 22 screenshots found three stale timeframe descriptions in the existing manifest:

| Video time | Verified chart | Original-frame SHA-256 |
|---|---|---|
| 17:22 | 1H | f4f46b48d80b31122622c84340a47d789d33417dc2187d8dd47cfbd5339129de |
| 17:42 | 4H | c5aae211ffaadef8760546ee666ef68c828147ea9269bcfd8ac969b2cf334232 |
| 20:00 | 15m | b043d3457a7d7327755cc9042a9661650c9471017348d5c768d893cb5f409953 |

The prior descriptions had 17:22 and 17:42 reversed and described 20:00 as 1m. The source frames themselves were not changed. The 19:21 frame is 1H and the 24:50 frame is 4H.

### Historical supporting methods - kept version-scoped

- Day 13 describes a liquidity sweep followed by lower-timeframe confirmation/structure break before considering the sell. This supports waiting for confirmation after the sweep in that historical example; it does not define a universal confirmation algorithm.
- The June 2025 entry-methods lesson captions and visuals describe FVG/OB POI reactions, liquidity sweeps across 15m/1H/4H, structure continuation, opposing liquidity, and IFVG/CISD/FVG-retest/SMT concepts. Its original audio has not been transcribed in this pass; keep these as caption-derived historical context.
- The July 2025 checklist sequence is Daily Bias Claro -> Liquidity Sweep -> reaction to an FVG of at least 5m -> lower-timeframe IFVG. Its reviewed example shows a 5m FVG reaction followed by a 1m IFVG entry reference. This is a 2025 version-specific example, not an extra mandatory 2026 filter.

## F01-07 - definitive 2026 HTF context and POI before entry

The 2026 primary source explicitly says that even when the entry is taken on 1m, the trader must understand 1H, 4H and 15m trend/context first and join that direction. It does not give a numeric weighting or conflict-precedence formula, nor a continuous 1H/4H replay matched to each illustrated entry.

A further manual inspection of the original 4K Model 3 chart frames confirms the chart-timeframe sequence:

| Video time | Visible chart timeframe | Resolution |
|---|---|---|
| 14:04 | 1m | 3840x2160 |
| 14:12 | 5m | 3840x2160 |
| 14:32 | 5m | 3840x2160 |
| 14:48 | 1m | 3840x2160 |
| 15:01 | 30s | 3840x2160 |
| 15:11 | 1m | 3840x2160 |

The sequence switches 1m -> 5m -> 5m -> 1m -> 30s -> 1m across the 20-Aug-2026 illustration. It helps distinguish the chart views used around the POI and lower-timeframe entry example. It does not supply the missing 1H/4H replay for that same trade, readable numeric POI boundaries, or a deterministic FVG selection rule.

The already reviewed Model 2 example remains source-specific: 5m FVG POI -> price enters the area -> 1m IFVG sell reference, with one unique FVG highlighted on the path to target. This does not establish that all Model 2 entries must use exactly 5m and 1m, or how to rank multiple FVGs in other contexts.

The 20-Aug Model 3 example remains one counter-directional long retracement while the speaker describes the global context as more bearish. It is not a universal countertrend permission or a general Daily Bias override. The separate 19-Aug 1m short chart is not merged with that M3 example.

## Engineering decision and remaining blockers

1. Keep 1H/4H/15m context review manual; no source-supported weighting formula exists.
2. Keep FVG/POI selection manual where several candidate zones exist; no universal FVG/OB/Breaker ranking is established.
3. Do not infer a universal FVG mitigation, invalidation, expiry or IFVG body-close rule from these examples.
4. Preserve 2025 Daily Bias/PDCC and 5m+ FVG checklist evidence as historical/version-scoped; do not add PDCC as a mandatory definitive-2026 filter.
5. Keep Model 3 direction/conflict handling manual; one counter-directional example is insufficient for a general rule.
6. Exact levels, zone boundaries, human-verbatim audio, and source-matched replay of the six formal event cases remain open.

F01-03 and F01-07 remain partial. No trade signal, backtest trade, live order, automatic POI selector or automatic bias flip was created or enabled.
