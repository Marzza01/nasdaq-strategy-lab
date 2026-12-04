# Fabio - official tool and methodology source audit

Date: 2026-12-04 (updated)
Status: expanded source inventory; not a declaration that all methodologies are fully specified.

## Scope and interpretation

This audit combines Fabio-authored public videos, the official World Class Edge course outline, official DeepCharts Help Center documentation, and a vendor-hosted live demonstration featuring Fabio. Product documentation establishes the published function and settings of an indicator; it does **not** establish Fabio's complete trading rules, proprietary calculation, or profitability. Separate models remain separate unless a primary source explicitly combines them.

## 1. Official course map

The World Class Edge course page lists 12 lessons over 1:54:07: Introduction; Auction Market Theory; ORB; Price Action and Orderflow; Orderflow Summary/Trade Management; Psychology; Profile Framing; IVB Probability I and II; Candle Profile; Live Charting; Summary. It describes Profile Framing as regime identification (balanced/mean-reverting versus out-of-balance/trending), IVB as daily bias, Big Trades and NASDAQ Effort as confirmation, Candle Profile as 1m/5m precision, and Speed of Tape as real-time execution.

Source: https://worldclassedge.app/student-area/the-complete-order-flow/intro

The public page provides lesson titles and short descriptions, not the full lesson audio/video or Fabio's exact settings. Therefore this curriculum is a verified inventory of topics, not a completed transcript-level reconstruction.

## 2. Tool specification from official vendor documentation

| Tool | Officially documented behavior / configuration | Source-faithful boundary |
|---|---|---|
| Deep-M IVB | RTH opening range 15/30/60m; 30m recommended. Protection and exit projections after breakout; optional reaction zones; neutral/positive/negative bias summary; Protection, Ext. Avg, Ext. Std-1 outputs; zone forward extension configurable. | Proprietary historical/statistical calculation is not published. These projection levels are not automatically stop-loss levels. No coefficients, acceptance rule, trigger or invalidation formula inferred. |
| Deep-M Effort (NQ) | Proprietary NQ-only, pre-optimized for 40 Range; purple = downside path of least resistance, green = upside; built-in dynamic MA; core logic not adjustable. Visual settings include MA above/below colors, Auto Color None/Slope, line style/width and labels. Alerts can notify on directional-bias changes by sound or message. | Formula, MA period/value, zone generation/expiry and alert thresholds unavailable. The IQCapital interview term NASDAQ Effort has not been proven to be this exact vendor indicator. Do not replace with a generic MA/40-range proxy and call it Deep-M Effort. |
| Big Trades / Deep Trades | Big Trades marks large aggressive executions. Deep Trades adds the passive side/context and interaction markers. Requires MBO: Rithmic L1/L2 or dxFeed L2; dxFeed L1 unsupported; DOM Type MBO required. Automatic filter thresholds can be computed with Big Trades Analysis; Low/Medium/Strong intensity. | Existing print-only NQ/ES sample cannot reconstruct MBO passive liquidity or proprietary markers. Max-print threshold remains only a weak proxy. |
| Speed of Tape | Input = Volume, Orders or Trades; min/max filters; measurement interval in seconds; standard-deviation filter; bullish/bearish activity visualization. | Fabio-specific interval/filter values and exact decision rule remain unknown. |
| Deep Print / Footprint | Price-level executed volume; total volume, Ask/Bid split, delta and imbalance views. | Exact Fabio chart template and imbalance thresholds not verified. |
| Deep Profile | Volume Profile and Ask/Bid Volume Profile variants. | Does not define Fabio's multi-day profile merge or regime decision. |
| CVD | Cumulative bid/ask delta with period mode Days/Minutes/Seconds/Order; optional bid/ask volume lines and filtered CVD. | No Fabio-specific period/filter setting established. |
| Linear Regression | Input Close/Open/High/Low/Volume; default length 21 periods; visual style configurable. | Default is vendor documentation, not proof Fabio used 21 in his Nov 25 live example. His actual input/timeframe/flip rule remain pending. |
| Option Dynamic Walls | CBOE data; SPX chart only; main band indicates price above/below/inside; optional Overlap band with higher filter. | Does not itself define Fabio's GEX level selection or options bias algorithm. |

