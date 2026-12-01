# Strategy fidelity correction - 2026-12-01

## Fede B-2026

### Implemented now
- Day-28 path gate in fede_ifvg_path_gate.py.
- Requires a manually selected current price and liquidity target.
- Counts only FVGs already formed by the decision cutoff and geometrically between current price and target.
- If a timeframe has multiple FVGs, it requests a timeframe change.
- Exactly one path FVG is not enough: a human must confirm visual clarity.
- If more than one timeframe passes, the system requires manual timeframe selection.
- Its verdict can be copied into B2026Evidence.single_clear_fvg_on_path; pending review remains unknown.

### Still blocked
- 423 candidate rows, zero ready execution specifications and zero replayed scenarios.
- Daily Bias, sweep, POI, liquidity target and chart clarity still require source-linked adjudication.
- Model 3 remains manual-review-only.
- This work does not create a trade signal or P&L.

## Fabio Valentini

### Source-derived separation
The model is now documented as distinct approaches:
1. Intraday drift / trend following.
2. Aggressive scalping from candle-profile value migration and delta.
3. Mean reversion in balance.
4. Profile Framing / IVB daily bias.

Sources used:
- IQCapital interview with Fabio, 2026-08-19, YouTube captions:
  https://www.youtube.com/watch?v=HUYBdYnXUNc
  https://prepublish.ai/youtube-transcript/HUYBdYnXUNc
- Fabio's Chart Academy course overview:
  https://www.chartacademy.com/masterclass/complete-order-flow-trading-system
- Fabio's World Class Edge course outline:
  https://worldclassedge.app/student-area/the-complete-order-flow/intro
- Secondary structured notes for his Auction Market Theory video:
  https://thetrademethod.com/auction-market-theory.html

The video transcript says the drift method uses value migration and delta together, with big trades, absorption and proprietary NASDAQ Effort as further confirmation. It also describes separate aggressive 1:1 scalping from candle value migration, and a distinct mean-reversion setup. The transcript states Fabio tested the newer drift model on Nasdaq, and warns that discretionary management is difficult to automate.

### New implementation and diagnostics
- Candle aggregates now preserve OHLC from the actual executed prints, in addition to volume, bid/ask, delta, CVD, VWAP and per-price footprint.
- Per-candle buy/sell delta peaks are included.
- Anchored profiles now expose the strongest positive and negative delta price levels when an explicit time interval is supplied.
- The new alignment audit counts source-described value migration + candle direction + delta agreement, without creating trades.

One-day NQZ6 results for 2026-11-09:
- 1m: 206/390 bars meet the strict three-way alignment descriptor; 70 have value-area/candle direction conflict.
- 5m: 40/78 meet the descriptor; 12 have conflict.

These are descriptive bar counts, not trades, win rate, expectancy or P&L. The 70% value-area expansion is an engineering convention, not verified as Fabio's exact calculation.

### Still blocked
- Only one date of executed NQ/ES ticks.
- No BBO/MBP/MBO or queue identity data.
- No proprietary NASDAQ Effort.
- IVB details have not been extracted from the lesson video.
- Weekly/composite Profile Framing cannot be validated from one tick session.
- Exact range-box settings and full discretionary trailing rules remain unresolved.
- No pooling ES data into Fabio's NQ model.

## Mixed model
Blocked until Fede and Fabio are separately validated. Combining incomplete components would hide the source of errors.

## Test and safety status
- 74 targeted tests pass across Fede's candidate/IFVG path and Fabio's executed-profile pipeline.
- Backtesting eligibility remains false for Fede, Fabio and Mixed.
- No real-money execution is authorized.
- No paid data was acquired.



## Fabio — profile framing source correction (2026-12-01)

A further primary video was reviewed: Fabio's own "The Only Orderflow Guide You'll Ever Need" (41:04), using YouTube auto-generated captions. It states a 68% value-area target, explains balance/out-of-balance acceptance, LVN rebalancing, failed auctions/hooks, P-shape profiles, New York cash-session framing and a two-month NQ profile walkthrough. The transcript does not define all numeric thresholds or IVB execution rules.

The code's value-area target was corrected from 70% to 68%. The expansion/tie-break algorithm remains explicitly classified as an engineering convention. A new fabio_profile_framing.py module now builds daily cash-session profiles and explicit composites from actual dated-contract prints, calculates raw POC/VAL/VAH shifts and overlap, and never emits an automatic bias or trade. With only one NQ tick session currently available, multi-session framing remains blocked. The module's tests use synthetic data only to verify calculations and causality.


The separate IDFX price-only IVB interpretations are not imported as Fabio's model: IDFX itself labels them its own mechanical reading and excludes the volume/order-flow confirmation. The official WCE outline identifies the IVB and a separate big-trades/NASDAQ Effort lesson, but the public outline does not expose their exact rules.


## Fabio — regime-change context (2026-12-01)

A public World Class Edge masterclass segment says volatility-breakout/IVB models were materially weaker in 2026 amid reduced volatility and more rotational Nasdaq sessions, while the speaker describes the model as still profitable but less effective than before. The transcript's acronym is inconsistent (IBB/IVB), so the audio should be checked. This is a regime-context statement, not a numeric rule for the project.

A separate 132-session NQ OHLCV audit compared 44 earlier sessions with 88 later sessions, using only 09:30-11:30 ET data. Later median realized volatility was 0.792x earlier (descriptive bootstrap interval 0.689–0.923); median range percentage was 0.829x (interval 0.644–1.040, including 1). This supports some first-two-hour volatility compression in the sample, not a 50% reduction and not a full-session conclusion. It is not a Fabio strategy backtest and is not used as a filter. See fabio_regime_context_audit.py and reports/fabio_regime_context_132_2026-12-01.json.


The transcript does not define how Fabio measured the stated volatility reduction. The audit's realized-volatility calculation is a project-defined, unannualized 09:30-11:30 ET metric; it is not a reproduction of Fabio's statistic.
