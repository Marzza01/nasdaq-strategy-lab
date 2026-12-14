# Fabio Valentini - source-grounded model specification (2026-12-01)

## Source hierarchy
1. IQCapital interview/video, 2026-08-19, with YouTube auto-caption transcript:
   https://www.youtube.com/watch?v=HUYBdYnXUNc
   https://prepublish.ai/youtube-transcript/HUYBdYnXUNc
   Transcript is auto-generated and may contain caption errors.
2. Fabio's official Chart Academy course overview:
   https://www.chartacademy.com/masterclass/complete-order-flow-trading-system
3. Fabio's World Class Edge course overview and 12-lesson outline:
   https://worldclassedge.app/student-area/the-complete-order-flow/intro
4. Fabio's own video, "The Only Orderflow Guide You'll Ever Need" (Fabervaale ENG, 41:04, published 2026-02-11), with YouTube auto-captions retrieved through a third-party transcript page:
   https://www.youtube.com/watch?v=Pz8f0wWW12M
   https://aivideotranscript.com/video/the-only-orderflow-guide-you-ll-ever-need-Pz8f0wWW12M
   The video is primary; the transcript is auto-generated and may contain caption errors.
5. Secondary structured notes of Fabio's "if I started from zero" video:
   https://thetrademethod.com/auction-market-theory.html
   Use as a locator/interpretation aid, not as primary authority.
6. Fabio-authored video, "The Simplest Orderflow Trading Model" (Fabervaale ENG, 24:45, published 2026-02-17):
   https://www.youtube.com/watch?v=cUTsoU-15Tc
   English auto-caption mirror:
   https://aivideotranscript.com/video/the-simplest-orderflow-trading-model-cUTsoU-15Tc
   Transcript is auto-generated and has not been manually checked against the original audio/chart.

## Critical correction: Fabio does not teach one undifferentiated order-flow strategy
The public materials describe distinct market regimes and execution approaches. They must not be merged into one signal.

### A. Intraday drift / trend-following model (IQCapital interview)
- Direction: value-area migration and delta should point in the same direction; Fabio says value area associated with delta is especially important.
- Confirmation: aggression must make progress; absorption/rejection and big trades provide context; NASDAQ Effort is a proprietary additional confirmation.
- Location: use relevant pressure/absorption areas and profile levels. For a buy, the profile of the impulse A-to-B is used to identify the delta peak and value-area low; entry is on a test of the big trade. The transcript also describes reloading after price returns inside the area.
- Management: trail below the last aggression; he describes risk-to-zero after an absorption/second box and trailing through subsequent boxes. The exact chart/box configuration is not recoverable from the transcript alone.
- No partial profit-taking in this NQ model; Fabio says he tested partials and they reduced gains disproportionately.
- Regime weakness: choppy/consolidating conditions. The model is intended to ride directional drift; do not assume it works on ES or other instruments. Fabio explicitly says he had tested this model only on Nasdaq.
- Validation claim: Fabio says he used at least three years for validation and three months out of sample. This is his statement, not independently verified project data.
- Automation caveat: Fabio says full automation misses discretionary refinement of risk and position management. Treat an automated clone as a proxy until proven otherwise.

### B. Aggressive scalping / candle-profile model (IQCapital interview)
- Reads who dominates each candle using the candle's value-area migration and delta.
- In the example, he skips a candle when value shifts lower but the candle is green; he waits for a red candle and lower value migration before taking the short. Directional candle, delta and value migration must not conflict.
- The model aims at repeated 1:1 trades in the direction of the main daily drift; sometimes 1:2 when absorption is visible.
- Stop is placed beyond the relevant value area in the examples. Exact formula/entry price and all invalidation cases are not fully specified.
- After a take profit, wait for the market to realign before taking another trade. The example allows multiple sequential trades but does not provide a universal numeric trade cap.
- This is a distinct scalp model, not the longer drift-trailing model. Do not impose one model's exits on the other.

### C. Mean-reversion model for balance
- Fabio describes a separate mean-reversion setup during consolidation: work from a relevant balance edge, require opposing aggression/absorption or failure to progress, then seek the return/reload.
- Exact wall selection, stop and target are not fully specified in the primary IQCapital transcript. Secondary notes suggest wall-to-wall 1:1.5-1:2, but keep that as unverified until the original lesson is reviewed.
- Do not run this model when the market has accepted value outside the balance against the intended direction.