Official references:
- IVB: https://www.deepcharts.com/es/helpcenter/article/deep-m-ivb
- Deep-M Effort: https://www.deepcharts.com/helpcenter/article/deep-m-effort
- Deep Trades: https://www.deepcharts.com/helpcenter/article/deep-trades-deepchart
- Speed of Tape: https://www.deepcharts.com/es/helpcenter/article/speed-of-tape
- Deep Print: https://www.deepcharts.com/helpcenter/article/deep-print
- Deep Profile: https://www.deepcharts.com/helpcenter/article/deep-profile
- CVD: https://helpdesk.deepcharts.com/portal/en/kb/articles/cumulative-volume-delta
- Linear Regression: https://www.deepcharts.com/helpcenter/article/linear-regression
- Option Dynamic Walls: https://helpdesk.deepcharts.com/portal/en/kb/articles/option-dynamic-walls

## 3. Additional distinct method found: Deep Trades Reversal / options-GEX

A DeepCharts-hosted live stream featuring Fabio was published/streamed 2026-11-25: **This Indicator Puts Deep Trades on St*roids**. Its full 41:06 English `en-orig` automatic-caption track has now been recovered and timestamp-reviewed (2,018 cues; SHA-256 `787c0958846b91eaf11ff837cf76f0d73731af526a2f24c44ff91887aa9ce2e7`); see `FABIO_DEEP_TRADES_REVERSAL_PRIMARY_REVIEW_2026-12-04.md`. The captions support the following sequence:

1. Option-flow context before treating the indicator as a trigger.
2. GEX level and Dynamic Wall; example includes negative gamma and a put wall.
3. Deep Trades Reversal study demonstrated on an 80 Range chart.
4. Linear Regression used as confirmation.
5. Three-part summary: bias, level, confirmation.
6. Wait when price is stuck at the put wall; skip setups against bias; in the example London has no option pressure; an advanced discussion says to wait for regression to flip.
7. Fabio discusses that the right tool can still be used in the wrong market environment.

Sources:
- Video: https://www.youtube.com/watch?v=Ft0UiVoCXwc
- Chaptered mirror/description: https://zolotube.com/watch?v=Ft0UiVoCXwc
- Related official Dynamic Walls specification: https://helpdesk.deepcharts.com/portal/en/kb/articles/option-dynamic-walls
- Related official Linear Regression specification: https://www.deepcharts.com/helpcenter/article/linear-regression

**Evidence limitation:** the recovered track is automatic speech recognition, not a manually verified original-audio transcript or chart adjudication. The 80 Range setting is the demonstrated/optimized chart in this live session, not a universal setting. No exact GEX calculation, contract/expiry aggregation, level filter, regression input/length, flip rule, entry, stop or target is inferred. Treat this as a separate vendor-supported options/GEX method family; do not merge it into Fabio's futures orderflow models without explicit source evidence.

## 4. Fabio's method families must remain separate

| Family | Current source status | Main elements | Still missing |
|---|---|---|---|
| Intraday drift / trend following | Partial primary interview + Fabio-authored guide | Value migration + delta direction, progress from aggression, pressure/absorption location, impulse A-to-B profile, trail behind aggression. | Full discretionary risk/box logic; exact thresholds; multi-year independent data. |
| Candle-profile scalping | Partial primary interview + WCE lesson outline | 1m/5m candle profile, candle direction, delta and value migration alignment; distinct scalp exits. | Exact profile algorithm/settings, entry/stop and multi-session source examples. |
| Balance mean reversion | Partial primary interview + IVB video | Balance edge, opposing aggression/absorption or failure to progress, fade while acceptance outside value has not resolved direction. | Exact wall selection, rejection/acceptance thresholds, stop/target. |
| IVB Model 1 | Primary video captions + official IVB spec | Opening range plus fixed volume profile; POC/VA reload location; example VAL invalidation; statistical protection/projection outputs. | Proprietary stats, exact profile boundary and entry/stop rules. |
| IVB Model 2 | Primary video captions + official IVB spec | Breakout with orderflow confirmation (aggression/absorption/exhaustion); separate from Model 1. | Exact trigger, confirmation thresholds and invalidation. |
| Deep Trades Reversal / GEX | Partial vendor-hosted live demo | Option-flow/GEX bias, dynamic wall, filtered levels, Deep Trades Reversal, regression confirmation. | Full transcript, indicator manual, exact settings and repeat examples. |

