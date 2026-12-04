# Fede Esses - Protected High / Protected Low primary-source review

Date: 2026-12-04

**Status: historical examples confirm a Protected High context in Day 26 and a Protected Low sequence in the 2025 four-step checklist. They are not proven to be symmetric rules. Exact swing selection, invalidation and expiry remain open.**

## Primary sources

### Bootcamp Day 26 — SMT
- Video ID: \`l568b_-taTY\`
- URL: https://www.youtube.com/watch?v=l568b_-taTY
- Duration: 19:07.12
- Track: Spanish YouTube auto-captions (\`es\`)
- Caption cues: 1,152
- VTT SHA-256: \`0d1b233d56cb7f032dd11e59176f2f4f28d9ca9fec425649129f576814e545cb\`

### 2025 four-step checklist
- Title: The Checklist That Will Make Me Rich
- Video ID: \`1lyqcNHUeo8\`
- URL: https://www.youtube.com/watch?v=1lyqcNHUeo8
- Upload date: 2025-07-12
- Duration: 23:43
- Track: \`es-orig\`
- VTT cue timestamps: 1,414
- VTT SHA-256: \`0fcf02f451be7cd2355daedc99e997bd0c51dcad73082025cfeedb9ecab2dee9\`

### Related SMT definition
- 2024 explainer: \`99% of Traders Don't Know This - SMT\`, video ID \`4_45yosNbh0\`, 2024-02-03, 6:12, 333 caption cues.
- Full source review: \`FEDE_SMT_PRIMARY_REVIEW_2026-12-04.md\`.

## Protected High — Day 26 example

Fede describes a high becoming protected when the following confluences align:
1. SMT is in favor of the higher-timeframe trend.
2. A structure break occurs to the downside.
3. Price reacts from an FVG / relevant POI.
4. The POI reaction is on a medium timeframe and aligned with the higher-timeframe direction, while SMT appears on a lower timeframe.

In the example, Fede says this high is protected and places the stop above it (00:15:31–00:16:38).

This is a specific bearish Protected High example. It does not establish a universal rule that every swing high becomes protected after SMT, nor does it define the exact swing-selection algorithm or how long the protection remains valid.

## Protected Low — 2025 checklist example

The 2025 checklist gives a direct positive and negative example:

- **Positive (00:15:00–00:16:00):** price sweeps a low, reacts from a 5m FVG, and forms a lower-timeframe IFVG. Fede says that low becomes protected.
- **Negative (00:21:00–00:22:00):** a different low is not protected because there was no prior liquidity take; Fede questions entering a buy without the sweep.

The source therefore supports this historical Protected Low condition:
- relevant sell-side liquidity is swept;
- price reacts from a 5m-or-higher FVG;
- a lower-timeframe IFVG forms;
- the swept low is then treated as protected in that example.

This is not a complete Protected Low lifecycle or a confirmed symmetric counterpart to the Day 26 Protected High.

## SMT and the failed-BOS distinction

- Day 26's Protected High example uses SMT as a confluence with higher-timeframe direction, a downside structure break and FVG reaction.
- The separate 2024 SMT explainer defines SMT as divergence between correlated instruments when one takes a relevant swing/liquidity level and the other does not take its counterpart; both instruments do not need to sweep. It treats SMT as confluence, not a standalone entry.
- The 2025 simplified checklist does not include SMT among its four mandatory steps. Fede says he removed several older concepts, including SMT and CISD, to reduce overcomplication.
- Day 26 also mentions a "failed BOS / protected high" method from another mentor and explicitly says he does not use that method. Do not attribute that rule to Fede.

Therefore SMT may help define a Protected High in the Day 26 example, but it is not a universal requirement for every protected swing or every 2025 checklist trade.

## What is not established

1. A symmetric Protected High rule derived by simply reversing the 2025 Protected Low sequence.
2. A symmetric Protected Low rule derived by simply reversing the Day 26 SMT-based Protected High.
3. Deterministic swing selection and the minimum timeframe/structure required.
4. Whether SMT is mandatory, optional or version-specific for Protected High/Low.
5. Exact invalidation: what price action removes protection.
6. Expiry: whether protection ends at a later liquidity sweep, structure break, POI failure or session/day boundary.
7. Whether the 2024/2025 examples remain part of the definitive 2026 method.

## Implementation decision

- Preserve the Day 26 Protected High and 2025 Protected Low as separate, versioned primary-source examples.
- Do not infer symmetry or turn the two examples into a single formula.
- Keep protected-swing automation disabled until the six historical events are manually adjudicated and the definitive 2026 rule is confirmed.
- Do not use the separate mentor's failed-BOS rule as Fede's method.

No trade signals, backtest trades or live orders were created.


## SMT expiry is defined separately from protected-swing expiry

The Day 26 captions add an explicit SMT lifecycle statement at **00:17:15.470-00:18:04.110**:

- Fede says SMT is not kept active indefinitely.
- It remains relevant until the intended movement/objective being sought is reached.
- After that movement, the SMT is no longer kept marked as active; the former SMT level becomes liquidity that may be taken later.
- He also advises looking for SMT in favor of higher-timeframe direction, with lower-timeframe execution context.

This resolves the historical **SMT-confluence expiry condition**: the intended objective is reached. It does **not** resolve the invalidation or expiry of the Protected High/Protected Low swing itself. Those are separate lifecycle questions and remain open.

The Day 26 Protected High condition remains its own historical example (SMT aligned with HTF trend + downside structure break + medium-timeframe FVG/POI reaction; stop above the high). The 2025 Protected Low condition remains a separate versioned example (liquidity sweep + 5m FVG reaction + lower-timeframe IFVG). Do not reverse one example to manufacture the opposite rule.
