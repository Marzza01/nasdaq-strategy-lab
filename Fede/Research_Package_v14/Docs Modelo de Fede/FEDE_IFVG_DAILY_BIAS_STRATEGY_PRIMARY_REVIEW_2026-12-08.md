# Fede Esses - IFVG strategy and Daily Bias: primary-source review

Date: 2026-12-08

**Status: ASR_CONTENT_REVIEWED. Historical source; publication date is not present in the recovered playlist manifest. Spanish automatic captions were reviewed; original audio and chart frames were not independently adjudicated. Do not promote this source into the definitive 2026 contract.**

## Source identity

- Title: QUIT your job in 90 days with this STRATEGY
- Video ID: Zpa2xO_reMI
- URL: https://www.youtube.com/watch?v=Zpa2xO_reMI
- Duration: 15:40
- Track: Spanish original automatic captions (es-orig)
- Caption cues: 981
- VTT SHA-256: 6f3d5e311e66b9962d5a0953bd096d49e86a2047f54f7af44b764ea75d7f5421
- Publication date: not supplied in the recovered playlist manifest.

The title contains a promotional income claim; this review does not validate it. The substantive content explains an IFVG strategy with Daily Bias, external/internal liquidity, SMT and alternative execution paths.

## Timestamped findings

| Topic | What the source describes | Time |
|---|---|---|
| Strategy identity | The speaker says the strategy is based on IFVG and begins with Daily Bias and higher-timeframe context. | 00:00:43-00:01:12 |
| NQ / ES relationship | Nasdaq and S&P 500 are described as correlated indices that may diverge when one takes liquidity and the other does not. This is introduced as SMT confluence. | 00:01:33-00:02:00 |
| External liquidity | External liquidity is illustrated by a swing high/low, including a high above the adjacent candles. The speaker uses these levels to anticipate where price may travel. | 00:02:00-00:02:21 |
| Daily candle-close context | The example checks whether price has displaced/closed beyond the previous day's candle close after taking an external level. If it has not, the speaker considers the opposite external liquidity area as a possible draw. This is an example-based bias method, not a fully parameterized algorithm. | 00:02:21-00:03:20 |
| Internal liquidity | FVGs are described as internal liquidity / inefficiency areas. Price may move from external liquidity into an internal FVG and then toward another external level. | 00:03:18-00:04:25 |
| Daily Bias with ES confirmation | In one example, the S&P 500 fails to displace above a relevant prior level while Nasdaq has moved slightly beyond it; the speaker expects a retracement and watches for a liquidity sweep before selling. | 00:06:26-00:07:04 |
| HTF structure and POI | The source uses 1H/4H structure, a Market Structure Shift, and a higher-timeframe POI. Breaker Block and FVG are named as reaction zones. | 00:07:00-00:08:00 |
| SMT definition example | One index takes a low while the other does not. The speaker calls this SMT and treats it as an additional confluence for trading the index that did not take the low. | 00:08:00-00:09:05 |
| Two entry paths | The speaker describes two possible paths: a liquidity sweep that creates an IFVG aligned with Daily Bias, or a Market Structure Shift/BOS followed by price returning to a discount area for the IFVG entry. | 00:09:05-00:10:36 |
| Breaker / IFVG example | A 1H structure shift is followed by a return to the Breaker Block. The IFVG is described as an inverse gap; in the bearish example, a candle closes below the relevant bullish candle. The speaker gives an example entry and targets equal lows. | 00:10:37-00:11:45 |
| Single-FVG path filter | He says there should be one unique FVG between the last swing high and last swing low on the route to the liquidity target. Lower-timeframe liquidity sweeps and 5m/15m OB/FVG context are also discussed. | 00:12:01-00:12:40; 00:13:51-00:14:12 |
| Session examples | The speaker says he often operates NY AM, lunch or PM and also has users applying the model in London; he recommends backtesting the chosen session rather than assuming universal performance. | 00:12:50-00:13:10 |
| Confluence stack | A worked example combines clear Daily Bias, HTF discount, liquidity sweep, Order Block, FVG and SMT. The speaker sometimes enters directly without waiting for a separate MSS/BOS when the other confluences are present. | 00:13:12-00:14:00 |
| Stop and target | The example places the stop below the last swing and targets the first 15m swing high/low. The source does not provide a universal buffer or target hierarchy. | 00:14:12-00:14:27 |
| Selectivity / performance claim | The speaker says the full confluence stack is not present every time and contrasts his own claimed setup frequency/quality. Those self-reported 6/10 or 8/10 statements are not independent performance validation. | 00:14:27-00:15:05 |

## Historical interpretation

1. Daily Bias is framed through external liquidity, previous-day candle-close/displacement context and higher-timeframe structure.
2. Internal liquidity includes FVGs. The model expects price to move between external liquidity pools and internal inefficiencies.
3. NQ/ES SMT is a confluence: one index taking a level while the other does not.
4. Higher-timeframe structure (1H/4H), MSS/BOS and POI (Breaker/FVG/OB) provide context before the IFVG entry.
5. The source presents at least two entry paths: sweep + IFVG, and MSS/BOS + discount retracement + IFVG. A direct entry without a separate MSS/BOS is also shown when the confluence stack is strong.
6. A single clear FVG between the relevant swing boundaries and on the path to the target is a quality filter.
7. The source shows NY AM, lunch, PM and London use; it recommends backtesting the session rather than assuming one universal window.
8. Stop and target examples use the last swing and first 15m swing, respectively, but no universal buffer or target formula is defined.

## Conflicts and unresolved details

- **Daily Bias rule:** the captions refer to the previous-day candle close and external swing liquidity, but do not fully define the candle/session boundary or how to adjudicate conflicting HTF levels.
- **SMT:** the NQ/ES example is qualitative; no exact timing tolerance or swing-matching algorithm is supplied.
- **Entry variants:** sweep + IFVG, MSS/BOS + discount + IFVG, and direct high-confluence entry are distinct routes. Do not force them into one mandatory sequence.
- **Single-FVG filter:** the source states a unique FVG between swing boundaries, but does not define a deterministic timeframe scan or tie-breaker.
- **IFVG close:** the captions describe a close below a bullish candle in one bearish example; this does not resolve every body/wick edge case or the definitive 2026 IFVG contract.
- **Targets/stops:** first 15m swing and last swing are examples, not fixed formulas.
- **Session:** NY AM/lunch/PM and London are shown; the source recommends backtesting, not a universal session rule.

## Version boundary and implementation decision

- Preserve as a historical IFVG/Daily Bias source.
- Compare with the 2025 strategy review and the separate Turtle Soup source; keep overlapping concepts linked but do not double-count them as independent rules.
- Do not promote its Daily Bias candle-close example, SMT, entry variants or session examples into the definitive 2026 contract without the 2026 primary source.
- IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False remains unchanged; unresolved_body_vs_wick remains open.
- Asia remains unresolved and the B-2026 backtest gate remains blocked.
- No signals, backtest trades, live orders or production-code changes were created.
