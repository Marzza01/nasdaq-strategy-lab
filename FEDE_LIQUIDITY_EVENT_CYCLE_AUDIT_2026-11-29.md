# Fede liquidity repeated-cycle audit

Date: 2026-11-29 | Alternative candidate-generation sensitivity only

- Optimized matcher: grouped IFVG buckets + binary search; 657/657 matches and FVG path metrics exactly equal the previous reference output
- Latest full audit runtime: 51.02s (previous run: 70.88s; 28.02% faster on the same device)

- Source sessions: 132
- Sessions with at least one repeated-cycle reclaim: 81
- Baseline first-reclaim candidates in windows: 31
- Repeated-cycle reclaim candidates in windows: 649
- Baseline events preserved / missing: 31 / 0
- Additional cycles: 618
- Sessions with at least one baseline/repeated-cycle reclaim: 27 / 81
- Same-bar / delayed cycles: 333 / 316
- Unique reclaim events with IFVG across timeframes: 423
- Date/windows with an IFVG candidate: 114
- One-trade-per-window selected candidates: 106
- Exact-time tie windows rejected: 8
- Baseline one-trade-per-window selected: 24
- Additional selected windows vs baseline: 82

| IFVG timeframe | Baseline matches | Repeated-cycle matches | New matches |
|---|---:|---:|---:|
| 1m | 28 | 422 | 395 |
| 5m | 9 | 158 | 149 |
| 15m | 4 | 77 | 73 |

## One-trade-per-window selection

The selector collapses the same sweep represented in multiple IFVG timeframes, then chooses the earliest IFVG confirmation in each trading-date/window. Exact-time ties are rejected rather than ranked by outcome.

- Selected: 106
- Baseline selected under the same policy: 24
- Additional candidates vs baseline: 82


## Candidate cycles by level

- prev_day_high: 282
- prev_day_low: 198
- prev_week_high: 38
- prev_week_low: 131

## Limitations

- This alternative scanner uses the same candidate PDH/PDL/PWH/PWL levels and penetration/close-back-inside proxy as the baseline.
- The only changed rule is that a new penetration/reclaim cycle can start after a prior reclaim; this is a sensitivity, not a source-confirmed Fede rule.
- The one-to-one IFVG matcher is greedy per timeframe; the same market event can still appear in multiple timeframes.
- More candidate matches do not mean more valid setups or positive expectancy.
- No Daily Bias, day quality, HTF clarity, POI, complete liquidity map, entry, stop, target execution, fees, slippage, P&L or broker is simulated.
- The 2026 strategy source must adjudicate whether delayed reclaim cycles and repeated sweeps are valid.

No model parameter was optimized. No candidate is treated as a trade. Existing first-reclaim baseline files are not overwritten.


## Verification

- Focused cycle/matcher tests: 13 passed.
- Full repository suite after integration: 498/498 passed.
- The 657-row optimized matcher result matched the cached reference keys and FVG-path diagnostics exactly.
