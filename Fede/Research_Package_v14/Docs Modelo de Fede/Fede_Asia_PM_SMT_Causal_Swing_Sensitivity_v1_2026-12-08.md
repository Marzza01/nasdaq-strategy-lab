# Asia PM causal swing SMT sensitivity

Date: 2026-12-08. Source window 20:00-21:30 New York. Historical SMT concept remains source-scoped to divergence of corresponding liquidity, not an autonomous entry. Exact corresponding swing selection, direction, strength, objective expiry and definitive 2026 applicability are unresolved.

## Engineering scope

Reconstruct MNQ first-reclaim/IFVG associations from the raw 1m data as in section 110. Compare NQ/ES latest independently confirmed strict pivots using the existing scan_aligned_segment function, with symmetric widths 2/3/5 and complete 1m/5m/15m buckets anchored at 18:00. Pivots become usable only when their right-hand bars have closed, and comparisons are available at the observation bar close. The old scanner's window label is ignored: timestamps are compared against the actual MNQ event cutoffs. First emitted one-sided wick-break observation per pivot-pair/side/market is not necessarily a fresh sweep of previously untaken liquidity. Opposite-side and ambiguous bars are excluded by the existing scanner. Same-side means the observed pivot side matches the MNQ reference side, not a confirmed directional signal.

For each association count observations from MNQ penetration availability through IFVG availability inclusive. Keep strictly prior and same-time-only separate; equal timestamps cannot prove intrabar sequence. Record exact pivot timestamp match and within-one-timeframe gap as separate engineering sensitivities, not required thresholds. No outcome-dependent selection. No prior observation is assumed still active, and no manual target or expiry has been adjudicated.

125/132 dates have complete NQ/ES and MNQ prefixes; 58/1174 associations unavailable for this comparison. Whole-prefix completeness is an offline cohort filter, not live information. This differs from fixed prior-session references, which also require complete prior-session data and had 73 unavailable associations. No full preceding session pivots are carried into the 18:00 prefix. This is especially restrictive for 15m width 5; a zero count is not evidence that no SMT occurred or that this configuration is invalid. No 30s data tested.

## Results

| TF | Width | Strict prior | Same-only | Not observed | Unavailable | Exact pivot-time prior | Within one TF prior |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1m | 2 | 967 | 12 | 137 | 58 | 632 | 683 |
| 1m | 3 | 937 | 7 | 172 | 58 | 525 | 579 |
| 1m | 5 | 863 | 16 | 237 | 58 | 403 | 449 |
| 5m | 2 | 523 | 18 | 575 | 58 | 170 | 220 |
| 5m | 3 | 490 | 18 | 608 | 58 | 151 | 186 |
| 5m | 5 | 286 | 10 | 820 | 58 | 91 | 105 |
| 15m | 2 | 106 | 7 | 1003 | 58 | 46 | 53 |
| 15m | 3 | 23 | 1 | 1092 | 58 | 15 | 15 |
| 15m | 5 | 0 | 0 | 1116 | 58 | 0 | 0 |

Across all 1174 level/IFVG associations: 1028 have strict prior observations under at least one configuration, none under all nine, 15 same-only in at least one with no strict prior anywhere, 73 not observed in all configurations, 58 unavailable. These are repeated associations, not independent trades; do not choose the highest count or infer profitability. Source correspondence remains manual.

Tool: fede_2026_asia_pm_smt_swings.py. Public summary: reports/fede_2026_asia_pm_smt_swings_summary_2026-12-08.json. Detailed local-only output: data/derived/fede_full_session/asia_pm_smt_swings_inventory.json. No raw prices published; no legacy scanner edits, direction assignment, signals, trades or authorization. Next: causal POI/target availability with complete versus incomplete HTF context.