### D. Profile framing and IVB daily bias (WCE course)
The official WCE outline identifies Profile Framing for regime classification and IVB (Initial Volume Breakout) as part of daily bias. It separately lists the follow-up lesson for Big Trades and NASDAQ Effort, Candle Profile, and Live Charting with tape speed and delta-profile accumulation zones.
- Current code does not implement IVB.
- Fabio's own Orderflow Guide states a 68% value-area target, defines POC as the highest-volume price, and describes balance inside value versus out-of-balance acceptance beyond VAH/VAL.
- He says his US-index profile uses the New York cash session; the video walkthrough examines roughly two months of NQ profiles, merges overlapping daily profiles, and describes LVN rebalancing, failed auctions/hooks and P-shape profiles. These are source-described concepts, not yet a complete deterministic rule set.
- The public video does not specify a fully mechanical profile-merge threshold, P-shape formula, LVN significance threshold, or IVB opening-range/volume-confirmation formula. Do not invent them.
- Current executed-tick inventory remains one NQ/ES session, insufficient for multi-session framing or statistical validation.

## Tool-to-source mapping
| Source concept | Current project tool | Fidelity | Limitation |
|---|---|---|---|
| Executed bid/ask delta | fabio_executed_footprint.py | Direct observable from provided prints | One day, NQZ6/ESZ6 only |
| Candle profile 1m/5m | fabio_executed_footprint.py | Price-level executed volume, delta and per-candle buy/sell delta peaks | 68% value-area target is source-described; exact expansion/tie-break algorithm remains an engineering convention |
| CVD and VWAP | fabio_executed_footprint.py | Computed from prints | One day only |
| Impulse A-to-B profile | fabio_anchored_profiles.py | Available when A/B times are explicitly supplied | Current reports use session cutoffs, not trader-adjudicated impulse legs |
| Delta peak | fabio_anchored_profiles.py | Per-price maximum/minimum executed delta | Does not identify a trader or passive order |
| Tape speed | fabio_anchored_profiles.py | Trade activity aggregated by second | Feed receipt timestamps; no exchange latency |
| Big trades | Max print size | Weak proxy only | No MBO/participant identity; not a proprietary Big Trades definition |
| Absorption | Effort/result descriptors | Proxy only | Trade prints alone cannot prove resting passive absorption |
| NASDAQ Effort | Not implemented | Missing | Proprietary formula/inputs unavailable |
| IVB | Not implemented | Missing | Course lesson details not extracted |
| Profile Framing | Developing profile tools only | Partial | One tick session cannot establish weekly/composite regime |
| 40-range chart / box trailing | Not implemented | Missing/ambiguous | Exact chart configuration needs lesson/source review |

## Data and backtest gate
Current project tick evidence:
- NQZ6 and ESZ6, one date only: 2026-11-09.
- NQ RTH: 526,348 contracts, 390/390 minutes with prints.
- ES RTH: 1,444,967 contracts, 390/390 minutes with prints.
- No BBO, MBP, MBO, queue data, or proprietary NASDAQ Effort.
- 132 days of MNQ/NQ/ES OHLCV do not create 132 days of delta/footprint data.
- The source video states Fabio tested the drift model on Nasdaq, not ES. ES data is comparative context only; do not pool it as strategy samples.
- Do not claim the Fabio model has been backtested until the necessary features, exact rules and multi-session order-flow data exist.

## Project decisions
1. Keep drift, aggressive scalping, and mean-reversion models separate.
2. Do not label OHLCV proxies as Fabio's actual strategy.
3. Do not invent NASDAQ Effort, IVB, MBO identity, absorption, or range-box parameters.
4. Use one-day ticks only for feature and causality tests, not expectancy or P&L.
5. Do not claim full automation is faithful; the source itself warns of discretionary risk management.
6. No real-money trading. No paid data acquisition without explicit authorization.


## One-day candle-profile alignment diagnostic (2026-12-01)
A new descriptive audit compares the source-described relationship between candle
value migration, candle direction and executed delta. On 2026-11-09 NQZ6, the
strict engineering condition (POC, VAL and VAH all migrate in one direction and
that direction matches both candle close-open direction and delta) appeared in
204/390 one-minute bars and 41/78 five-minute bars, matching the machine-readable
audit report. The previously documented 206/390 and 40/78 figures were a
transcription error and are superseded by the report. It also counted 70/390 and
12/78 value-area/candle direction conflicts. These are bar descriptors, not trades,
win rate, P&L, or proof of a source threshold. See
fabio_candle_profile_alignment.py and
reports/fabio_candle_profile_alignment_2026-12-01.json.