## 5. Data and implementation constraints

- Current signed tick/footprint inventory remains one NQ/ES session (2026-11-09).
- Existing OHLCV history does not provide multi-day executed volume-at-price, MBO or passive queue data.
- Deep Trades MBO requirements mean passive-side matching cannot be reconstructed from the current prints-only sample.
- NASDAQ Effort and IVB statistical models are proprietary; their source descriptions do not reveal their formulas.
- No P&L, backtest trades, live orders, model enablement or paid data acquisition is authorized by this research update.

## 6. Exact remaining Fabio evidence requests

1. Original-audio/chart review and replay of the 2026-11-25 Deep Trades Reversal live; the English en-orig captions are recovered. Verify the GEX instrument/expiry scope, Dynamic Wall state, level filter, regression input/length/timeframe and actual flip/entry/exit sequence.
2. Full WCE lesson media for Profile Framing, IVB I/II, Candle Profile and Live Charting; the public course page exposes only titles and short descriptions.
3. Fabio's actual templates/settings for Speed of Tape, Candle Profile and Deep Trades/Big Trades thresholds.
4. A source-authorized multi-session NQ executed footprint/MBO sample if the goal is to validate his orderflow layers rather than merely document them.
5. Proprietary IVB and NASDAQ Effort calculation details or versioned outputs sufficient to validate them; otherwise retain them as black-box vendor tools, not reconstructed algorithms.

## 7. Status

This audit closes several **documentation gaps** and expands the tool inventory. It does not close the methodology tasks A01-A10. Remaining gaps above are evidence dependencies, not permission to invent substitutes. No signal or trade is produced.


## 8. Additional timestamped clarification from Fabio's IQCapital interview

Source: Fabio Valentini interview, 2026-08-19: https://www.youtube.com/watch?v=HUYBdYnXUNc
YouTube auto-caption transcript: https://prepublish.ai/youtube-transcript/HUYBdYnXUNc

The full available caption page has now been reviewed through the management section. It adds several specific distinctions to the three futures/orderflow families:

- **Trend/drift and balance gate (approximately 00:00:30-00:03:00):** Fabio calls a two-sided absorption opening a "cage" and describes it as balanced/fair value. He says he wants a directional auction outside value before engaging directionally. The example initially has no identified swing, so the cage is not a mechanical swing detector.
- **Continuation context (approximately 00:03:00-00:07:00):** he reads pressure/absorption areas, VWAP, an impulse A-to-B profile, value-area low and delta to identify which side is making progress. These are contextual inputs; no universal numeric impulse/swing selector is stated.
- **Mean reversion (approximately 00:07:00-00:10:00):** for a balance fade he wants strong opposing aggression or buyers/sellers punching a wall without price reward. Delta candle behavior is also used in the example to reduce risk to zero when control changes. Exact universal stop/target remains unstated.
- **Trend management (approximately 00:10:00-00:13:00 and 00:21:00-00:25:00):** Fabio says he trails below the last aggression and can reload when price returns inside the area. He then describes the Nasdaq box sequence: after the second box prints, move the stop to risk-free; each further box advances the stop below the prior box; exit occurs when the trail is hit. He explicitly distinguishes this from partial profit-taking and says partials reduced gains disproportionately in his Nasdaq model. The exact box construction/price boundary remains chart-dependent.
- **Candle-profile scalping (approximately 00:13:00-00:18:00):** a distinct short-term method reads each candle's value-area migration and delta. The illustrated baseline is 1:1, with 1:2 possible when absorption is visible. He skips a green candle when value is migrating down, and waits for realignment after a target before taking another setup.
- **Instrument limitation (approximately 00:18:00-00:21:00):** Fabio says this model was tested on Nasdaq only and warns that correlation does not imply identical microstructure; he notes some models can work on NQ and fail on ES, or vice versa.

