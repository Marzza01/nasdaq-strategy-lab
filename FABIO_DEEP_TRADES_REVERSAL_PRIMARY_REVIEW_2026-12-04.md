# Fabio ? Deep Trades Reversal: primary English-caption review

Date: 2026-12-04

## Source and transcript provenance
- Video: https://www.youtube.com/watch?v=Ft0UiVoCXwc
- Title: *This Indicator Puts Deep Trades on St*roids*; DeepCharts; streamed 2026-11-25; 41:06.
- Primary track: English (Original) automatic captions (`en-orig`).
- Cue count: 2,018; bytes: 329,955; SHA-256: `787c0958846b91eaf11ff837cf76f0d73731af526a2f24c44ff91887aa9ce2e7`.
- This supersedes the earlier Spanish auto-translated caption review; that earlier track had 2,083 cues and SHA-256 `10e1ad98df63d861762d8d464f178202a70721e8f97b13edb2c0fe2ec7206a05`.

## Source-grounded model structure
1. **Bias:** CBOE options flow, main GEX level and Dynamic Wall pressure.
2. **Level:** automatically filtered decision level / area.
3. **Confirmation:** Deep Trades Reversal granular order-flow confirmation, read with Linear Regression.
4. **Discretionary context:** regime, value acceptance, session, location, dominant pressure and position management.

Fabio explicitly says a full model needs a bias system, a position-management system and a trigger; the trigger is only the last confirmation. DTR is not an autonomous entry method.

### 00:00:53-00:01:12 ? Study identity
Fabio introduces Deep Trades Reversal as an advanced version of Deep Trades and the second study in that family.

### 00:02:22-00:03:48 ? Full-model architecture
He distinguishes a trigger from a full model: a complete model needs a bias system, a proper position-management system and a trigger; the trigger is only the final confirmation. He says options flow helped him build daily directional bias and improve entry precision.

### 00:03:30-00:04:47 ? Options bias, GEX and Dynamic Wall
Fabio identifies CBOE options-flow data as the first session-qualification layer. He marks the main GEX level (example 6,990 on SPX) and uses Dynamic Wall as a pressure filter to identify whether buyers or sellers dominate the auction.

### 00:04:52-00:07:44 ? Negative GEX and put-wall example
In this specific short-side example, he describes seller dominance, negative GEX amplifying the move and a breached put-wall/threshold. He expects a revisit of a decision level and wants to see downside aggression on the retest before continuation toward the session maximum GEX level. This is a contextual example, not a universal rule.

### 00:08:59-00:09:26 ? Chart and display settings
For the Nasdaq example he uses an 80 Range chart, transparent candles and a grey subgraph for a cleaner display.

### 00:09:34-00:10:21 ? Overnight pressure and Linear Regression
He combines overnight selling pressure and Dynamic Wall with Linear Regression. He selects length 50 in this demonstration and describes Linear Regression as a proxy for which side dominates the current-day bias; length 50 is not stated as a vendor default or universal parameter.

### 00:10:21-00:11:45 ? Filtered levels and directional setups
When Deep Trades Reversal and Linear Regression flip, he prefers directional setups over balanced ones. DTR automatically filters levels; he hides the display area because otherwise the chart can show hundreds of levels.

### 00:12:06-00:12:49 ? Three-step confirmation sequence
He states the sequence explicitly: (1) options-flow bias, (2) automatically filtered level, (3) Deep Trades confirmation. He calls an example ?triple A? when CBOE pressure and Linear Regression also align. Bias context informs risk management.

### 00:13:01-00:14:39 ? Confirmation line and risk/reward context
The line marks when the setup is confirmed. When Linear Regression and options-pressure expansion align with the trade direction, he favors higher R:R; when mean-reverting or facing lower expansion, he describes lower R:R and warns that counter-bias setups can fail. He does not define a universal numeric R:R rule.

### 00:14:04-00:15:22 ? Reject counter-auction reversals
He rejects a local setup that opposes CBOE options pressure and the broader upward auction even if a trigger appears. He warns against trying to catch the exact reversal while the auction is pushing the other way.

### 00:15:57-00:17:01 ? Not a standalone entry method
He says the trigger is not intended to build an algorithm; it helps a discretionary trader identify when they are aligned with bias and whether the market is drifting or in a retracement phase.

### 00:17:09-00:18:03 ? Compression and absorption filter
When price repeatedly taps the put wall in a tight range, he says not to trade directionally. He warns that clicking every absorption in efficient ES/Nasdaq markets without regime and location context does not create an edge.

### 00:18:11-00:19:39 ? Failed setup and cost filter
He shows a confirmation candle and a potential limit at the confirmation line, but rejects it because options bias and Linear Regression oppose the trade. Even a nominal 1:1 that might have profited is not worth the commission and risk when the setup fights dominant pressure.

### 00:20:27-00:20:55 ? Additional filter claim
He says the added filter reduced the many potential 80 Range opportunities and improved the win-rate side of the study, but gives no sample size, quantified win rate or out-of-sample result. Compression is a no-edge context in this example.

### 00:21:16-00:22:55 ? Buyer levels and RTH option-pressure limitation
DTR identifies buyer levels plus aggression, but he rejects an otherwise attractive reversal when Linear Regression/options pressure do not support it. In the London example, regular trading hours are not yet open and the options-pressure layer is unavailable; he says not to use the same confirmation logic without it.

