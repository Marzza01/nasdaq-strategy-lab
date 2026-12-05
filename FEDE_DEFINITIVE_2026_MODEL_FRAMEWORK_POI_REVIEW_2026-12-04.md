# Fede Esses - Definitive 2026 three-model framework and POI review

Date: 2026-12-04

**Status: the 2026 primary video explicitly presents three scenario variables. FVG is the explicit POI example and IFVG is the entry trigger. No ranked hierarchy among FVG, Order Block and Breaker is provided in this video. Do not import older confluences as mandatory 2026 rules.**

## Source identity

- Video: \`Estrategia definitiva 2026\`
- Video ID: \`IzV6U0RjU7k\`
- URL: https://www.youtube.com/watch?v=IzV6U0RjU7k
- Published: 2026-08-27
- Duration: 22:27.84
- Spanish auto-caption cues: 1,426
- Caption SHA-256: \`d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e\`
- Existing visual review: \`FEDE_DEFINITIVE_2026_VISUAL_REVIEW_2026-12-03.md\`

## Three 2026 scenario models

### Model 1 — Opening manipulation
- Wait for the selected session to open.
- Price manipulates/takes liquidity near the open.
- Price reacts from a relevant point of interest; the explicit example is an FVG.
- An IFVG forms and becomes the entry trigger.
- The example expects the first opportunity around 09:30–10:00 ET in the New York AM session.

The source describes this as the first variable. It does not make every 09:30 open or every liquidity sweep a valid trade; the FVG reaction and IFVG entry are part of the sequence.

### Model 2 — Expansion / continuation
- If the opening-manipulation scenario does not provide a valid entry, price may expand in the directional trend.
- Wait for a retracement and continuation rather than forcing a reversal.
- The example uses a relevant FVG and lower-timeframe IFVG.
- The speaker says the first two models should be traded in the direction of trend.
- One unique FVG on the path to the liquidity target is highlighted in the worked example (around 00:17:40).

The example allows an earlier expansion around 08:00–08:15 or a continuation later in the morning. Those are examples, not a universal clock-time trigger.

### Model 3 — Retracement fallback
- Use only after neither the opening-manipulation nor expansion/continuation scenario has produced a valid entry.
- A relevant low is swept, but price fails to close below it; the example then recovers above a relevant high.
- Price reacts at a relevant POI/FVG.
- The FVG is described as a three-candle gap where the first and third candle wicks do not overlap.
- If price invalidates the FVG rather than respecting it, the IFVG is used as the entry trigger.
- Targets are unfilled FVG/POI areas; if general conditions are poor, no trade.

The 4K 15:20/15:25 frames show the 20-Aug-2026 30s M3 example as a long (target 35, stop 58.25 then 41.50, closed P&L +35, visual R:R 0.60 then 0.84). The speaker describes the global context as more bearish, so this is one counter-directional retracement example, not a universal permission. The 15:31 1m short (stop 37, target 94.25, R:R 2.55, P&L -37) is a separate 19-Aug chart and is not the same M3 event.

## Shared framework and trend context

- The video summarizes the strategy around liquidity take, reaction from a point of interest/FVG and IFVG execution.
- It explicitly references trend alignment on 1H, 4H and 15m (13:48–13:55; 16:18–16:25).
- The speaker describes Models 1 and 2 as trend-direction scenarios. Model 3 is the fallback retracement after the first two have not produced an entry.
- The video offers two example operating windows: 08:00–09:30 ET (Asia window in the speaker's slide) and 09:30–11:00 ET (New York AM). These are session choices, not POI priorities.
- The plan slide states 0.5%–0.7% risk per trade, one trade per day, one TP then leave, one SL then leave; if both sessions are traded, one trade per session. These are source-stated 2026 plan parameters, not a universal risk recommendation.

## POI priority — what is and is not established

**Directly supported in this 2026 video:**
- FVG is explicitly identified as a point of interest.
- IFVG is the lower-timeframe entry trigger after price invalidates an FVG rather than respecting it.
- Unfilled FVG/POI areas are used as target references.
- Model 2's worked example highlights one unique FVG on the path to the target.

**Not established by this video:**
- No ranked priority is given between FVG, Order Block and Breaker.
- The caption track does not name Order Block, Breaker, CISD, SMT, BOS or CHoCH.
- The caption track uses the Spanish phrase "punto de interés" but does not use the acronym POI.
- No rule says that an older 2024/2025 Order Block, Breaker, CISD or SMT confluence is mandatory in the 2026 three-model framework.
- The source does not define a universal rule for choosing between multiple FVGs/POIs beyond the one-unique-FVG path example.

This is a source boundary, not proof that Fede never uses those concepts elsewhere. The 2026 video itself does not authorize making them required filters.

## Version comparison

- **2024:** three IFVG entry patterns and A+ confirmations include structure, discount, external liquidity, FVG/OB/Breaker POIs and other confluences.
- **2025:** simplified four-step checklist uses Daily Bias, liquidity sweep, 5m+ FVG reaction and lower-timeframe IFVG; separate continuation/rebalance videos add scenario-specific rules.
- **Definitive 2026:** three opening/continuation/retracement scenarios, with explicit 1H/4H/15m trend context, liquidity take, FVG reaction and IFVG trigger. No OB/Breaker/CISD/SMT/BOS/CHoCH requirement is stated in the reviewed caption track.

Do not equate the 2024 three entry types or 2025 continuation/rebalance models with the 2026 three scenario variables.

## Remaining validation work

1. Manually adjudicate the six independent event candidates against the three 2026 scenarios.
2. Confirm which FVG is the relevant POI when several gaps are present; the one-unique-FVG path example is not yet a complete ranking algorithm.
3. Confirm whether the 2026 FVG inversion still requires body close through the boundary, or whether a different visual rule applies. The 2025 tutorial's body-close rule must remain version-scoped until confirmed for 2026.
4. Determine whether OB/Breaker are intentionally absent from the 2026 framework or simply omitted from this video.
5. Validate Model 3 direction and POI context against additional events; do not generalize direction from a single chart example.
6. The 20-Aug M3 position at 15:20/15:25 shows visual R:R 0.60 then 0.84 while the 15:28 audio says approximately 1:1; preserve the mismatch without a fixed R multiple. The 15:31 2.55 / 37 / 94.25 short is a separate 19-Aug chart and must not be merged with the 20-Aug M3 event. The 19:45 4K chart is another separate 17-Aug example with no legible numeric labels; the 19:49 caption says approximately 1:1.3.
7. Confirm discretionary break-even movement at the first intermediate swing; do not code it as a deterministic stop rule yet.

## Implementation decision

- Preserve the three 2026 scenarios as the current primary model framework.
- Treat FVG as the explicit POI example and IFVG as the entry trigger.
- Do not add OB, Breaker, CISD, SMT, BOS or CHoCH as mandatory 2026 filters without further primary evidence.
- Do not create trades or mark any of the six events adjudicated until each event is matched to the source chart, model, POI, entry, stop and target.

No trade signals, backtest trades or live orders were created.


## 4K visual correction - 2026-12-05

The highest-bitrate 2160p source at 15:31 is a 1m short-position overlay, with stop above and target below. The visual tool shows Stop 37.00, Target 94.25, R:R 2.55 and closed P&L -37.00. The spoken audio at 15:28 says 1:1. Preserve the discrepancy. The chart at 15:31 is dated 19-Aug-2026; the 15:01 30s chart is dated 20-Aug-2026, so do not assume one continuous chart event. The earlier long/counter-directional interpretation is withdrawn.

## Scenario co-occurrence correction (2026-12-05)

The M1 -> M2 -> M3 fallback order should not be read as strict same-day exclusivity. The source says two variables occurred on the same example day (13:20-13:27) and later identifies M3 and M1 in that day (16:04-16:21). If one opportunity is missed, another variable may appear. However, once a variable has been traded, Fede says not to search for another; after TP or SL he leaves the market (18:30-18:45). The plan also says one trade per day, and one per session if both sessions are traded (20:05-20:30).

At 19:29-19:30, M1/M2 are described as ideally in the trend direction. The 20-Aug M3 long on 30s under a more-bearish global context remains one retracement example only. Do not infer a universal countertrend permission or a Daily Bias override. See FEDE_F01_07_SCENARIO_PRECEDENCE_REFINEMENT_2026-12-05.md for the source-span audit.
