# Fede 2026 - neutral NQ/ES swing-reference SMT audit

Date: 2026-11-29

## Objective

Investigate a missing technical component before considering any SMT filter for the B-2026 candidate: how one-sided breaks of NQ and ES swing references behave when the references are confirmed causally. This is a structural diagnostic, not a strategy, trade list, or profitability test.

The official source material says SMT is fractal, uses NQ as the traded market and ES as confirmation, and that a relevant protected high/low matters. It does not define a mechanical pivot width or a complete NQ/ES bullish/bearish mapping. Those details remain unresolved; this report deliberately does not invent them.

Primary source trail:
- FEDE_PRIMARY_RULEBOOK_2026-11-28.md, section 3 (SMT, Day 26).
- FEDE_PRIMARY_VIDEO_RULE_AUDIT_2026-11-29.md, especially 13:29-13:53 (top-down), 14:02-14:26 (example sweep), and the unresolved source questions.
- Official strategy video: https://www.youtube.com/watch?v=IzV6U0RjU7k
- The caption transcript is automatic speech recognition and has not been human-verified.

## Data and integrity

132 trading dates, 2026-05-26 through 2026-11-25, with the full-session ES/NQ derived bars.

| Timeframe | Aligned usable rows | Dates | Contiguous segments | Treatment |
|---|---:|---:|---:|---|
| 1m | 181,432 | 132 | 140 | Prebuilt exact NQ/ES timestamp intersection; 8 gap splits |
| 5m | 36,280 | 132 | 140 | Excluded 1 incomplete NQ bar and 7 incomplete ES bars; dropped 1 remaining unmatched timestamp |
| 15m | 12,088 | 132 | 140 | Excluded 1 incomplete NQ bar and 7 incomplete ES bars; dropped 1 remaining unmatched timestamp |

No forward-fill, interpolation or synthetic bars are used. Every gap starts a new segment, and each trading date is scanned separately. The Asia and NY AM counts below refer to event availability at the close of the sweep bar, using New York DST-aware windows 08:00-09:30 and 09:30-11:00.

## Candidate construction

- For each market and timeframe, a pivot is a strict unique local high/low against the selected number of bars to its left and right. Tied extremes are ignored.
- A pivot becomes available only after the rightmost confirmation bar closes. A sweep bar can only use pivots confirmed before that bar begins.
- A divergence candidate is recorded when exactly one of NQ/ES breaks its own latest confirmed pivot on the same side (both lows or both highs). Simultaneous same-side breaks are not SMT divergence.
- A bar that breaks both high and low references, or creates cross-side breaks between markets, is excluded as intrabar-order ambiguous.
- Events are deduplicated by swept market, side and the pair of reference pivots.
- Wick breach is the event criterion; close-beyond status is stored separately. Availability is timestamped at the end of the sweep bar.
- Left/right widths 2, 3 and 5 are sensitivity probes only. They are not Fede rules and are not selected by performance.

## Results - structural events inside the two 2026 windows

| TF | Pivot L/R | One-sided events | Mean per 132 sessions | Asia | NY AM | Reference pivots within 15m | Reference gap >60m |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1m | 2/2 | 3,194 | 24.20 | 1,598 | 1,596 | 94.3% | 0.0% |
| 1m | 3/3 | 2,485 | 18.83 | 1,232 | 1,253 | 86.4% | 0.0% |
| 1m | 5/5 | 1,724 | 13.06 | 840 | 884 | 72.2% | 1.0% |
| 5m | 2/2 | 598 | 4.53 | 288 | 310 | 55.4% | 5.9% |
| 5m | 3/3 | 470 | 3.56 | 221 | 249 | 48.1% | 15.3% |
| 5m | 5/5 | 374 | 2.83 | 173 | 201 | 52.1% | 27.0% |
| 15m | 2/2 | 199 | 1.51 | 108 | 91 | 55.8% | 30.7% |
| 15m | 3/3 | 165 | 1.25 | 96 | 69 | 51.5% | 36.4% |
| 15m | 5/5 | 122 | 0.92 | 60 | 62 | 53.3% | 37.7% |

