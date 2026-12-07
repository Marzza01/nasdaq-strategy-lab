# Day 17 ? Stop Loss and Take Profit: focused source audit

**Review date:** 7 December 2026  
**Historical period:** Bootcamp 2025  
**Source:** Fede Esses, Where to Place Your Stop Loss and Take Profit  
**YouTube ID:** nDY8aNVU0mA  
**URL:** https://www.youtube.com/watch?v=nDY8aNVU0mA  
**Published:** 5 March 2025  
**Transcript type:** official YouTube Spanish auto-captions; not human-corrected  
**Indexed cues:** 1,898  
**Duration:** 1,758.96 seconds (29:18.96)  
**VTT:** 01_TRANSCRIPCIONES_VTT/Day_17_Stop_Loss_y_Take_Profit.vtt  
**VTT bytes / SHA-256:** 323,959 / aeb1846e175987c3da74cb76264a4fbb46ac9794b0b778f4a2f05ce52c50c147  
**TXT bytes / SHA-256:** 166,272 / 5e168ba86752af49216830a95543a7ebc16d907f36328e31bd9a5afdeef94aaf

## Scope and evidence standard

This is a focused review of the relevant timestamp windows in the recovered Day17 caption file. It is not a human-verified transcript or a visual review of the chart examples. The VTT contains overlapping/rolling captions and ASR errors; terms such as IFVG are occasionally split or misrecognized. Time anchors locate evidence but do not prove the chart geometry without video review.

Day17 explicitly focuses on where to place stop loss and take profit. It defers detailed risk calculation and contract/position sizing to a later management/risk lesson. Therefore, this audit must not be used as the position-sizing specification for the 2026 strategy.

## Findings from the source

| Topic | Timestamp | What the captions support | Evidence classification |
|---|---:|---|---|
| SL/TP and invalidation | 03:51?04:27 | SL and TP are organized around relevant liquidity. The stop should sit where the setup thesis is invalidated, rather than at an arbitrary distance. | ASR-supported principle; chart confirmation pending |
| Stop placement alternatives | 13:56?15:43 and 21:21?22:00 | The examples compare a stop beyond the last swing high/low, beyond the candle that creates the IFVG, and beyond the FVG zone. In the shown example, placing it beyond the FVG is described as the least effective of the three; the IFVG-creation candle is preferred in that example. | Historical example/preference; not a universal rule |
| Take-profit target | 18:26?18:42 | The target is a nearby, clear liquidity objective. One example uses the first clear 15-minute or 1-hour swing high. | Source-supported preference/example; not a universal timeframe rule |
| Improve R:R without worsening stop-out risk | 20:05?20:24 | When the initial placement produces a poor risk/reward, the target may be adjusted toward another liquidity area, but the adjustment must not increase the chance of being stopped out. | Source-supported trade-off; chart context pending |
| FVG / IFVG context | 21:21?22:00 | The lesson shows a three-minute IFVG example and explains why a stop beyond the broader FVG can be vulnerable if price returns to respect the FVG before continuing. | ASR-supported explanation; visual confirmation pending |
| Break-even definition and example | 22:43?24:18 | Break-even means moving the stop to the entry price. A 1:5 example uses $500 risk and $2,500 target; the speaker says to think in percentages rather than only dollar amounts. | Definition/example; not a prescribed RR or risk percentage |
| When to move to BE | 24:38?26:32 | The speaker prefers BE after a meaningful structure break, not merely because price has moved a fixed multiple. The example cites a bearish structure break, reaction from a 30-minute FVG and repeated respect of intervening FVGs. If price returns to entry, the thesis may have failed or the market may be accumulating/taking liquidity on both sides. | Conditional historical rule; exact visual sequence pending |
| Partial exits | 26:45?27:26 | An illustrative six-contract position closes three at TP1, moves the stop to BE and leaves three toward TP2. The speaker explicitly leaves the decision to take partials to the trader. | Optional example; not a mandatory 50% rule |
| Backtesting stop placement | 27:38?28:42 | The speaker asks students to compare stops beyond the last swing high versus beyond the candle creating the IFVG/structure break, measure how often each is hit before price moves in the intended direction, and decide case by case. | Explicit research instruction; no universal winner |

## Operational interpretation ? historical only

1. **Stop loss:** place it beyond a structural invalidation point. The lesson compares swing extreme, IFVG-creating candle and FVG-zone placements. The chosen reference changes both stop distance and stop-out exposure.
2. **Take profit:** prefer a clear, nearby liquidity target. A 15m/1h swing is an example, not a hard timeframe requirement.
3. **Risk/reward:** improving the displayed ratio by moving TP is not sufficient if doing so makes the target less likely or changes the setup quality. The speaker explicitly warns against increasing stop-out risk while trying to improve R:R.
4. **Break-even:** no fixed 1R/1:1 trigger is established in this lesson. The described trigger is structural progress and completed reactions/inefficiencies along the path.
5. **Partials:** TP1/TP2 and a 3-of-6 contract example are optional money-management choices. Day17 does not specify the contract sizing formula.
6. **Testing:** the source explicitly asks students to backtest the alternative stop references; this is not a validated statistical result.

## What this source does not establish

- No universal stop buffer in ticks/points.
- No universal stop placement formula for every setup.
- No fixed take-profit distance or universal R:R.
- No fixed risk percentage for the 2026 model.
- No contract/lot sizing formula, point/tick value, commission or slippage model.
- No mandatory partial-exit percentage.
- No proof that the historical 2025 preferences remain the definitive 2026 rules.

## Reconciliation with the 2026 strategy

The Day17 findings are tagged HISTORICAL_2025_ONLY. The definitive 2026 risk contract remains governed by the 2026 primary strategy source, including its own 0.5%?0.7% risk-per-trade rule and session constraints. Day17 does not override, amend or validate those 2026 rules.

## Current status

- Official video identity: CONFIRMED.
- Caption availability and file integrity: VERIFIED (VTT/TXT hashes match the 50-lesson index).
- Focused ASR content review: PRELIMINARY_COMPLETE.
- Human audio correction: PENDING.
- Chart/visual adjudication of the three stop zones: PENDING.
- Historical rule specification: PARTIAL.
- 2026 rule promotion: NONE.
- Code changes, backtests and live signals: NONE.

**Next:** compare the cited timestamps against the actual video/chart, then review Day15 percentages and Day19 contract/point-value calculations separately. Do not promote any Day17 example to VERIFIED before that review.