These statements sharpen the rulebook but do not provide an exact swing-selection algorithm, NASDAQ Effort formula, box-construction formula, or a universal stop price. The stated three-year validation plus three-month out-of-sample process is Fabio's claim, not an independently reproduced project result.


## 9. Deep Effort: separate proprietary trigger model (primary transcript recovered)

Primary Fabio video: **My Signature Orderflow Model** (2026-02-21).
Video: https://www.youtube.com/watch?v=Khgj5q1-ln8
Auto-caption transcript: https://aivideotranscript.com/video/my-signature-orderflow-model-Khgj5q1-ln8

This is a separate model family, not merely another name for the longer trend/drift box-trailing model. Fabio describes Deep Effort as a proprietary granular orderflow study grounded in Volume Spread Analysis (VSA), specifically the law of effort and result:

- Volume represents effort/participation; price movement represents the result.
- Heavy effort with weak/no price progress suggests passive absorption and a potential reversal/decision area.
- Low effort with strong price progress suggests the path of least resistance has shifted in that direction.
- The proprietary study relates price, volume and order granularity, filters noise and outputs trigger/area candidates. It is intended to be applied at a pre-framed point of interest, not used as an independent bias generator.
- Fabio pairs it with Profile Framing or IVB daily bias, skips countertrend signals, and only executes areas that retest within his timing. Momentum zones that close beyond an area and never retest are unfilled; he does not chase them.
- The example uses multiple targets, a partial around 50% of the intended move and a runner; an opposing area can be used as evidence of exhaustion and a reason to take profit.
- The transcript gives one selected example cluster of 6R gross gains against 2R losses. This is not a verified expectancy, complete sample or backtest result.

The official Deep-M Effort (NQ) Help Center (updated Nov 19, 2026) specifies a proprietary, pre-optimized NQ 40 Range study, purple downside and green upside path-of-least-resistance zones, and a dynamically adjusted built-in moving average. It now documents sound/message alerts when directional bias changes and visual MA options (above/below colors, Auto Color None/Slope, line style/width and labels); core logic is not user-adjustable. The formula, MA period/value, zone creation/expiry and alert thresholds remain undisclosed. The IQCapital interview calls a separate confirmation NASDAQ Effort; the available sources do not prove that this name maps to the vendor product Deep-M Effort (NQ). Do not assume equivalence.

## 10. Five structural edges and portfolio-level diversity

Fabio's own **5 Edges that refuse to die** video (https://www.youtube.com/watch?v=StaphlRH8NQ; transcript https://aivideotranscript.com/video/5-edges-that-refuse-to-die-StaphlRH8NQ) is not an NQ execution lesson. It lists five separate edges across asset classes:

1. Post-earnings-announcement drift in equities, with institutional execution/VWAP as part of the explanation.
2. IVB/initial-volume breakout based on the first 30 minutes of the regular cash session; the video reports a 13.5% upside skew in his tests and discusses short-side use in relation to gamma regime.
3. Politician-trade tracking using public disclosures under the STOCK Act.
4. Out-of-the-money option premium harvesting / volatility risk premium.
5. Bitcoin accumulation using an MVRV z-score / blockchain-intelligence model.

Fabio frames these as a diversified pool of models rather than one universal strategy. The video is a high-level overview; it does not provide enough detail to implement these four non-NQ methods faithfully. They are recorded as part of his broader research interests, not added to the Nasdaq orderflow implementation.

## 11. Risk protocol is environment-specific, not one universal stop/risk setting

Fabio's **Exposing my Risk Management Protocol** video (2026-05-13) separates four contexts: hedge fund, prop-firm, competition and personal accounts. The stated goals differ: risk-adjusted sustainable compounding and capacity for a fund; low-variance/high-win-rate geometry for prop evaluation; controlled convexity/terminal rank for a competition; and broker/model diversification plus tail-risk isolation for personal capital. He gives an example prop geometry around 1:1, 1:0.75 to 1:1.5 and a personal-account conservative range around 0.5%-1.25% per trade. Those are his examples in different contexts, not an instruction for this project or a universal risk rule. The video also stresses daily/weekly loss caps, sample tracking, commission, slippage and capacity.

