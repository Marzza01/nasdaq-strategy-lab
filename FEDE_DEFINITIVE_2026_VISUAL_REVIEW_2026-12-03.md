# Fede ? definitive 2026 strategy: visual review of primary video

Date: 2026-12-03

## Source
- Video: https://www.youtube.com/watch?v=IzV6U0RjU7k (published 2026-08-27; 22:27.84).
- Spanish auto-caption cues: 1426; caption SHA-256: `d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e`.
- Primary video: highest-bitrate 2160p/4K VP9 stream (format 625, approx. 18.6 Mbps); 1080p format 137 retained as secondary. 32 4K frame extracts are hashed in the 2026-12-05 manifest.
- Original audio: separate M4A asset acquired and transcribed in Descript Spanish ASR; transcript is not human-verified.
- Extracted frames are retained in the local temporary source cache; each frame path/hash is recorded in `reports/fede_definitive_2026_visual_review_2026-12-03.json`.

## Visual confirmations
- **09:56 ? Model 2:** slide labels the continuation model and shows the FVG/IFVG lower-timeframe workflow.
- **13:28-15:39 ? Model 3:** 4K review confirms the sweep/POI/FVG/IFVG sequence. The 15:31 1m position tool is a short (stop above, target below) in a more-bearish global context; the earlier 1080p interpretation as a long is withdrawn.
- **19:45-19:49 ? separate risk/reward example:** 1m chart dated 17-Aug-2026 shows a position box, but numeric labels are not legible in the 4K frame; the 19:49 caption says approximately 1:1.3. Do not attribute the 15:31 values to this chart.
- **20:31 ? plan slide:** 0.5%-0.7% risk per trade; one trade/day; one TP then leave; one SL then leave; if both sessions are traded, one trade per session.

## Refined Model 3 definition
1. Use it as the fallback retracement only after neither opening manipulation nor expansion/continuation has produced a valid entry.
2. A relevant low is taken, but price fails to close below it; the example then closes back above a relevant high.
3. Price reacts at a relevant POI/FVG. FVG is described as a three-candle gap where the first and third candle wicks do not overlap.
4. When price invalidates the FVG rather than respecting it, the IFVG is used as the entry trigger.
5. Target unfilled FVG/POI areas. If general conditions are poor, no trade.

## Management and source discrepancy
- In the continuation example, the speaker describes moving the stop to break-even at the first intermediate swing that is not the final target. The exact adjustment rule is not mechanical enough to code yet.
- At 15:28 the audio says 1:1, while the 15:31 4K tool shows R:R 2.55 and closed P&L -37.00. Separately, 19:49 says approximately 1:1.3, while the 19:45 4K frame has no legible numeric labels. Keep these as separate discrepancies; do not transfer the 15:31 numbers to 19:45.
- Once one variable produces a trade, he says to leave after TP or SL rather than continue searching for another variable in that session.

## Still pending
- Full six-event manual chart adjudication.
- Exact Model 3 swing/POI boundaries across the independent event sample.
- Original audio verification for the R:R discrepancy and precise break-even adjustment.
- No backtest, signal, order or profitability conclusion was created.

## 4K correction and additional evidence ? 2026-12-05

The definitive 2026 source is available at 3840x2160. The 15:31 1m chart displays a short-position tool with Stop 37.00, Target 94.25, R:R 2.55 and closed P&L -37.00; the audio at 15:28 says 1:1. The 15:01 30s chart is dated 20-Aug-2026, the 15:31 chart 19-Aug-2026, and the 19:45 1m chart 17-Aug-2026. These are separate chart examples, not one continuous event. The 19:45 numeric labels are not legible at 4K; its nearby 19:49 caption says approximately 1:1.3.


## IFVG invalidation source boundary — 2026-12-05

The Descript Spanish ASR transcript and the retained Spanish automatic captions support the wording that an FVG on the path is invalidated rather than respected and then used as the IFVG entry trigger. The reviewed definitive-2026 passage does not specify whether invalidation requires a body close beyond the boundary or whether a wick-only crossing is sufficient. The strict body-close rule is explicit in the historical Bootcamp Day 28 / 2025 material, not explicitly defined in the reviewed definitive-2026 passage. The existing detector is therefore a historical component and an engineering proxy in B-2026, not a confirmed 2026 rule. See FEDE_B2026_IFVG_WICK_BODY_SENSITIVITY_2026-12-05.md. No detector behavior or trade eligibility was changed.
