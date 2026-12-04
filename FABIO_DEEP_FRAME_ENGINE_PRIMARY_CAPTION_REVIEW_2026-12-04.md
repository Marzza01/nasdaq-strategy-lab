# Fabio ? Deep Frame Engine: primary English-caption review

Date: 2026-12-04

## Source and transcript provenance
- Video: https://www.youtube.com/watch?v=rqNVsUcgroU
- Publisher/channel: DeepCharts
- Uploaded: 2026-11-13; duration: 59:18.
- Track: English original automatic captions (`en-orig`). The `en` and `en-orig` VTT files are byte-identical.
- Caption cues: 2,943; bytes: 490,628; SHA-256: `9f79eb989fa0f1c1b907a71f849b0eea5e6d22ab81f5a3fce7ba22cf69a452fb`.
- Official chapter list includes ?Five Candle Rule? at 11:57 and ?VWAP Scoring Methods? at 41:15.

## Timestamped findings
### 00:00:19-00:02:00 ? Purpose and inputs
Fabio presents the Deep Frame Engine as automation of profile framing and a directional-bias aid. He describes his working template as TPO plus Volume Profile merged with relevant points, and references positioning/COT as contextual inputs. This is a framing/bias layer, not an entry trigger.

### 00:03:26-00:05:26 ? Directional drift and accepted value
He defines index drift as persistent directional pressure that can be either up or down, not a permanent bullish index bias. He describes the direction as inferred from acceptance of value and volume distribution.

### 00:06:21-00:07:28 ? Volume Profile and VWAP context
He describes starting analysis from the volume profile, balance of the distribution and where value is accepted. Discount/premium is discussed relative to the relevant distribution; VWAP is used as a contextual reference.

### 00:07:28-00:09:50 ? Session Persistence engine and level probabilities
The session-persistence indicator is shown. Fabio says the visible chart has six months loaded while the statistics were tested over more than five years. An example projects 59% probability of touching a level during the session and potentially closing above it. He frames the result as a statistical edge over a coin flip across large samples, not as a trade win rate.

### 00:10:00-00:11:52 ? Bias thresholds and composite context
He calls a session output above 60% a strong bias and shows examples around 75%. He combines the current session projection with previous-session statistics; example composite probability is about 60%. These are presentation examples, not universal cutoffs for a profitable trade.

### 00:11:57-00:13:55 ? Five Candle Rule and acceptance failure
The official chapter list names a Five Candle Rule at 11:57. The automatic caption is incomplete around 11:59-12:07 and does not recover the exact five-candle condition. Fabio says the statistic is based on the minute candle, discusses acceptance below a projected level, uses the delta-volume bar to judge failed buyer attempts, and describes loss of a point of dominance followed by opposite drift. He distinguishes value acceptance/transactions from a quick rejection and describes a successful closing auction below value.

### 00:14:00-00:14:50 ? RTH versus ETH
Projection levels are available at the RTH opening. Fabio says ETH statistics are weaker than RTH, attributing his preference to the greater volume transacted during RTH and the New York opening. He describes more fakeouts and value rotation in Asian/London sessions. This is his tested ES/NQ workflow, not a universal session law.

### 00:14:53-00:16:20 ? Average directional streak
He gives an RTH upside average streak of about four sessions and an example one-year sample of 4.4 sessions. He contrasts this with a mean-reverting short against the upward-skewed drift, for which he cites an average around three sessions. These are sample-specific persistence statistics, not fixed holding periods or target expiry rules.

### 00:16:24-00:18:06 ? Discretionary area framing and confluence
He acknowledges that manually drawing reaction areas is discretionary and says the team is working on filtering area reactions. One example combines a 68% level-reach projection, VWAP and an average 3.5-session continuation context with GEX/Dynamic Wall. He presents confluence, not an automatic entry.

### 00:19:18-00:19:33 ? Below-random filter
He says the persistence indicator does not plot levels when the statistic is less than random, described as only 50%; levels are shown only when the data support a stronger-than-random reach probability. No plotted level means weak/no statistical edge, not an automatic opposite-direction signal.

### 00:20:13-00:23:50 ? Delta, accepted value and dynamic wall
Delta bars are used to visualize aggression. Fabio describes a wide positive delta bar as an aggressive successful auction in his example, then combines prior RTH accepted value, discount/recovery relative to VWAP, a projected 70-73% reach probability, Dynamic Wall, GEX, delta bars and his NQ-tuned Exact ABS absorption study. This is a discretionary confluence stack, not a disclosed formula.