Source: https://www.youtube.com/watch?v=LQvv5xgy_ik
Auto-caption transcript: https://aivideotranscript.com/video/exposing-my-risk-management-protocol-LQvv5xgy_ik

## 12. Deep Frame Engine: new indicator, incomplete public specification

DeepCharts presented Fabio's **Fabervaale - Deep Frame Engine** session on 2026-11-13 (59:19). A DeepCharts official LinkedIn post now confirms that the study plots per-level probabilities of being touched during the session, based on more than five years of Nasdaq tick-by-tick data and updated weekly. It also measures directional-bias persistence/average consecutive-session streak; the post gives an RTH long example of 3.3 sessions and says the study draws no levels around 50% statistical separation. The vendor explicitly says these are historical probabilities, not predictions. The third-party guide based on presentation captures reports an RTH/ETH long/short Session Persistence panel, 70-76% hold rates, 3.3-4.1 average streaks and about 60 sessions. These extra numbers remain secondary, not official calculation documentation or trade win rates. Exact profile distribution, touch/hold/streak definitions, sample windows and level/probability formulas remain unpublished. Do not code these as Fabio's manual Profile Framing rules.

Video: https://www.youtube.com/watch?v=rqNVsUcgroU
Secondary guide: https://orderflowfutures.com/en/deepcharts/deep-frame-engine


## 13. DeepGamma options/GEX tool suite - official specification recovered

The official DeepCharts Help Center now exposes a broader DeepGamma suite. These are **available vendor tools**, not all proven to be used by Fabio in the Nov 25 stream. The live chapter description explicitly mentions option-flow context, GEX level, Dynamic Wall and Deep Trades Reversal; it does not name the exact indicator variants or settings.

| Study | Officially documented function | Instrument/data boundary |
|---|---|---|
| Option Big Flows | High-premium options prints; call/put, buy/sell, open/close markers; default 0 DTE and $1m minimum premium. | SPX only; requires CBOE participant data. |
| Option Delta | Net option delta; per-bar or cumulative; Contracts/Premium/Future-contract units; client or estimated market-maker perspective. | SPX only; CBOE data. |
| Option Summary / Option Summary Gex | Net session gamma oscillator and positive/negative gamma regime; standard assumed-position GEX vs CBOE market-maker GEX variant. | NDX/QQQ/SPY/SPX for standard; CBOE variant has SPX restrictions. |
| Option Levels / Advanced | Horizontal call/put/gamma/OI strike levels; Advanced uses real CBOE market-maker data and Zero Gamma. | Standard NDX/QQQ/SPY/SPX; Advanced SPX only. |
| Option Envelopes / Advanced | Zero Gamma, Major Gamma, Minor Gamma. Advanced uses CBOE real-time OI. | Standard NDX/QQQ/SPY/SPX; Advanced SPX only. |
| Option GEX Profile | Vertical dealer GEX profile by strike; net or separate call/put; expiry filters. | SPX only; CBOE participant data. |
| Option GEX Heatmap | Horizontal price-chart blocks for real market-maker GEX by strike; color/intensity encodes positive/negative and magnitude. | SPX only; CBOE participant data. |
| Option GEX Profile Hedging | Estimates whether dealer hedging at each strike could amplify or dampen movement using implied volatility and option Greeks. | SPX only; CBOE data. |
| Option Expected Move | Implied-volatility-based session range with Range, Range+ and Range-. | NDX/QQQ/SPY/SPX. |
| Option Dynamic Walls | Dynamic band/wall context; exact underlying option-data source and filter must be checked against the specific vendor version. | CBOE/SPX documented. |

