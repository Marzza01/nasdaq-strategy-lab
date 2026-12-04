# Fabio ? Deep Trades Reversal: primary vendor-stream caption review

Date: 2026-12-03

## Source and transcript provenance
- Video: https://www.youtube.com/watch?v=Ft0UiVoCXwc
- Title: *This Indicator Puts Deep Trades on St*roids*; DeepCharts; streamed 2026-11-25; caption duration 41:06.
- Caption track: Spanish auto-translation from an English (`en-US`) source; not manually corrected.
- Cue count: 2083; bytes: 358786; SHA-256: `10e1ad98df63d861762d8d464f178202a70721e8f97b13edb2c0fe2ec7206a05`.

## Source-grounded model structure
1. **Bias:** options flow (CBOE), main GEX level and Dynamic Wall pressure.
2. **Level:** automatically filtered decision level / area.
3. **Confirmation:** Deep Trades Reversal granular-orderflow confirmation read with Linear Regression.

Fabio distinguishes a trigger from a complete model: bias, position management and trigger are separate. DTR is the timing/confirmation layer, not an autonomous strategy.

### 00:00:53-00:01:10
Fabio introduces Deep Trades Reversal as an advanced version of Deep Trades and the second study in that family.

### 00:02:22-00:03:48
Options flow adds a directional-bias layer. He distinguishes a trigger from a complete model: bias, position management and trigger are separate; the trigger is only the final confirmation.

### 00:03:33-00:04:47
CBOE supplies the options-flow context. He first identifies the main GEX level (example 6,990 on SPX), then uses Dynamic Wall as a pressure filter for which side dominates the auction.

### 00:04:50-00:05:39
In this example he describes negative GEX as amplifying the move and discusses a possible extension toward the session positive-GEX maximum. This is his contextual interpretation, not a universal rule.

### 00:05:41-00:07:43
He combines day bias with the GEX level and put wall. After a threshold/put-wall break he watches the response, expects a possible retest of a decision level, and looks for downside aggression on the retest before continuation.

### 00:09:00-00:09:26
For the NQ example he uses an 80 Range chart and recommends transparent candles with a grey subgraph for a cleaner view.

### 00:09:34-00:10:21
He combines overnight selling pressure and Dynamic Wall with Linear Regression; he says he usually selects length 50 in this demonstration. This is not the vendor default or a universal parameter.

### 00:10:21-00:11:45
When Deep Trades reverses and Linear Regression changes, he prefers directional setups over balanced ones. Levels are already filtered; hiding the display area avoids hundreds of unfiltered levels cluttering the chart.

### 00:12:06-00:12:49
Three-step sequence: (1) options-flow bias, (2) automatically filtered level, (3) Deep Trades confirmation. The strongest example also aligns with CBOE pressure and Linear Regression.

### 00:13:07-00:13:27
When bias, options-pressure expansion, level and regression align, he favors a higher R:R opportunity. For mean reversion with less expansion, he describes lower R:R expectations.

### 00:14:04-00:15:22
He rejects setups opposing options bias or the broader auction even if a local signal appears; he warns against trying to catch the exact turn inside a strong directional auction.

### 00:16:45-00:18:03
This is not an entry method by itself; it helps distinguish drift from pullback. When price repeatedly touches the put wall inside narrow compression, he waits and warns against trading every absorption without regime/location context.

### 00:18:15-00:19:39
He rejects a local setup when day options bias and Linear Regression oppose it, explaining that a nominal 1:1 is unattractive when fighting dominant pressure.

### 00:21:16-00:22:55
He describes buyer-level plus aggression confirmation, but rejects it when regression/options pressure conflict. His London example lacks the options-pressure layer; do not assume the CBOE bias is equally informative in every session.

### 00:23:04-00:25:06
Prior-session example: bullish options bias and bullish regression; one illustrative long uses the confirmation-candle low as stop reference. He discusses 1:1, 1:2, 1:3 or a limit at the confirmation line. Examples, not fixed rules.

### 00:25:12-00:27:39
He skips signals when regression opposes bias. If options flow and level align but regression has not flipped, wait for the flip and retest. He warns the logic weakens when options flow fades later in the day.

### 00:27:46-00:29:05
Recap: context first, then filtered level and confirmation candle. The study is not a standalone model.

### 00:29:46-00:31:23
He says the 80 Range version auto-adjusts and does not require internal setup; he reiterates that the study is not independent of options-flow reasoning.

### 00:31:39-00:33:22
In a balanced-session example he combines acceptance above value, GEX reaction and Dynamic Wall. After a failed put-wall break and strong bullish pressure he rejects shorts, including absorption setups against the combined bias.

### 00:34:21-00:36:27
The main GEX level can change after volume releases. Dynamic Wall pressure identifies dominance; DTR aggregates granular orderflow with filtered levels. Fabio attributes DTR flow data to CME Group and options flow to CBOE.

### 00:35:41-00:36:06
He calls DTR the answer to when/timing, estimates four or five opportunities a day, and frames it as discretionary context; the frequency is his estimate, not validated.

### 00:36:39-00:38:30
He says he developed about six versions; warns the indicator does not replace market understanding and can be the wrong tool in the wrong regime. This is not a performance test or guarantee.

### 00:40:42-00:40:52
He advises simulation until confident and not risking capital before establishing a personal edge.

## Live-demo settings
- Instrument context: NQ.
- Chart: 80 Range; Fabio calls it the most stable frame in this example and says the study auto-adjusts.
- Display: transparent candles and grey subgraph.
- Linear Regression length: 50, explicitly stated for this live demo only; not the vendor default or a universal parameter.
- DTR level filter: automatic; exact algorithm is undisclosed.

## Execution and management boundaries
- Prefer alignment of options bias, GEX/Dynamic Wall context, filtered level, DTR confirmation and Linear Regression.
- Skip counter-bias signals and avoid every-absorption trading in compression.
- If options flow and level align but regression has not flipped, wait for the flip and retest.
- Higher R:R is discussed for aligned expansion; lower R:R for mean-reversion / smaller expansion.
- One long example uses the confirmation-candle low as stop reference and discusses 1:1 to 1:3 or a limit at the confirmation line; these are not universal rules.
- Fabio says the options-pressure layer is absent in his London example and can weaken later in the day.

## Data-source distinction
- DTR granular orderflow: Fabio attributes it to CME Group (00:36:12-00:36:19).
- Options-flow context: Fabio attributes it to CBOE (00:36:19-00:36:27).

## Unresolved / do not invent
- Proprietary DTR signal/level formula, fields and thresholds.
- Exact option study/expiry and SPX-to-NQ mapping.
- Linear Regression input, timeframe and flip rule.
- Confirmation-line geometry, universal stop/target, R multiple and sizing.
- Original English audio/chart frames still need review; translated captions may mistranslate technical terms.
- No backtest, signal engine, trade or order created.


## Superseded by primary English-caption review ? 2026-12-04

The original English `en-orig` automatic-caption track is now recovered (2,018 cues; SHA-256 `787c0958846b91eaf11ff837cf76f0d73731af526a2f24c44ff91887aa9ce2e7`). Use `FABIO_DEEP_TRADES_REVERSAL_PRIMARY_REVIEW_2026-12-04.md` and `reports/fabio_deep_trades_reversal_primary_caption_review_2026-12-04.json` as the canonical review. The earlier Spanish translation is retained only as a comparison aid. The English track confirms the 80 Range optimization, Linear Regression 50 demo setting, 3-layer bias/level/confirmation flow, and CME-vs-CBOE source distinction. It also clarifies that one long example uses a stop below the confirmation candle.