These are raw candidate divergence events, not trades or expected trading frequency. The bar-observation counters in the JSON include repeated bars while a price remains beyond a reference; they are not unique events.

## Interpretation

1. **The definition is highly sensitive to timeframe and pivot width.** The same 132 sessions yield 3,194 events for 1m L2/R2, 598 for 5m L2/R2 and 199 for 15m L2/R2. At L5/R5, counts range from 1,724 on 1m to 374 on 5m and 122 on 15m. There is no source-backed basis to pick one width from these counts.
2. **The NQ and ES references are not always temporally comparable.** The share of events whose two reference pivots are more than 60 minutes apart rises to 27.0% for 5m L5/R5, 36.4% for 15m L3/R3 and 37.7% for 15m L5/R5. A future implementation should not silently compare unrelated, asynchronous swings.
3. **The raw event direction is intentionally unresolved.** The report distinguishes NQ-only/ES-only high/low breaks, but does not translate them to long/short or bullish/bearish SMT.
4. **No target was inferred.** The official source says SMT validity ends after the intended objective is reached, but the correct liquidity objective must first be selected from reviewed market context. The new helper liquidity_objective_touched() can detect an externally selected target being touched by an OHLC bar; it does not select the target or timestamp the intrabar touch.
5. **HTF alignment remains separate.** Existing continuation_smt() accepts only an already-normalized SMT direction aligned with a manually established higher-timeframe bias. This audit does not generate Daily Bias or pass signals to the candidate engine.

## Engineering and verification

New artifacts:
- fede_smt_pivot_audit.py - causal neutral swing-break scanner and reproducible report builder.
- test_fede_smt_pivot_audit.py - synthetic causality/edge tests plus integration checks against all three datasets.
- reports/fede_smt_pivot_audit_132.json - event-level output for the 9 timeframe/width combinations.
- liquidity_objective_touched() in fede_context_rules.py - target-touch detection for a manually supplied target and already-reviewed direction.

Focused tests: 34/34 pass across the SMT context-rule and pivot-audit modules. The full repository suite passed: 386/386 tests.

## What this does not establish

- It does not validate that a particular pivot width matches Fede's protected high/low.
- It does not resolve the NQ/ES directional convention.
- It does not decide whether the swing is external, internal, or relevant to the day's Daily Bias.
- It does not choose POI, liquidity target, entry, stop, break-even or a model.
- It does not measure win rate, expectancy, profit factor or P&L.
- It does not change the frozen proxy baselines, B-2026 candidate engine, or manual-review gate.
- No broker, live feed, order routing or real money is enabled.

## Next research gate

Review the official Day 26 SMT examples and the 2026 primary video against the event-level charts, then manually adjudicate a small source-traceable set of reference pairs. Only after the swing definition, direction mapping and external target are verified should the candidate be tested against the 132-session data. The 132 sessions have already been used for research and are not a clean future holdout. A separate chronological holdout and prospective paper test remain mandatory.


## Caption source refinement: Day 26 and Day 47 (2026-12-03)

Day 26 (04:06?05:21; 15:31?18:04) describes SMT as divergence between correlated instruments, with NQ/ES as the principal example. It is a confluence, not a standalone entry. In the bearish example, higher-timeframe direction, lower-timeframe SMT, a structure break down and reaction to an FVG support treating the relevant high as protected; the stop is beyond that high. The reference is no longer active after the intended low objective is reached. The presenter explicitly advises against forcing countertrend SMT. A failed-BOS/protected-high concept from another mentor is mentioned but expressly not adopted.

Day 47 (20:19?21:45) reinforces that SMT at relevant external liquidity is more meaningful than an arbitrary internal swing and that higher-timeframe direction matters. These are source descriptions and examples, not a deterministic swing-selection algorithm. The 54 sensitivity rows and 232 repeated interval observations remain candidates only; no protected swing is selected for the six events.