Official vendor references:
- DeepGamma tool index: https://www.deepcharts.com/es/helpcenter/deepgamma
- Option Big Flows: https://www.deepcharts.com/es/helpcenter/article/option-big-flows
- Option Delta: https://www.deepcharts.com/es/helpcenter/article/option-delta
- Option Summary: https://www.deepcharts.com/es/helpcenter/article/option-summary
- Option Levels: https://www.deepcharts.com/es/helpcenter/article/option-levels
- Option Levels Advanced: https://www.deepcharts.com/es/helpcenter/article/option-levels-advanced
- Option Envelopes: https://www.deepcharts.com/es/helpcenter/article/option-levels-envelopes
- Option Envelopes Advanced: https://www.deepcharts.com/es/helpcenter/article/option-envelopes-advanced-deepchart
- Option Expected Move: https://www.deepcharts.com/es/helpcenter/article/option-expected-move
- Option GEX Heatmap: https://www.deepcharts.com/es/helpcenter/article/option-gex-heatmap
- Option GEX Profile: https://www.deepcharts.com/es/helpcenter/article/option-gex-profile
- Option GEX Profile Hedging: https://www.deepcharts.com/es/helpcenter/article/option-gex-profile-hedging-de
- Option Dynamic Walls: https://helpdesk.deepcharts.com/portal/en/kb/articles/option-dynamic-walls

**Critical boundary:** Option Big Flows, Option Delta and most real CBOE market-maker studies are SPX-only in the vendor documentation. The live video describes a put wall/GEX context while showing NQ/80 Range execution. That suggests a cross-instrument workflow may be involved, but the exact source chart, instrument mapping and data feed must be confirmed from the full video before encoding it. A GEX wall is a contextual options level, not automatically an NQ price level.


## 14. Additional official DeepCharts charting and profile catalogue

The official vendor catalogue adds further charting components relevant to Fabio's auction/profile/orderflow material. These are **available platform studies and presets**, not proof that Fabio uses every preset or setting.

| Tool / preset | Published composition or function | Boundary |
|---|---|---|
| Smart Essential (5m) | BigTrades, Volume, Volume Profile. | Vendor preset; not confirmed as Fabio's template. |
| Simple Orderflow (1m) | Bid/Ask Footprint, Imbalance Tracker, DeepStats, CVD, Important Levels. | Vendor preset; exact Fabio settings unknown. |
| Advanced Orderflow (1m) | Footprint + delta, BigTrades, DeepStats, Deep Delta, Deep Profile, VWAP, Important Levels, Speed of Tape. | Vendor preset; exact Fabio settings unknown. |
| Ultra Delta (1m) | Delta footprint, CVD, DeepDelta. | Vendor preset. |
| Dynamic Flow (1m) | VWAP standard-deviation bands, CVD, BigTrades. | Vendor preset. |
| Long Term Flow (1d) | Weekly profiles and VWAP. | Vendor preset. |
| SMC Boosted (5m) | Profile, BigTrades, Imbalance Tracker, FVG, SMT Divergence, Important Levels. | Vendor preset; do not infer Fabio uses this ICT/SMC configuration. |
| Market Profiling | ETH/RTH TPO, ETH/RTH Volume Profile, Composite Profile. | Vendor preset. |
| Market Profile / TPO | 30-minute default TPO periods; Blocks/Profile; Composite/Multiple/Custom periods; tick grouping; session split/merge. | Official TPO functionality, not Fabio's profile-framing rule. |
| Deep Profile Values | POC, Value Area, VWAP, 1/2/3 SD bands, peaks/valleys; Composite/Multiple periods; developing VWAP. | Official profile-values study, not his exact template. |
| Important Levels | Prior daily/weekly/monthly highs, lows, opens, closes, midpoint, POC, VA, VWAP. | Configurable lookback; selected values in Fabio's chart unknown. |
| Session Marker | Asian/European/US sessions, highs/lows, open/close and imbalance levels; default 60m imbalance. | Vendor defaults are not his personal settings. |
| Imbalance Tracker / On Candle Stats | Aggressive imbalance zones; per-candle volume/delta/trade counts/COT High/Low/ratio. | Exact thresholds and whether Fabio uses them are unknown. |
| VWAP Envelopes | Day/Minute period mode, 1/2/3 standard-deviation bands. | Fabio-specific period unknown. |

