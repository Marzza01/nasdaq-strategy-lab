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
4. Secondary structured notes of Fabio's "if I started from zero" video:
   https://thetrademethod.com/auction-market-theory.html
   Use as a locator/interpretation aid, not as primary authority.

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
- Profile framing requires reliable composite/weekly/daily profiles; current executed-tick sample is one day only.
- The precise IVB calculation and opening range definitions have not yet been extracted from the lesson videos. Do not invent them.

## Tool-to-source mapping
| Source concept | Current project tool | Fidelity | Limitation |
|---|---|---|---|
| Executed bid/ask delta | fabio_executed_footprint.py | Direct observable from provided prints | One day, NQZ6/ESZ6 only |
| Candle profile 1m/5m | fabio_executed_footprint.py | Price-level executed volume, delta and per-candle buy/sell delta peaks | 70% value-area expansion is an engineering convention |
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
206/390 one-minute bars and 40/78 five-minute bars. It also counted 70/390 and
12/78 value-area/candle direction conflicts. These are bar descriptors, not trades,
win rate, P&L, or proof of a source threshold. See
fabio_candle_profile_alignment.py and
reports/fabio_candle_profile_alignment_2026-12-01.json.
