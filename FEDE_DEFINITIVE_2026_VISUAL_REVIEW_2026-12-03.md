# Fede ? definitive 2026 strategy: visual review of primary video

Date: 2026-12-03

## Source
- Video: https://www.youtube.com/watch?v=IzV6U0RjU7k (published 2026-08-27; 22:27.84).
- Spanish auto-caption cues: 1426; caption SHA-256: `d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e`.
- Local video: 1080p video-only stream; SHA-256: `b3abc7416f27123e24a1b1023e8521d10fc3d032e4105badee6d306dd6880465`.
- Extracted frames are retained in the local temporary source cache; each frame path/hash is recorded in `reports/fede_definitive_2026_visual_review_2026-12-03.json`.

## Visual confirmations
- **09:56 ? Model 2:** slide labels the continuation model and shows the FVG/IFVG lower-timeframe workflow.
- **14:04?15:39 ? Model 3:** chart sequence is consistent with a low sweep that fails to close below, POI/FVG reaction and IFVG. The example is a long retracement while the speaker describes the broader context as more bearish; this confirms one counter-direction example, not a universal countertrend rule.
- **19:45 ? risk/reward example:** 1m NQ chart measurement displays stop 37 points (0.125%), target 94.25 points (0.318%) and 2.55R. These are example values only.
- **20:11 ? plan slide:** 0.5%-0.7% risk per trade; one trade/day; one TP then leave; one SL then leave; if both sessions are traded, one trade per session.

## Refined Model 3 definition
1. Use it as the fallback retracement only after neither opening manipulation nor expansion/continuation has produced a valid entry.
2. A relevant low is taken, but price fails to close below it; the example then closes back above a relevant high.
3. Price reacts at a relevant POI/FVG. FVG is described as a three-candle gap where the first and third candle wicks do not overlap.
4. When price invalidates the FVG rather than respecting it, the IFVG is used as the entry trigger.
5. Target unfilled FVG/POI areas. If general conditions are poor, no trade.

## Management and source discrepancy
- In the continuation example, the speaker describes moving the stop to break-even at the first intermediate swing that is not the final target. The exact adjustment rule is not mechanical enough to code yet.
- The auto-caption around 19:49 appears to say approximately 1:1.3, while the 19:45 chart measurement reads 2.55R. This conflict remains unresolved; do not hardcode either as a general R:R.
- Once one variable produces a trade, he says to leave after TP or SL rather than continue searching for another variable in that session.

## Still pending
- Full six-event manual chart adjudication.
- Exact Model 3 swing/POI boundaries across the independent event sample.
- Original audio verification for the R:R discrepancy and precise break-even adjustment.
- No backtest, signal, order or profitability conclusion was created.