Official sources:
- Orderflow templates: https://www.deepcharts.com/es/helpcenter/article/orderflow-templates-and-workspaces-deepchart
- Market Profile/TPO: https://www.deepcharts.com/helpcenter/article/market-profile
- Deep Profile Values: https://www.deepcharts.com/helpcenter/article/deep-profile-values
- Important Levels: https://www.deepcharts.com/helpcenter/article/important-levels
- Session Marker: https://www.deepcharts.com/es/helpcenter/article/session-marker
- Imbalance Tracker: https://www.deepcharts.com/helpcenter/article/imbalance-tracker
- On Candle Stats: https://www.deepcharts.com/helpcenter/article/on-candle-stats
- VWAP Envelopes: https://www.deepcharts.com/es/helpcenter/article/vwap-envelopes
- DeepCharts Web overview: https://www.deepcharts.com/es/helpcenter/deepchart-web/article/deepchart-web-overview

The existence of these presets does not justify reconstructing Fabio's chart layout from a generic vendor default. His own original templates/screenshots remain the correct source for personal settings.


## 15. Deep Trades Reversal ? primary vendor-stream captions recovered

Primary video: https://www.youtube.com/watch?v=Ft0UiVoCXwc (DeepCharts, streamed 2026-11-25). The original English `en-orig` auto-caption track (2,018 cues; SHA-256 `787c0958846b91eaf11ff837cf76f0d73731af526a2f24c44ff91887aa9ce2e7`) supersedes the earlier Spanish translation; see `FABIO_DEEP_TRADES_REVERSAL_PRIMARY_REVIEW_2026-12-04.md` and `reports/fabio_deep_trades_reversal_primary_caption_review_2026-12-04.json`. Fabio describes three layers: (1) CBOE options-flow bias, main GEX level and Dynamic Wall pressure; (2) an automatically filtered decision level; and (3) Deep Trades Reversal granular-orderflow confirmation read with Linear Regression. In the NQ demonstration he uses an 80 Range chart, says the study auto-adjusts, and says he usually selects Linear Regression length 50. The 80 Range / length-50 combination is a source-specific live-demo setting, not a universal default. Fabio attributes granular Deep Trades data to CME and options-flow data to CBOE.

He rejects counter-bias setups, waits for regression flip/retest when options bias and level align but regression does not, and avoids taking every absorption in compressed/conflicting conditions. He describes the tool as timing/confirmation, not a standalone strategy or entry system. One long example uses the confirmation-candle low as a stop reference and discusses several R:R possibilities, but no universal stop, target, R multiple or sizing rule is specified.

Limitations: Spanish auto-translation may mistranslate technical terms; original English audio and chart frames remain unreviewed. Proprietary DTR signal/level formulas, data fields/thresholds, exact options study/expiry, SPX-to-NQ mapping, Linear Regression input/timeframe/flip rule and entry-line geometry remain unknown. No backtest or trading signal was created.


## 9. Deep Frame Engine: full primary presentation-caption review (2026-12-04)

The full 59:18 DeepCharts presentation *Fabervaale - Deep Frame Engine* (2026-11-13) has now been recovered from the English original automatic-caption track (2,943 cues; SHA-256 `9f79eb989fa0f1c1b907a71f849b0eea5e6d22ab81f5a3fce7ba22cf69a452fb`). See `FABIO_DEEP_FRAME_ENGINE_PRIMARY_CAPTION_REVIEW_2026-12-04.md` and `reports/fabio_deep_frame_engine_primary_caption_review_2026-12-04.json`.

### Additional source-confirmed details
- DFE is presented as automated profile framing / directional-bias guidance using TPO plus Volume Profile and relevant points; ?drift? is persistent directional pressure from accepted value and can be bullish or bearish.
- The visible chart has six months loaded while Fabio says the statistics were tested over more than five years. The vendor separately states weekly updates.
- The output is described as per-session probability of reaching/touching a projected level; examples include 59%, 68%, 70-73% and 75%. Fabio calls outputs above 60% a strong bias and says the indicator suppresses projections around 50%/coin-flip conditions. These are historical level-reach statistics, not trade win rates.
- RTH projections are described as stronger than ETH; Fabio prefers RTH/New York because most volume trades there and says Asia/London have more fakeouts/value rotation. He says he has tested ES and NQ, not DAX/London.
- Average drift streak examples include about four RTH sessions on the upside, 4.4 in a one-year sample, and about three for a mean-reverting short against an upward-skewed drift. These are sample descriptions, not fixed holding periods.
- VWAP is described as one of seven internal scoring systems; COT inclusion would make eight. The other components, weights and aggregation formula are not disclosed.
- DFE statistics are not built for range charts. Fabio says to pair the five-minute/time chart with the range chart; Nasdaq Effort is the separate range-chart overlay.
- The official chapter list labels a ?Five Candle Rule? at 11:57, but the auto-caption is incomplete around 11:59-12:07; the exact condition remains unknown.