## Additional primary-source extraction — Fabio's Orderflow Guide (2026-12-01)

Primary video: https://www.youtube.com/watch?v=Pz8f0wWW12M
Transcript page: https://aivideotranscript.com/video/the-only-orderflow-guide-you-ll-ever-need-Pz8f0wWW12M
The transcript page identifies 6,606 words of YouTube auto-generated captions. It is a transcript of Fabio's own video, but the captions are not manually corrected.

### Source-supported observations

- **Value area:** Fabio describes the value area as approximately 68% of the profile's executed volume and POC as the price with the maximum transactions (19:46–20:44). The project now uses 0.68 as the target fraction. The exact expansion algorithm and tie-break convention are still engineering choices, not source-confirmed.
- **Regime:** high transaction density and acceptance inside value correspond to balance; he describes fading the top/bottom with order-flow confirmation. Acceptance of both price and volume outside VAH/VAL marks out-of-balance conditions and potential trend development (21:28–22:02).
- **LVN:** low-volume areas are described as inefficient delivery zones that may be revisited/rebalanced before continuation (22:02–23:59). No numerical LVN threshold is supplied.
- **Failed auction / hook:** a break attempt that fails and returns inside value can trap traders; Fabio discusses using order flow to confirm the rejection (25:18–26:45).
- **P-shape:** he associates an upside P-shaped profile and cash-session close near the upper area with possible directional continuation the next day (26:45–27:52). This is a qualitative chart interpretation, not a defined numeric classifier.
- **Cash-session framing:** Fabio says he uses the New York cash-session profile for US indices and does not normally add London to that profile based on his own statistical validation claim (28:51–29:30).
- **Multi-day narrative:** the video walks through approximately two months of NQ profiles, including merging overlapping sessions, marking a warning after repeated upper rejection and lower POC/value, then waiting for further rejection and a break of prior value before treating the move as confirmed (29:30–37:02).
- **Execution confirmation:** at pre-qualified areas he combines profile context with large executed market orders, delta and effort/result. Heavy aggression without price progress is described as absorption; strong aggression rewarded by candle close is an initiative auction; declining volume while price extends is exhaustion (11:19–18:48; 37:02–40:47).
- **Management:** the video shows example-specific risk-free movement and trailing behind new aggression. It does not provide one universal numeric stop, trailing distance, or large-trade threshold.

### Engineering changes

- VALUE_AREA_FRACTION is now 0.68, matching the source-stated target.
- fabio_profile_framing.py builds daily cash-session profiles and explicit composites from dated-contract executed prints, reports raw profile migration/overlap descriptors, and deliberately leaves bias/regime adjudication manual.
- The current one-session inventory cannot validate a two-month profile narrative. The profile-framing report therefore remains blocked for multi-day migration.
- No IVB entry, stop, target, or volume threshold has been inferred from this video.


### IVB source boundary — do not substitute third-party mechanical readings

The official World Class Edge outline lists two separate lessons, "Probability related to the IVB" and "Probability related to the IVB (Part II)"; the second description says big trades and NASDAQ Effort add a confirmation layer after profile framing and IVB establish bias. The public outline does not expose the exact lesson rules.

IDFX has published three price-only mechanical readings (long-only protocol, two-way breakout, and retest). IDFX explicitly describes them as its own mechanical reading of public material, not Fabio's code, and says the volume/order-flow confirmation is not included. These variants are therefore excluded from the Fabio source-faithful implementation and must not be relabeled as Fabio's full IVB.

No IVB opening-range parameters, entry trigger, stop, target, or volume threshold has been coded from that third-party study.


## Regime-change source and independent sample check (2026-12-01)

Additional public masterclass segment: https://www.youtube.com/watch?v=6YL1feeJf80
Auto-caption transcript: https://prepublish.ai/youtube-transcript/6YL1feeJf80

