# Fede 2026 primary video rule audit - 2026-11-29

## Source and evidence quality

Primary video: https://www.youtube.com/watch?v=IzV6U0RjU7k
Video ID: IzV6U0RjU7k
Channel: Fede Esses
Publication date: 2026-08-27
Caption language: Spanish
Caption type: YouTube automatic speech recognition; not human-verified
Recovered track: 721 caption segments, 1,347.84 seconds
Caption payload SHA-256: ce6135c0d2de128162fd91728a05a168ea5a3cf9dcb8a801cc3dc0318029f3b7

The captions were recovered from the public Spanish caption track on the user's primary laptop. The complete transcript is not retained in the repository; only this source metadata, the video URL and timestamped findings are retained. ASR errors are known (for example IFVG may appear as IFBG). Reopen the linked video at each timestamp before treating a discretionary detail as final.

## Timestamped findings

| Video time | Finding | Implementation implication |
|---|---|---|
| 00:56-02:07 | Strategy results depend on psychology, risk management and adherence to the trading plan; the creator explicitly warns it is not a magic strategy. | Keep execution discipline and risk limits separate from signal logic; never infer profitability from the creator's claims. |
| 07:32-08:45 | Two preferred New York-time windows: Asia 08:00-09:30 and NY AM 09:30-11:00. Prepare 15 minutes before and close charts at the end of the selected window. | Confirms the two windows already used by the 2026 candidate engine. |
| 09:56-10:13 | The compact strategy summary is liquidity sweep/manipulation, IFVG and a clear target. | Keep these as shared evidence requirements; none alone is a complete signal. |
| 10:19-11:40 | Model 1 looks for opening manipulation, POI reaction and IFVG, usually early in the window. Model 2 follows opening expansion with a pullback to POI and continuation IFVG if no early Model 1 entry appears. | Preserve sequential priority; the suggested times are examples, not rigid cutoffs. |
| 11:42-13:08 | Model 3 is considered only after no valid Model 1 or Model 2 entry. It waits for a meaningful pullback. The creator says to stand aside when the day's general conditions are poor. | Keep Model 3 manual-review-only until its mechanics are verified. Keep an explicit no-trade decision. |
| 13:29-13:53 | Analysis starts on higher timeframes and descends to the execution timeframe; the example mentions 1H, 4H and 15m context for a 1m trade. | Daily Bias/HTF evidence must be recorded before a lower-timeframe candidate can pass. The video does not supply a complete mechanical Daily Bias formula. |
| 14:02-14:26 | In the illustrated sweep, price reaches beyond a prior low but fails to close below it, then returns above the level. | Supports a wick-through / failed-displacement interpretation in this example. Confirm exact swing selection from the video chart; do not generalize the single example into an automatic detector. |
| 14:30-14:58 | A three-candle FVG is a gap between the first and third candles; an IFVG is an FVG that price invalidates instead of respecting. | Consistent with the separate IFVG component. The body-close rule is more explicitly documented in Day 28 and remains required. |
| 15:01-15:40 | The Model 3 example points toward an unfilled POI/FVG; the described case uses liquidity, POI reaction and IFVG. | Target selection and Model 3 direction need chart-level confirmation; do not hardcode a universal countertrend or trend rule from captions alone. |
| 16:22-16:35 | Model 1 example: opening manipulation of a high, IFVG and a short toward the target. | Supports the Model 1 sequence; still requires visual confirmation of the example. |
| 17:21-17:45 | Model 2 example: price enters a 5m FVG POI, then a 1m IFVG appears for entry; one clear FVG remains on the path. | Confirms that POI and entry IFVG can be on different timeframes; do not require them to match. |
| 17:52-18:23 | In the example, the stop is moved to a protective zone after price reaches the first intermediate low/high that is not the final target. | Break-even management is conditional ("often"), not a universal mechanical trigger. Keep it manual until chart examples define it. |
| 18:32-18:56 | Once one model produces a trade, the trader leaves after TP or SL rather than searching for another model in the same session. | Enforce one trade per selected session regardless of win/loss; no same-window re-entry. |
| 19:20-19:54 | The creator says Models 1 and 2 should ideally align with trend; the example mentions a single FVG on the path and entry after the IFVG candle closes. | Direction alignment is a conservative gate for Models 1/2. "Ideally" is not an absolute universal statement. Do not extend it to Model 3 without visual evidence. |
| 20:05-20:30 | Risk 0.5%-0.7% per trade; one trade per day/session; if both windows are traded, one per session. One TP or one SL ends that session. | Confirms the risk band and one-trade-per-window control. |

## Reconciliation with the candidate engine

### Confirmed and retained
- Asia and NY AM windows.
- Sequential priority: manipulation, then continuation, then pullback.
- Shared liquidity/IFVG/clear-target evidence.
- Explicit no-trade when day conditions are poor.
- Top-down context must precede lower-timeframe execution.
- Risk 0.5%-0.7% and one trade per session.
- Once TP or SL ends the session, do not take another model in that window.

### Corrected interpretation: directional alignment
The transcript describes Models 1 and 2 as ideally being in the direction of the trend. It does not state that Model 3 must obey the same directional rule. The candidate engine now:
- Keeps the conservative Daily Bias alignment gate for Models 1 and 2.
- Does not automatically reject a counter-direction Model 3 solely for that mismatch.
- Returns Model 3 as manual-review-required and keeps it blocked from backtesting because its source mechanics remain underdefined.

This is a cautious interpretation of the primary caption evidence, not a claim that Fede authorizes countertrend Model 3 trades.

### Still not mechanically specified
- Exact swing selection for the liquidity sweep.
- Full Daily Bias formula and HTF weighting.
- The exact POI/sweep sequence and visual acceptance criteria for all three models.
- The universal break-even trigger; the video gives an example, not a complete algorithm.
- The exact Model 3 entry sequence and its directional relationship to HTF bias.
- Whether any example's 1:1 or 1:1.3 reward/risk is a case-specific result; no fixed R multiple is inferred.

## Engineering decisions

1. No automatic labels were generated from captions.
2. The seven visual-review cases remain unadjudicated.
3. Model 3 remains manual-review-only.
4. No 1:1 or 1:1.3 fixed target was introduced.
5. Break-even remains an explicit manual field, not a simulated stop-management rule.
6. The one-trade-per-session rule is enforced independently of whether the first trade wins or loses.
7. Creator payout/performance statements are not treated as audited trading results.

## Next validation

1. Review the video chart at the timestamped examples, especially 14:02-15:40 (sweep and Model 3) and 19:20-19:54 (direction alignment).
2. Compare the seven priority SVGs against the source examples without pre-filling labels.
3. Resolve the Model 3 mechanics from the visual source or additional official examples.
4. Only then convert adjudicated cases into a historical B-2026 replay. Keep the 132-session development sample and April sample out of any claimed untouched holdout.