### 00:23:35-00:24:10 ? Illustrative stop and R multiples
In one long example with bullish options activity and bullish Linear Regression, he places the stop loss below the confirmation candle and discusses 1:1, 1:2 or 1:3, or a limit at the confirmation line. The example limit would have remained unfilled. These are examples, not a universal stop/target rule.

### 00:24:15-00:25:06 ? Avoid overfitting mean-reversion exceptions
He warns that adding mean-reversion trades against the prior directional bias because one example worked inflates apparent metrics through overfitting. He describes the counter-bias move as a short-term reversal and says the probability of acceleration against the trader is higher when bias conflicts.

### 00:25:40-00:27:39 ? Confirmation candle, limit and retest
When options flow and confirmation align but the market is moving too quickly, buying the confirmation candle may require a lower R:R example around 1:2; a discounted limit may improve R:R but can remain unfilled. If options flow/level align but Linear Regression has not flipped, he waits for the flip and retest. He says the logic weakens when options flow fades later in the day.

### 00:27:49-00:28:34 ? Layered filter recap
He recaps three layers: options flow as the deepest bias context, a filtered level, and confirmation/level fill; then filter again for dominant pressure. The purpose is to reduce hundreds of raw absorption/level candidates.

### 00:29:00-00:31:28 ? Instrument and chart scope
He says the study is developed for Nasdaq. The live template is built and optimized for 80 Range; he says it can be transferred to a minute chart, but that is not the chart type he studied/optimized. The 80 Range template is intended to auto-configure.

### 00:31:39-00:33:25 ? Auction value and anti-counter-bias
He combines acceptance above Value Area High, GEX reaction and Dynamic Wall pressure. After a failed put-wall break and aggressive upside pressure, he rejects shorts and absorption trades against the overall bias.

### 00:34:21-00:36:27 ? DTR aggregation and data provenance
He says the main GEX level can change after volume is released. Dynamic Wall indicates buyer/seller dominance. DTR aggregates granular order flow and summarizes it into filtered levels, including a short-term filter. He attributes DTR order-flow data to CME Group and options-flow data to CBOE.

### 00:35:27-00:36:10 ? Battle plan and opportunity frequency
He frames the daily battle plan as identifying whether buyers or sellers dominate and taking the main direction. DTR answers ?when? and is paired with discretionary areas and auction-market theory. He estimates four or five opportunities per day, which is his unvalidated estimate, not measured frequency.

### 00:37:04-00:37:28 ? Adjacent product separation
He names Profile Framing, Deep Zone and Deep Trades Reversal separately, and mentions future Deep Dome studies such as order-flow toxicity. Do not merge these into DTR functionality.

### 00:40:01-00:40:52 ? Macro context and risk warning
He says COT data also needs broader macro-bias understanding and that multiple datasets are used together. He recommends trade simulation until confident and not risking capital before building a personal edge.

## Live-demo settings
- Instrument: Nasdaq futures (NQ).
- Chart: 80 Range; Fabio calls it the most stable frame in this demonstration and says the study is built/optimized for it.
- Display: transparent candles and grey subgraph.
- Linear Regression length: 50 (this demonstration only; not a universal/default parameter).
- Level filtering: automatic; hiding the display area avoids hundreds of unfiltered levels. The 80 Range template is intended to auto-configure.
- He says a minute chart transfer is possible, but does not claim equivalent validation.

## Execution and management boundaries
- Trend-aligned options bias + filtered level + DTR confirmation + Linear Regression and expansion support considering higher R:R in the examples.
- Mean-reversion/lower-expansion or counter-bias examples call for lower R:R or rejection; no universal numeric R:R rule.
- One long example places the stop loss below the confirmation candle and discusses 1:1, 1:2, 1:3 or a limit at the confirmation line; not a universal rule.
- If options flow and level align but Linear Regression has not flipped, wait for the flip and retest.
- Reject counter-bias signals and avoid every-absorption trading in compression/conflicting regimes.
- Options pressure is unavailable before RTH in the London example and weakens later in the day; do not assume identical signal quality in those windows.

## Data-source distinction
- DTR granular order flow: Fabio attributes it to CME Group (00:36:12-00:36:19).
- Options-flow context: Fabio attributes it to CBOE (00:36:21-00:36:27).

## Unresolved / do not invent
- The English en-orig track is automatic speech recognition, not manually checked against original audio or video frames.
- The proprietary DTR aggregation, filtered-level criteria, data fields, thresholds and confirmation-line geometry are not disclosed.
- The exact CBOE option study, expiry, dealer-positioning calculation and SPX-to-NQ mapping remain unknown.
- Linear Regression length 50 is a live-demo setting; the input series, timeframe, calculation and flip/confirmation rule are not fully specified.
- 80 Range is the demonstrated and optimized chart. Fabio says minute charts are possible, but he does not claim equivalent validation on them.
- The exact entry/limit, stop placement beyond one example, target selection, position sizing and universal R:R rules remain unspecified.
- The London example lacks RTH options-pressure data; later-day weakening of options flow is also stated. Session applicability outside the demonstrated NQ/RTH context is not established.
- The claimed improvement to win rate and four-to-five opportunities/day are not accompanied by sample size, full trade log, expectancy or out-of-sample validation.
- The ?ES? mention around 29:00 is ASR-ambiguous; the speaker explicitly says the demonstrated study is studied for Nasdaq. Do not claim ES support from this caption.
- The original Spanish/translated caption remains a secondary aid only; English en-orig is the primary caption track for terminology.

No signal engine, backtest trade or live order was created.