In the segment on model validation and regime change, Fabio describes the IVB/volatility-breakout family as materially weaker in 2026 than in the prior five years, citing roughly half the volatility in the recent four-month period and Nasdaq sessions rotating around the same area. He also says the quantitative strategy remained profitable but was not performing like prior years. He emphasizes validating an idea, checking costs/unseen data, and not treating one trader as one strategy. The auto-captions transcribe "IBB" and "IVB" inconsistently; the official WCE course outline uses IVB, so the audio should be checked before treating the abbreviation as definitive.

### Independent sample check — context only, not a Fabio backtest

The project added fabio_regime_context_audit.py using the public MultiAlphas NQ 1-minute OHLCV sample, 132 sessions from 2026-05-26 to 2026-11-25. The sample covers only 09:30-11:30 ET, not the full cash session.

- Earlier comparison period: 44 sessions, 2026-05-26 to 2026-07-24.
- Later comparison period: 88 sessions, 2026-07-27 to 2026-11-25.
- Median two-hour range as a percentage of open: later/earlier ratio 0.829; descriptive bootstrap 95% interval 0.644–1.040. The interval includes 1.
- Median two-hour realized volatility: later/earlier ratio 0.792; descriptive bootstrap 95% interval 0.689–0.923.
- Median directional efficiency ratio: 1.253; interval 0.892–1.636, so this sample does not establish a change in directional efficiency.

This limited sample suggests approximately 21% lower realized volatility in the later period's first two hours, not a 50% reduction. It cannot test the full-session rotation claim because the data ends at 11:30 ET. It is OHLCV, not executed volume-at-price, footprint or delta. The comparison split is descriptive and post-hoc. No IVB rules, strategy filters, entries, exits, or P&L are generated. The report is context only and must not be used to promote a regime filter or explain away the proxy losses.


The transcript does not define the statistic behind "half the volatility." The project audit uses its own unannualized first-two-hour realized-volatility measure (square root of summed squared one-minute log returns) plus high-low range. It is not a numerical reproduction of Fabio's statistic.


## Official WCE curriculum distinction: ORB is not a substitute for IVB (2026-12-01)

The official World Class Edge course page lists separate lessons:
- "How to use the ORB to take an advantage of the first minute of the session" (11:34).
- "Profile Framing" (12:49).
- "Probability related to the IVB" (9:25).
- "Probability related to the IVB (Part II)" (8:44).
- The IVB Part I description says Fabio combines IVB with Profile Framing for a
  complete intraday-bias framework and describes the original ORB as good but
  incomplete.
- The IVB Part II description places Big Trades and NASDAQ Effort as a final
  confirmation layer after Profile Framing and IVB have set the bias.

Source: Fabio's official World Class Edge course outline:
https://worldclassedge.app/student-area/the-complete-order-flow/intro

Implementation consequence:
- Do not assume that an ORB opening-range parameter, entry, stop or target is an
  IVB rule.
- Do not import third-party price-only IVB mechanics as Fabio's source-faithful model.
- Keep ORB, Profile Framing, IVB, Big Trades/NASDAQ Effort and execution as separate
  source-extraction units until the lesson videos are reviewed.
- The public course outline is only curriculum metadata and short descriptions. It
  does not expose the exact IVB range construction, acceptance criteria, trigger,
  invalidation, stop, target or NASDAQ Effort formula. Those remain pending.


## Multi-day Profile Framing extraction - manual sequence, not a numeric classifier

The auto-caption transcript of Fabio's own Orderflow Guide provides additional
multi-day examples. These observations refine the review checklist but do not
supply a deterministic algorithm:

- **Initial reference / neutral:** at 29:30 he starts with a value area and treats
  it as neutral until subsequent sessions show acceptance and directional structure.
- **Higher acceptance / P-shape:** at 30:14 he describes a higher POC, higher
  value-area placement and downside rejection as bullish context. At 26:45 he
  associates a P-shaped profile and a cash-session close near the upper area with
  possible next-session directional continuation. This is qualitative, not a
  formula for detecting a P-shape.
- **Merge decision:** at 31:12 he explicitly merges two daily profiles when their
  value overlaps at the same price area, interpreting the combined distribution
  as a multi-day balance. At 32:10 he also merges three profiles at a shared
  horizontal value area. No numeric overlap percentage or automatic merge rule
  is provided.
- **Early distribution warning:** at 32:58 he describes two days rejecting the
  upper area while POC and value move lower, even without exact value-area
  matching. He treats that as a warning to monitor, not yet as final confirmation.
