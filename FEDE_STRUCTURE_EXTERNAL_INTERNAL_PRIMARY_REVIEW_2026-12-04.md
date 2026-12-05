# Fede Esses - External/Internal Structure and Liquidity primary-source review

Date: 2026-12-04

**Status: historical structure hierarchy is partially confirmed. Exact swing selection and the definitive 2026 BOS/CHoCH rules remain open.**

## Primary sources

### Bootcamp Day 47 — Top-down análisis
- Video ID: \`IBQs-wdBQ6g\`
- URL: https://www.youtube.com/watch?v=IBQs-wdBQ6g
- Duration: 28:48.40
- Track: Spanish YouTube auto-captions (\`es\`)
- Caption cues: 1,630
- VTT SHA-256: \`e829a4616883551353ffffda780f61f56008273b049f43e46c09bdef59a5f7a7\`

### 2024 A+ confirmations source
- Video ID: \`bCt1oslhvY4\`
- Track: \`es-orig\`
- Cue timestamps: 391
- VTT SHA-256: \`a88100ae6bfe4f58fa4ace24d53f75340aad1370bb53a935de4c2134e7e26af1\`
- Full review: \`FEDE_2024_IFVG_ENTRY_TYPES_AND_A_PLUS_CONFIRMATIONS_PRIMARY_REVIEW_2026-12-04.md\`

## Visual evidence cross-check

The primary Day47 video now has 18 timestamped, SHA-256-indexed frames in reports/fede_day47_topdown_visual_evidence_2026-12-05/manifest.json. Four additional frames were extracted from the original 1080p source at 02:02, 09:21, 19:31 and 22:16. They show, respectively, the 4H chart/checklist, the 1H/4H comparison, the later 4H/1H context and the Daily chart context. The captions are automatic and are not a human-verified transcript. The spoken/caption interpretation supplies the named causal swing and external-liquidity labels; the screenshots do not make every spoken level label independently legible.

## What Day 47 confirms

### Top-down structure hierarchy
- Fede starts with Daily structure and bias, then checks 4H, 1H and 15m context (00:01:18–00:02:22; 00:09:21–00:10:35; 00:19:14–00:20:07).
- In the example, Daily and 4H remain bearish. A lower-timeframe break in the opposite direction is described as internal and does not, by itself, overturn the higher-timeframe trend (00:02:00–00:02:18; 00:25:50–00:26:10).
- Fede watches the swing high that caused the relevant lower low. If that causal high is broken, the structure interpretation changes; the same example distinguishes a 1H break from a 4H trend that may still remain bearish (00:09:21–00:09:35; 00:23:02–00:23:21).

### External vs internal liquidity
- The video explicitly distinguishes an internal low from a more important external-liquidity low (00:03:06–00:03:18).
- A small internal liquidity take without reaction from a POI and without alignment to trend is rejected as insufficient reason to take the opposite-side trade (00:03:20–00:03:37).
- The daily swing low is treated as external liquidity and a meaningful objective; smaller internal swings are less important when a major external pool is nearby. In another top-down example, the previous-day high is called a very relevant 4H swing high / external-liquidity area; a 15m structure break and POI retest are considered while aiming toward the more relevant external low (00:19:21-00:20:07). (00:19:21–00:20:07; 00:21:22–00:21:42; 00:22:14–00:22:32).
- The source's repeated decision rule is to combine a relevant liquidity take with a reaction from a point of interest, then use lower timeframes for execution (00:03:20–00:03:37; 00:10:11–00:10:35; 00:28:15–00:28:25).

### Internal confirmation and execution
- Lower-timeframe confirmation may be a liquidity take, structure break, IFVG, CISD or POI retest; these are alternatives, not all mandatory simultaneously (00:07:52–00:08:07).
- In a later example Fede says the lower-timeframe IFVG, CISD, FVG reaction, SMT or structure break are additional confirmations, not individual mandatory requirements (00:11:18–00:12:07).
- A 15m structure break and retest to a POI can be used to continue toward the higher-timeframe external liquidity objective (00:19:52–00:20:07).

## 2024 A+ source — swing example

The April 2024 A+ video describes:
- An external swing low as a low below the adjacent candles.
- An external swing high as a high above the adjacent candles.
- Daily/4H/1H structure with 15m context.
- Liquidity take and BOS/CHoCH can occur in either order.

This is a simple adjacent-candle swing example, not proof that the definitive 2026 system uses a fixed three-candle pivot for every timeframe or instrument. See the dedicated A+ review for timestamps and version boundaries.

## Bounded implementation of the historical 2024 adjacent-candle example

The existing causal swing inventory with pivot width 1 is mathematically equivalent to the historical 2024 example only at the candidate level: a high must be strictly above the immediately adjacent candle highs, or a low strictly below the immediately adjacent candle lows. The candidate becomes available only when the right adjacent candle has fully closed. New regression tests enforce strict inequality, tie rejection and causal availability.

This is a versioned 2024 historical candidate rule, not a confirmed universal selector for the definitive 2026 methodology. It does not classify a swing as external/protected, select the causal swing, define BOS/CHoCH qualification, or generate a trade signal. Width 2 remains an unconfirmed sensitivity setting.

## Working interpretation — not yet a detector rule

The source-supported hierarchy is:
1. Establish Daily/4H directional structure.
2. Identify the 1H/15m structure and the swing that caused the relevant higher/lower low.
3. Separate major external liquidity from smaller internal liquidity.
4. Prefer a relevant sweep combined with a POI reaction and trend alignment.
5. Use lower-timeframe structure/IFVG/CISD/FVG/SMT as contextual confirmations and execution tools.

This is a synthesis of historical examples, not a rigid ordered checklist. Day 47 itself shows different orders and explicitly treats several lower-timeframe confirmations as optional alternatives.

## Unresolved for the definitive 2026 model

1. Deterministic swing selection: pivot length, timeframe-specific rules, equal highs/lows and handling of overlapping swings.
2. Exact external/internal boundary and whether it is defined by timeframe, dealing range, causal swing or liquidity hierarchy.
3. Whether a BOS/CHoCH requires body close, wick break or another confirmation on each timeframe.
4. When an internal break is allowed to promote into an external structure shift.
5. Exact event ordering between sweep, structure break and POI reaction.
6. Whether the adjacent-candle swing example from 2024 remains part of the definitive 2026 rules.

## Implementation decision

- Keep external/internal structure and liquidity selection manual.
- Preserve Daily/4H/1H/15m hierarchy as historical source evidence, not an unconditional 2026 rule.
- Do not hard-code a universal three-candle swing detector or promote every internal break to external structure.
- Keep automated structure and liquidity detectors gated until six-event chart adjudication and definitive-2026 source confirmation.

No trade signals, backtest trades or live orders were created.