### 00:24:16-00:26:20 ? Failed acceptance and example management
He shows a 74% level-reach example followed by a close below the level, which he interprets as failure of the volume accepted there and a possible liquidation move after a VWAP test. He then shows subsequent recovery/acceptance projections around 73% and 68-70%. A VWAP bounce is one example; a 2.5R preference is mentioned for that example only.

### 00:27:49-00:31:35 ? Regime filter and no-probability sessions
He repeatedly treats sessions with no probability projection as choppy, compression, mean-reverting or reversal contexts and says the engine helps filter them. He discusses reducing size or not forcing a setup. This is not a formal numeric sizing rule and not a signal to fade the prevailing drift.

### 00:39:15-00:40:14 ? Instrument and session validation scope
Fabio explicitly says he has tested the indicator on ES and Nasdaq. He declines to recommend it for DAX/London because he does not trade that session and has not tested those statistics.

### 00:41:22-00:43:25 ? VWAP scoring and composite engine
He says VWAP follows the engine/drift, is not itself part of the statistical study, and is one of seven internal scoring systems. Once the COT report is included he expects eight scoring methods, including smart-money positioning and drift. The other scoring components, weights and aggregation formula are not disclosed. He describes the system as a way to keep him out of sessions where statistics are not favorable and explicitly says it is not a standalone money-making strategy.

### 00:50:26-00:53:50 ? Time charts versus range charts; Nasdaq Effort overlay
He explicitly says the Nasdaq Effort study works only on range charts, while the statistical engine is not built for range charts; he says to keep the five-minute chart paired with the range chart. In the example, Nasdaq Effort uses regression and he wants bullish drift, regression aligned with the bias and a box cluster. This is an execution/context overlay, not the DFE calculation.

### 00:54:07-00:56:24 ? Adjacent mean-reversion and weekly-gap models
He demonstrates a separate Pattern Builder/mean-reversion example and discusses a weekly-gap model using Friday closing-auction volume to frame Monday. He describes the weekly-gap model as still being developed. Keep both separate from the documented DFE session-persistence method and do not treat the weekly-gap model as finalized.

## Source-faithful operating boundaries
- DFE is a statistical profile-framing, directional-bias and session-regime filter; it is not a standalone entry signal.
- Its displayed percentages refer to reaching/touching projected levels during a session (sometimes with a possible close condition); they are not trade win rates.
- Average directional streak describes persistence in a sample; it is not a mandatory holding period or objective expiry.
- No projection around the 50%/coin-flip area indicates weak statistical separation; it does not imply an automatic countertrend trade.
- Fabio explicitly separates the DFE time-based statistical chart from Nasdaq Effort range-chart execution; use the five-minute chart paired with the range chart in the described workflow.
- The seven/eight-score composite is only partially described; do not reconstruct or substitute weights/formula.

## Keep these model families separate
- **Deep Frame Engine:** statistical profile framing, session directional bias, level-reach probability and persistence/regime filtering.
- **Nasdaq Effort:** separate NQ range-chart effort/regression/box-cluster overlay; the DFE statistics are not built for range charts.
- **Deep Pattern Builder:** separate mean-reversion/absorption example.
- **Weekly-gap model:** separate model still under development in this presentation.

## Unresolved / do not invent
- The English en-orig and en auto-caption files are byte-identical; this is still automatic speech recognition, not a manually verified transcript or original-audio adjudication.
- The official presentation chapter list labels a Five Candle Rule at 11:57, but the caption around 11:59-12:07 is incomplete; exact count, close/acceptance condition and sequence remain unresolved.
- The seven scoring components, their weights, normalization and composite bias formula are not disclosed; only VWAP, drift and smart-money/COT positioning are explicitly named in the relevant passage.
- Exact profile distribution, TPO/volume-profile merge logic, touch event, forecast horizon, close-versus-touch definition and probability calibration remain proprietary/undocumented.
- Average streaks are descriptive sample statistics, not fixed trade holding periods, reversal dates or win probabilities.
- The vendor says the engine uses more than five years of Nasdaq tick data and weekly updates; rolling windows, sample boundaries and recalibration method are not disclosed.
- The chart video was not visually adjudicated in this pass; the report relies on the full English auto-caption and official chapter description.
- The five-minute/time-chart plus range-chart pairing is a speaker instruction for the DFE/Nasdaq Effort workflow; do not apply DFE probability values to a range chart.
- The 70-75% examples are historical level-reach probabilities described by the speaker, not trade win rates, guaranteed outcomes or independently validated project statistics.
- The weekly-gap model is described as still in development and is excluded from the completed DFE specification.

No strategy signal, backtest trade or live order was created.
