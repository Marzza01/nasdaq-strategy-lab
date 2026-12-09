# Asia PM multi-session HTF structure sensitivity

Date: 2026-12-08. Definitive source window 20:00-21:30 NY. Section 118 single-prior-session 4H context was insufficient. Extend to ten immediately preceding observed full sessions (engineering lookback, not source rule), stopping at an observed incomplete session; no interpolation or calendar certification. Current 18:00-21:30 prefix only, never require the future completion of the current full session.

## Method

Construct full 15m/60m/240m buckets separately in each session, anchored at 18:00. Discard partial trailing buckets (including final 180m of a full 23h session for 4H). Compare strict symmetric pivots widths 1/2 under two explicit policies: within-session confirmation only, carrying known pivots forward; or adjacency of complete observed buckets across session boundaries. The latter permits comparison over elapsed-time gaps, including maintenance, weekends and omitted partial tails; not a claim of continuous clock bars or actual TradingView alignment. Whole missing trading dates cannot be inferred from observed adjacency. Previous incomplete observed sessions break the lookback. Every pivot becomes available only at the actual close of its final right bar, never the pivot candle time. Latest two known highs and lows yield higher highs/lows, lower highs/lows, mixed/equal or insufficient. These independent geometric comparisons do not select causal external/protected swings or Fede direction.

Recompute inversion identities and match section 118's 2573 distinct historical strict-close inversions; compare snapshots at 20:00 and each inversion decision. No future pivots, no current full-session coverage filter, no outcome-based parameter selection. No model labels or trade authorization.

## Results

132 dates, 92 with ten complete preceding observed sessions. Four dates at each depth 0-9. Of 2573 distinct inversions, 2283 have sufficient 4H pivots under at least one policy/width; 290 remain insufficient under all four. 1213 aligned, 1147 opposed, 319 both depending on configuration. Previous single-session 4H had no sufficient cases. The 4H configurations did not change state during Asia since no new current-session complete 4H bucket closed.

| 4H configuration | Insufficient | Aligned | Opposed |
|---|---:|---:|---:|
| Width 1 within session | 423 | 614 | 569 |
| Width 1 adjacent observed buckets | 290 | 736 | 716 |
| Width 2 within session | 2359 | 31 | 32 |
| Width 2 adjacent observed buckets | 428 | 839 | 755 |

Remaining observations are mixed/equal. Across boundary policies, width 1 differs in 991 states including 57 opposite directions; width 2 differs in 2034 states, with 1931 formerly insufficient becoming sufficient, zero directly opposite directions. 15m and 1H comparisons retained in aggregate report. Sensitivity is not proof that the higher-coverage policy is correct. No source-confirmed HTF direction, hierarchy, trading bias or performance inference.

Tool fede_2026_asia_pm_multisession_htf.py. Regenerate after section 118. Detailed local-only data/derived/fede_full_session/asia_pm_multisession_htf_inventory.json, public aggregate reports/fede_2026_asia_pm_multisession_htf_summary_2026-12-08.json. Source hashes retained. Focused tests cover cutoff, incomplete history, boundary confirmation and partial buckets; full suite not rerun. No raw prices published, no signals, fills, backtest or gate changes. Next: expanded FVG path audit across all targets; then compare multi-session HTF chart alignment and manual scenario evidence. F01-01/F01-07 remain PARTIAL.