### Updated boundary
The presentation transcript gap is closed at the automatic-caption level, but A01/A02 methodology is not complete: the original chart/audio, full calculation manual, profile distribution, touch/acceptance event, forecast horizon, seven/eight scoring formulas and probability calibration remain unavailable. Keep DFE as a statistical framing/regime filter, separate from Nasdaq Effort, Deep Pattern Builder and the developing weekly-gap model.


## 10. Deep Trades Reversal: original English caption review (2026-12-04)

The Nov 25 2026 DeepCharts live presentation now has its English `en-orig` automatic-caption track recovered (2,018 cues; SHA-256 `787c0958846b91eaf11ff837cf76f0d73731af526a2f24c44ff91887aa9ce2e7`). See `FABIO_DEEP_TRADES_REVERSAL_PRIMARY_REVIEW_2026-12-04.md` and `reports/fabio_deep_trades_reversal_primary_caption_review_2026-12-04.json`. This supersedes the earlier Spanish auto-translated caption as the terminology source.

### Confirmed by the English track
- Full-model architecture: bias system + position-management system + trigger; the trigger is only the final confirmation.
- Bias layer: CBOE options flow, main GEX level and Dynamic Wall pressure filter.
- Level layer: automatically filtered decision level/area.
- Confirmation layer: Deep Trades Reversal granular order-flow confirmation read with Linear Regression.
- Live demonstration: NQ, 80 Range (called the most stable frame and the chart the study is built/optimized for), transparent candles, grey subgraph, Linear Regression length 50. The 80 Range template auto-configures; minute-chart transfer is possible but not claimed equivalent.
- DTR order-flow data is attributed to CME Group; options flow to CBOE.
- Counter-bias setups, compression/every-absorption trades and London-before-RTH option-flow assumptions are explicitly cautioned against.
- One long example places the stop below the confirmation candle and discusses 1:1/1:2/1:3 or a limit at the confirmation line; this is not a universal management rule.

### Still unresolved
DTR level/aggregation formula, fields/thresholds, option study/expiry and SPX-to-NQ mapping, Linear Regression input/timeframe/flip rule, confirmation-line geometry, universal stop/target/position sizing and independent performance validation remain undisclosed. Original audio and chart frames have not been manually adjudicated.


## 11. MBO data acquisition and parser gate (2026-12-04)

See `FABIO_MBO_DATA_ACCESS_AND_SAMPLE_AUDIT_2026-12-04.md` and `reports/fabio_mbo_data_access_audit_2026-12-04.json`. The official CME MBO FIX specification confirms full-depth per-order book events and stable FIX Tag 37 order IDs until cancel/fill. It also distinguishes MBO FIX/FAST from Top-of-Book and Time & Sales post-trade feeds. The public sample table links ES, not NQ; no NQ sample or decoder exists in the repository.

TicksStart advertises NQ/MNQ weekly Parquet MBO and a free sample week, but its site says sample downloads are paused until 2026-12-05. Treat this as a vendor lead only; verify license, exact date/contract coverage and data quality before use. No purchase or account access was attempted.

**Gate:** do not build iceberg, queue or passive-side features from print-only/MBP-10 data. First acquire an authorized NQ/MNQ MBO sample, verify the FIX/MDP3 schema and timestamp precision (CME?s page says milliseconds in one place and nanoseconds in another), implement order lifecycle/book replay, and test sequence/snapshot recovery. An ES sample can test a generic decoder but cannot validate NQ behavior.


## NASDAQ Effort name boundary - 2026-12-04

Do not assume the interview's NASDAQ Effort confirmation is the same product as official Deep-M Effort (NQ), or that either is the Deep Effort model in My Signature Orderflow Model. The available sources provide no author/vendor alias mapping. See FABIO_NASDAQ_EFFORT_NAME_RECONCILIATION_2026-12-04.md.