- **Trend confirmation:** at 33:57 he describes a third rejection and a break of
  the prior balance's value-area low as the confirmation that the market is
  leaving the balance and trending. This is an example sequence, not a universal
  three-day mechanical threshold.
- **Indecision / auction shift:** at 34:36 he uses a different color for an
  indecision profile and distinguishes a later strong P-shape. At 35:07 he also
  corrects his own label from indecision to an auction change, reinforcing that
  these chart labels require human interpretation.
- **Rejection / hook:** at 25:18 and 27:16 he describes a failed break that returns
  inside value as a hook/fakeout and uses order flow to judge the rejection.

Source: Fabio's video "The Only Orderflow Guide You'll Ever Need"
https://www.youtube.com/watch?v=Pz8f0wWW12M
Auto-caption transcript (third-party transcription; verify chart/audio before
using any disputed visual detail):
https://aivideotranscript.com/video/the-only-orderflow-guide-you-ll-ever-need-Pz8f0wWW12M

Engineering consequence:
- The project now has fabio_profile_framing_review.py, which creates a
  source-linked manual review packet from measured daily profiles.
- It prepopulates only measured facts and timestamped source prompts. Regime,
  P/b/D shape, profile merging, POC/value migration, repeated rejection, LVNs,
  hooks and bias remain pending human review.
- The review validator rejects an adjudicated label without chart evidence and
  reviewer notes. It does not generate signals, P&L or live permissions.
- The current one-session dataset cannot demonstrate any of the multi-day
  sequences above. The packet therefore contains one pending NQZ6 session only.

## IVB original variants - partial clarification 2026-12-03

See METHODOLOGY_IVB_ORIGINAL_VARIANTS_2026-12-03.md for timestamped source review, public visual evidence and signed-sample contrast. Model 1 uses the initial range and volume-profile reload location with example VAL invalidation. Model 2 adds active order-flow confirmation on breakout/retest or momentum. Statistical protection is the first intended destination in the public replay, not a mechanically inferred stop. Neutral range mean reversion remains separate. Do not set a candle duration, band boundary, exact trigger, short mirror or protection/projection formula from these incomplete examples. No new validated trade.


## Official tool documentation and new options/GEX method family (2026-12-03)

See `FABIO_OFFICIAL_TOOL_SPECIFICATION_2026-12-03.md` and `reports/fabio_official_tool_source_audit_2026-12-03.json`. Official DeepCharts Help Center pages now confirm the published chart types and settings for Deep-M IVB, Deep-M Effort (NQ), Big Trades/Deep Trades, Speed of Tape, Deep Print, Deep Profile, CVD, Linear Regression and Option Dynamic Walls. This closes documentation gaps about what the tools expose, but not proprietary formulas or Fabio's complete execution rules.

A separate DeepCharts live stream featuring Fabio on 2026-11-25 (`https://www.youtube.com/watch?v=Ft0UiVoCXwc`) now has a recovered 41:06 Spanish auto-translated caption track. See `FABIO_DEEP_TRADES_REVERSAL_PRIMARY_REVIEW_2026-12-03.md` for timestamped findings. Fabio explicitly separates trigger from full model: bias, position management and trigger are distinct layers. His three steps are (1) CBOE options-flow/GEX/Dynamic Wall bias, (2) an automatically filtered level, and (3) Deep Trades Reversal confirmation read with Linear Regression. The live NQ example uses 80 Range and Linear Regression length 50; he says the study auto-adjusts on 80 Range. He rejects counter-bias signals and describes waiting for a regression flip/retest when that confirmation is missing. Fabio attributes granular Deep Trades data to CME and options flow to CBOE. This remains a separate options/GEX timing model; do not merge it with futures drift, candle-profile scalp, balance mean-reversion or IVB. The caption track is auto-translated; original English audio/chart review, exact GEX variant/mapping, proprietary DTR formula, regression input/timeframe and exact entry/management remain open.

The vendor's Linear Regression documentation lists 21 periods as the default length; this is not evidence that Fabio used 21 in the Nov 25 demonstration. The vendor's Deep-M Effort documentation specifies 40 Range and NQ-only, pre-optimized use; it does not disclose the calculation or moving-average values. The IVB vendor page lists 15/30/60 minute opening-range options (30 recommended), protection/projection outputs and optional reaction zones, but no proprietary probability formula.


### IQCapital interview - exact management and regime clarifications (2026-12-03)

