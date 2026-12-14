# Fede 2026 - sweep / IFVG / target / FVG path audit

Date: 2026-11-28

## Scope
Structural audit of 132 MNQ trading dates. Strictly later matches appear in 24 distinct sessions across all timeframes; all 5m and 15m matched sessions are contained in the 1m matched-session set. This is not a backtest and not a full reproduction of Fede's strategy. The initial event is a level penetration from the inside followed by a close back inside. It is a research candidate, not a source-confirmed universal sweep definition.

## Mechanical rules used
- Candidate liquidity levels: PDH, PDL, PWH and PWL, calculated from already completed sessions/weeks.
- Candidate sweep: first penetration from the inside followed by a close back inside. Availability is marked at the 1-minute bar close.
- IFVG: strict body-close inversion in the same direction as the reclaim, available strictly after the sweep close. Same-timestamp closes are excluded because 1-minute OHLC cannot establish intrabar order.
- Greedy one-to-one matching per timeframe: an IFVG event cannot be reused for two levels within the same timeframe. The same market move can still appear in more than one timeframe.
- Candidate target: nearest opposing level among prior-day/prior-week high or low, beyond the IFVG close. This is an engineering proxy, not Fede's complete target rule.
- FVG path: count same-session/timeframe geometric zones created by the inversion index. Report all zones, untouched zones and zones not fully filled. Touch means a later bar range intersects the zone; full fill means price reaches the far edge. These are experimental definitions, not a confirmed meaning of "clear FVG".

## Results

| Timeframe | IFVGs in windows | Reclaim candidates | Strictly later pairs | Matched sessions | Same-close ambiguous excluded | Exactly one untouched FVG | Exactly one not fully filled FVG |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1m | 5,202 | 31 | 28 | 24 | 9 | 3 | 0 |
| 5m | 1,149 | 31 | 9 | 9 | 1 | 3 | 1 |
| 15m | 380 | 31 | 4 | 4 | 0 | 0 | 1 |

### Interpretation
- 1m: 28 strictly later matches across 24 sessions; three candidates have exactly one geometrically untouched zone on the path to the proxy target. Most have multiple prior zones, partly because the geometric count includes older gaps that may have been mitigated.
- 5m: 9 matches across 9 sessions; three have exactly one untouched zone and one has exactly one zone not fully filled.
- 15m: 4 matches across 4 sessions; one has exactly one geometric zone and one not fully filled zone. None has exactly one untouched zone.
- Same-close events are not treated as causal confirmation. The exclusion avoids inferring an order that OHLC data cannot resolve.
- Timeframe results are alternative sensitivities, not independent trades or expected bot frequency.

## Candidates for visual review
These candidates have exactly one geometrically untouched zone on the path to the proxy target. Review them against Fede's chart examples before coding a rule. They were not selected by P&L.

| Timeframe | Date | Swept level | Window | Sweep close ET | IFVG available ET | Candidate target |
|---|---|---|---|---|---|---|
| 1m | 2026-06-03 | prev_week_high | ny_am_0930_1100 | 2026-06-03T09:50:00-04:00 | 2026-06-03T09:55:00-04:00 | prev_day_low 30317.75 |
| 1m | 2026-10-07 | prev_week_high | ny_am_0930_1100 | 2026-10-07T10:26:00-04:00 | 2026-10-07T10:28:00-04:00 | prev_week_low 30356.5 |
| 1m | 2026-10-14 | prev_day_low | asia_0800_0930 | 2026-10-14T08:36:00-04:00 | 2026-10-14T08:47:00-04:00 | prev_day_high 30905.5 |
| 5m | 2026-07-31 | prev_week_low | ny_am_0930_1100 | 2026-07-31T10:21:00-04:00 | 2026-07-31T10:30:00-04:00 | prev_day_high 28410.0 |
| 5m | 2026-08-07 | prev_day_high | ny_am_0930_1100 | 2026-08-07T09:58:00-04:00 | 2026-08-07T10:00:00-04:00 | prev_day_low 29241.0 |
| 5m | 2026-09-25 | prev_day_high | ny_am_0930_1100 | 2026-09-25T09:30:00-04:00 | 2026-09-25T10:05:00-04:00 | prev_day_low 30370.75 |

## Limitations and decisions
- PDH/PDL/PWH/PWL do not cover protected swings, EQH/EQL, inducement, Asia/London liquidity or manually selected external swings.
- The candidate target is not necessarily the creator's correct target; the example's liquidity map still needs confirmation.
- The "single clear FVG on the path" rule needs visual validation. Geometry does not measure clarity, relevance, selected timeframe or visual significance.
- Untouched and not-fully-filled filters are reported separately to avoid silently choosing one mitigation definition.
- No entry, stop, execution, commissions, slippage, outcome, P&L or profitability test is included.
- Do not modify B-2025 baselines or promote these candidates to the hybrid. B-2026 must integrate HTF context and the three official variables before trade simulation.

## Reproducible artifacts
- `fede_liquidity_events.py` and `reports/fede_liquidity_level_events_132.json`.
- `fede_sweep_ifvg_confluence_audit.py` and `reports/fede_sweep_ifvg_confluence_132.json`.
- Per-timeframe Parquet files in `data/derived/fede_full_session/MNQ_sweep_ifvg_matches_{1m,5m,15m}.parquet`.
- `fvg_mitigation_status()` in `fede_2026_ifvg.py` audits touch/full fill without adding an unconfirmed rule to the main engine.

No broker, orders or real money.
