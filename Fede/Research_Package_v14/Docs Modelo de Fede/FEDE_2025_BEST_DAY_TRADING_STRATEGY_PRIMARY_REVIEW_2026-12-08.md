# Fede Esses - The Best Day Trading Strategy in 2025: primary-source review

Date: 2026-12-08

**Status: ASR_CONTENT_REVIEWED. Historical 2025 source only. The recovered Spanish automatic captions were reviewed; original audio and chart frames were not independently adjudicated. Do not promote this source into the definitive 2026 model.**

## Source identity

- Title: The Best Day Trading Strategy in 2025
- Video ID: tbkXsppmGcU
- URL: https://www.youtube.com/watch-v=tbkXsppmGcU
- Duration: 15:36
- Track: Spanish original automatic captions (es-orig)
- Caption cues: 921
- VTT SHA-256: 923c89826d7fcf6fb9175464897e21dc54e4c0078266a375a10b70e14b2ac30e

The video introduces a five-step strategy and says some concepts changed from the 2024 version. The recovered captions expose the core sequence, but not every one of the five steps as a formal checklist. Timestamped findings are provisional because the track is automatic ASR.

## Timestamped findings

| Topic | What the source describes | Time |
|---|---|---|
| Daily bias | Start with daily trend and market structure. A bullish trend is described through higher highs and higher lows; a bearish trend through lower lows and lower highs. If the daily/4H view is unclear, refine through 4H and 1H. | 00:01:32-00:03:28 |
| Liquidity map | Mark meaningful prior highs/lows as liquidity areas because resting stop orders may cluster around them. The speaker checks where price comes from and where it may travel. | 00:03:30-00:04:58 |
| Sweep and structural evidence | In the bullish example, price takes a low but does not achieve continued downside displacement; a subsequent higher high / close above a 15m candle high is treated as evidence of rejection and bullish intent. | 00:05:00-00:05:23; 00:05:30-00:05:59 |
| Session example | The example refers to the New York 09:30-11:00 window and uses the 08:00/09:00 candles, including an 08:00 15m candle that sweeps a low and closes above a prior 15m high. Later the speaker says the model can occur in London, Asia or other sessions; do not treat 09:30-11:00 as a universal gate from this clip. | 00:05:24-00:05:59; 00:13:14-00:13:22 |
| POI and continuation | After establishing direction, wait for a reaction at a point of interest and seek a continuation model using IFVG. | 00:06:00-00:06:45 |
| FVG context | The FVG is described as an imbalance/gap between candles and as one possible POI among several (the speaker also names order blocks and breaker blocks without defining their rules in this clip). | 00:06:43-00:07:19 |
| Single-FVG path filter | The speaker prefers one clear FVG on the path toward the liquidity target. Multiple competing FVGs are a reason to reject the setup or move to another execution timeframe. | 00:07:21-00:08:20; 00:10:50-00:11:08 |
| Continuation-only filter | He says the strategy needs a continuation model and rejects taking a mere retracement as the model entry. One example is explicitly skipped because it did not meet his exact entry model. | 00:08:35-00:08:56 |
| IFVG trigger | The captions describe an IFVG when a candle closes beyond the relevant FVG; the bullish example uses a close above the gap after a liquidity event. The clip does not formally specify all body-versus-wick edge cases. | 00:08:56-00:09:48 |
| Stop placement update | He contrasts an earlier stop below the last swing low with the 2025 update of placing the stop below the candle that created the IFVG, which he says can improve risk/reward. | 00:10:11-00:10:27 |
| Timeframe selection | If 1m and 2m show two FVGs, he moves to 3m where one remains. This is a source-specific example of selecting the cleaner single-gap view, not a complete deterministic timeframe algorithm. | 00:11:28-00:12:01 |
| Target and R:R | One example targets the first relevant swing high and reports 1:2.59. This is an example, not a fixed R:R target. The speaker also evaluates obstacles on the route to the target. | 00:07:48-00:08:20; 00:12:05-00:12:13 |
| Alternative FVG reaction | In another example, if the IFVG entry does not offer good R:R, he considers a direct reaction to the FVG or waiting for an FVG retracement; the stop is described below the candle that created the FVG. Preserve this as an alternative entry variant, not the same trigger as the IFVG close. | 00:12:31-00:13:56 |
| Validation discipline | He recommends journaling and backtesting the model and identifies the continuation setup (liquidity sweep + IFVG) as the central idea. | 00:14:11-00:14:41 |

## Historical interpretation

1. The model is top-down: daily bias, then 4H/1H structure and liquidity, followed by a POI reaction and a lower-timeframe continuation entry.
2. Liquidity sweep alone is not presented as sufficient. The example combines the sweep with structural follow-through / displacement evidence.
3. A single clean FVG on the route to the target is a major quality filter. If lower timeframes show multiple gaps, the speaker changes timeframe or abstains.
4. The IFVG close-beyond-gap example is historical 2025 evidence. Automatic captions and absent chart adjudication do not establish a universal body-versus-wick definition.
5. The 2025 stop preference below the IFVG-creating candle differs from other historical examples that use the last swing. Keep the stop variants version- and setup-scoped.
6. The source contains both an IFVG continuation entry and an alternative FVG-reaction / retracement discussion. They must not be silently collapsed into one trigger.
7. No fixed risk percentage, position-sizing formula, daily trade cap, break-even trigger, partial-exit schedule, or universal R:R is established in this clip.
8. The speaker's performance language and individual R:R example are not an independently validated trading record.

## Conflicts and unresolved details

- **Session:** NY 09:30-11:00 is used in the worked example, while the speaker later says the model can occur in London, Asia and other sessions. No universal session restriction is established here.
- **Stop:** 2025 stop below the IFVG-creating candle versus other historical swing-based stops. Preserve as separate variants.
- **Entry:** IFVG close trigger versus direct FVG reaction / FVG retracement when R:R is poor. These are different paths and need separate testing.
- **FVG selection:** one-gap path filter is clear, but no deterministic tie-breaker or timeframe-scanning algorithm is specified.
- **IFVG definition:** the captions mention a candle close beyond the gap but do not resolve all body/wick semantics; the source is not the definitive 2026 audio/visual source.

## Version boundary and implementation decision

- Preserve as a historical 2025 strategy review.
- Do not promote the session, stop, entry, or timeframe variants into the definitive 2026 contract.
- IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False remains unchanged; unresolved_body_vs_wick remains open.
- Asia remains unresolved and the B-2026 backtest gate remains blocked.
- No signals, backtest trades, live orders, or production-code changes were created.