The full available auto-caption transcript of Fabio's 2026-08-19 IQCapital interview has now been reviewed through the management section (`https://prepublish.ai/youtube-transcript/HUYBdYnXUNc`). It clarifies that a two-sided absorption opening is a balanced "cage" and that he prefers a directional auction outside value before engaging directionally. The drift model uses value-area migration with delta and NASDAQ Effort aligned; it can trail below last aggression and reload on a return inside the area. In the Nasdaq box example, the second box moves the stop to risk-free and each subsequent box advances the trail below the prior box; Fabio says he tested partial profits and they disproportionately reduced gains in this Nasdaq model. Exact box geometry and stop price remain chart-dependent.

The same interview separates candle-profile scalping (per-candle value migration/direction, generally 1:1 and sometimes 1:2 with absorption; skip candle/value conflicts) from the longer intraday drift model. It describes balance mean reversion as requiring opposing aggression/absorption or failure to progress. Fabio says he tested the drift model on Nasdaq only and warns that correlated markets can have different microstructure. The stated multi-year validation process is his claim, not independently verified here.


### Additional Fabio-authored models recovered (2026-12-03)

- **Deep Effort / My Signature Orderflow Model** (https://www.youtube.com/watch?v=Khgj5q1-ln8; transcript https://aivideotranscript.com/video/my-signature-orderflow-model-Khgj5q1-ln8): separate VSA effort/result trigger model. Heavy volume with little price progress suggests absorption; low effort with strong result suggests path of least resistance. Pair trigger/retest areas with Profile Framing or IVB bias, skip countertrend/unfilled/late setups. This video shows partial profit plus runner, unlike the separate longer Nasdaq drift model's no-partials/two-box trail. Do not merge the two management plans.
- **Five structural edges** (https://www.youtube.com/watch?v=StaphlRH8NQ): PAAD, IVB, politician-disclosure tracking, option premium harvesting/VRP, and Bitcoin MVRV accumulation. This is a broad high-level portfolio overview, not a detailed NQ execution method.
- **Risk protocols** (https://www.youtube.com/watch?v=LQvv5xgy_ik): hedge-fund, prop, competition and personal-account risk frameworks are explicitly different. Example risk/reward and percentage values are contextual to those environments and must not be promoted into one universal setting.
- **Deep Frame Engine** (https://www.youtube.com/watch?v=rqNVsUcgroU): vendor presentation featuring Fabio; the public full transcript/manual is still unavailable. Secondary product descriptions suggest statistical profile framing/session persistence, but the definitions are not source-verified.


## Deep Frame Engine ? official vendor-post clarification (2026-12-03)

DeepCharts official post: https://es.linkedin.com/posts/deepcharts_deep-frame-engine-activity-7529500412362760192-tduT. The vendor says Deep Frame Engine plots per-level session-touch probabilities calculated from more than five years of Nasdaq tick-by-tick data and updated weekly; it also measures directional-bias persistence/average consecutive-session streak (RTH long example: 3.3 sessions). Around 50% statistical separation it draws no levels; the vendor says such sessions are often lateral. It explicitly calls the levels historical probabilities, not predictions, and recommends combining them with VWAP, Dynamic Walls, GEX or delta. See `FABIO_DEEP_FRAME_ENGINE_OFFICIAL_SOURCE_REVIEW_2026-12-03.md`. Exact profile formula, touch/hold/streak definitions, calibration and sample windows remain unpublished. A secondary capture guide reports 70-76% hold rates and 3.3-4.1 streaks over about 60 sessions; these are not official calculation documentation or trade win rates.


## ES cash-session profile extension - 2026-12-04

The causal developing-profile and auction-vs-prior-value measurement now supports a separate ESZ6 contract, in addition to the existing NQZ6 sample. ES is used here only for generic US-index profile observation. Fabio explicitly describes his intraday drift model as Nasdaq-tested; this ES result does not extend that model. The 2026-11-09 ES session yields 78 five-minute profile rows and 77 causal auction intervals. 38 interval closes were above prior developing value and 39 inside; volume/delta partitions reconcile and no acceptance/regime labels are assigned. One date per instrument cannot validate the source's multi-day profile narrative or define a numeric acceptance threshold. See FABIO_ES_AUCTION_PROFILE_OBSERVATION_2026-12-04.md.


## Candle Profile source-bounded implementation update - 2026-12-04

The 2026-08-19 IQCapital interview distinguishes aggressive candle-profile scalping from the longer intraday drift model. The worked example explicitly skips a candle when value shifts lower but the candle is green, then waits for a red candle with lower value migration. Directional candle, delta and value migration must not conflict; no numeric delta-magnitude threshold is specified. The new NQ-only audit reports three-way value-area/candle/delta alignment as a manual-review candidate, records POC context separately, and does not generate entries. The one-day 2026-11-09 sample yields 208 candidates/389 comparable pairs at 1m and 41/77 at 5m. Independent sessions, original chart adjudication, exact settings, entry timing and stop geometry remain open. See FABIO_CANDLE_PROFILE_SCALP_REVIEW_2026-12-04.md.


## ORB / IVB close-acceptance diagnostic - 2026-12-04

The ORB path audit separates the first strict range-breakout print, the first immediate range-edge return, a completed one-minute close outside the frozen range, and a subsequent edge return after that close becomes available. The completed 1m close is an engineering proxy only, not a source-confirmed Fabio candle duration or acceptance rule. On one NQZ6 2026-11-09 session, the 15m range had no post-close return by 11:00 ET; 30m returned 7.4s after availability; 60m returned 93.136s after. All immediate returns occurred before close availability. Do not call any of these qualified retests or trade signals. Exact IVB Protection/Ext.Avg/Ext.Std-1 calculations, Model 1 reload band and Model 2 confirmation thresholds remain undisclosed. See FABIO_ORB_IVB_PATH_AUDIT_2026-12-04.md.

## IVB Model 1 VAL-to-POC bullish reload interval - 2026-12-04

Fabervaale ENG's 2026-02-17 auto-caption transcript describes the bullish Model 1 reload region between VAL and POC, with acceptance/candle close below VAL as an example invalidation. The audit records the first post-breakout trade print inside the inclusive VAL-to-POC interval and the first completed 1m close below VAL as a timeframe-unspecified proxy. In the one NQZ6 2026-11-09 sample, neither event occurs for 15m, 30m or 60m ranges by 11:00 ET. The measured intervals are 27457.00-27540.00, 27481.25-27540.00 and 27602.25-27761.50 respectively. The local 68% value-area fraction is not confirmed as Fabio's setting; no tick tolerance, short-side symmetry or source candle duration is inferred. See reports/fabio_orb_ivb_source_reconciliation_2026-12-04.json and FABIO_ORB_IVB_PATH_AUDIT_2026-12-04.md.


## Deep Effort bid/ask reward diagnostic - 2026-12-04

Fabervaale ENG's 2026-02-21 My Signature Orderflow Model video describes effort/result: volume is effort and price is result; heavy effort with weak result can indicate a potential absorption/decision area, while low effort with strong result suggests path of least resistance. It also describes equal buyer/seller effort with asymmetric result (one side rewarded, the other absorbed), pre-framed POI retests, daily Profile Framing/IVB bias gating, skipping counter-bias/unfilled/late setups, and an opposing area as contextual exhaustion/profit-taking information. The proprietary script adds order granularity; executed bid/ask totals alone cannot reproduce it or prove passive absorption.

The new helper reports side reward asymmetry only as a caller-thresholded candidate. The one-day NQZ6 2026-11-09 study uses reconstructed 40-tick high-low spans, not vendor 40 Range bars; it has no MBO or manual POI/bias labels. No numeric thresholds, passive absorption or exhaustion classifier are source-confirmed. See FABIO_DEEP_EFFORT_SIDE_EFFORT_STUDY_2026-12-04.md.


## NASDAQ Effort / Deep-M Effort alias boundary - 2026-12-04

The IQCapital interview names NASDAQ Effort as an additional confirmation for the Nasdaq drift model. The official DeepCharts product is titled Deep-M Effort (NQ) and is a proprietary NQ 40 Range study with purple downside/green upside zones, dynamic MA and sound/message alerts on directional-bias changes. The separate My Signature Orderflow Model describes Deep Effort with granular orderflow. No source proves these names are aliases or versions of the same tool. Keep them separate. Do not substitute the current 40-tick span or VSA proxy for any of them. Formula, MA values, zone lifecycle and alert thresholds remain unavailable. See FABIO_NASDAQ_EFFORT_NAME_RECONCILIATION_2026-12-04.md.
