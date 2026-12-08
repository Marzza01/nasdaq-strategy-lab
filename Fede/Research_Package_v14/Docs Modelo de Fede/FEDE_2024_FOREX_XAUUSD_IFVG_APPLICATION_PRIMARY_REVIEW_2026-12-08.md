# Fede Esses ? Backtesting the IFVG Forex XAU/USD: primary-source review

Date: 2026-12-08

**Status: ASR_CONTENT_REVIEWED; historical application examples on gold. Caption-based review only; no independent chart-frame adjudication or reproducible multi-trade ledger.**

## Source identity

- Title: Backtesting the IFVG Forex XAU/USD
- Video ID: 7cpiJbg00J8
- URL: https://www.youtube.com/watch?v=7cpiJbg00J8
- Playlist position: 11/27
- Duration: 10:54
- Track: Spanish original automatic captions (es-orig)
- Caption cues: 651
- VTT size: 117103 bytes
- VTT SHA-256: 2ce16acc7204aa7409aab0fc7af4b7ef3048707a2ea4c5e2bc1e267558a8db55

## Historical application rules and observations

| Topic | What the source describes | Time |
|---|---|---|
| Market scope | Applies the IFVG model to XAU/USD and says he also trades Forex while taking a funding evaluation. This is an example on gold, not proof across all Forex pairs. | 00:00:05?00:00:30 |
| 15m structure | He emphasizes alignment with 15m market structure; a candle close through the relevant swing is used as a structural break before the lower-timeframe setup. | 00:00:35?00:01:05 |
| News filter | He avoids taking a setup immediately before the scheduled news event and says to wait until the news has passed. | 00:00:58?00:01:12 |
| Liquidity + IFVG | The example takes liquidity from lows, then identifies an inverse FVG in the direction of the higher-timeframe context. | 00:01:12?00:01:32 |
| Target in all-time highs | When price is at all-time highs, he targets a known nearby high / liquidity level rather than inventing an untested distant objective; one example is approximately 1:2.19. | 00:01:24?00:01:52 |
| Forex-specific observation | He says that after a CHoCH, gold may return to an Order Block rather than react immediately from the FVG; equal lows / inducement may form before price reaches the POI. | 00:02:26?00:03:08 |
| Single FVG path | He seeks one clear FVG on the route to the liquidity target; if the lower timeframe has multiple candles/gaps, he moves to 5m to find a cleaner execution view. | 00:02:50?00:03:05; 00:04:38?00:04:56 |
| Confluence stack | The examples combine 15m structure, a 5m close / break, Fibonacci discount, Order Block, equal lows, liquidity sweep and IFVG. He explicitly says not to take every IFVG without combining the context. | 00:03:28?00:03:58 |
| Session flexibility | He shows a London-session example and says the model can appear in different sessions; he personally prefers to start trading after the New York 09:30 open. | 00:04:08?00:05:14; 00:06:50?00:07:25 |
| Stop and target | Stops are placed above the last relevant high or the inversion candle; targets are nearby liquidity. One example is approximately 1:1.74. | 00:04:48?00:05:05 |
| Re-entries | He describes multiple valid re-entry opportunities after liquidity has been swept and price reacts from an Order Block / POI; he warns against FOMO if the first entry is missed. | 00:07:20?00:09:20 |

## Historical interpretation

1. The video adds a Forex / XAUUSD application variant with a strong 15m structure filter.
2. In this gold example, Order Block and inducement may be more relevant than expecting an immediate FVG reaction after CHoCH; this remains a source-specific observation, not a universal Forex rule.
3. The selected execution timeframe is adjusted to obtain one clean FVG; the source does not justify taking multiple competing gaps.
4. Fibonacci discount and SMT / ES-NQ confluence appear in other source examples; this video uses discount and structure as additional context.
5. NY 09:30 is the speaker's preferred start, but the video also demonstrates London. Do not treat NY AM as the only permitted session.
6. Example R multiples vary; no fixed target or statistical win rate is established.
7. The speaker says he would likely already be at break-even in one example but does not provide a reproducible trigger in this clip.

## Version boundary and implementation decision

- Preserve as a historical XAU/USD application of the IFVG framework.
- Do not generalize the gold-specific CHoCH/OB observation to every Forex instrument.
- Do not promote its session, Fibonacci, stop, or break-even examples into the definitive 2026 model without primary-source confirmation.
- No independent performance validation or complete trade ledger is supplied.
- No backtest trades, signals, live orders, or production-code changes were created.
