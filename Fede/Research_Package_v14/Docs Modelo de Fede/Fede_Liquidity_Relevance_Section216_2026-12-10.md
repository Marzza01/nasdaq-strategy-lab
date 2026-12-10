# Section 216 - historical liquidity relevance sensitivity

Verified all 172 cadence-window packet hashes and 6351 context/record hashes from section 215, restoring the 86 observed tapes. Tested alternative prior opposite-side reclaim age limits of 5, 15 and 30 minutes, distinct-price deduplication, and gap availability before penetration. Recency applies to reclaim completion, not age of penetration or source liquidity importance. Same-bar reclaim excluded from prior counts. Separate reference alternatives are the extremes of the available 120-minute pre-session prefix, and completed 5m/15m strict symmetric pivots at widths 1/2. Higher-timeframe reclaim and pre-session range reclaim must complete in the operating session before cutoff; not certified external liquidity, session-high/low, or source-selected reference. No intrabar order inferred. Target alternative rejects equal touches and gap-beyond reaches since original pivot bar, not just intersecting penetration after confirmation. Aggregate target count unchanged (6203). No nearest/farthest source ranking. No outcome or performance consulted.

| Comparator | Records |
|---|---:|
| Prior reclaim within 5 / 15 / 30 minutes | 5066 / 6234 / 6345 |
| Two distinct reclaimed prices within 5 / 15 / 30 minutes | 3397 / 5911 / 6306 |
| Gap known before penetration, recent reclaim 5 / 15 / 30 minutes | 2881 / 3507 / 3551 |
| Prior reclaim in same session | 5992 |
| Pre-session range extreme reclaimed in session | 2710 |
| 5m / 15m pivot reclaim in session | 4638 / 2650 |
| Strict unreached target | 6203 |
| Recent15 + prior aligned contact + target | 1873 |
| Pre-session range reclaim + prior aligned contact + target | 268 |

These are overlapping correlated observations; no candidate filter selected, no classification, source decision or independent holdout. 344 sampled prefix feature checks agree (first and last packets of each cadence window, recomputing higher references from truncated bars using already cutoff-bound lower context). Does not establish independent blinded review or full causal proof for all fields. Initial build rejected cutoff exactly at session opening because last completed bar is in prefix; corrected boundary and added regression test for earlier rejection. Final 8 focused tests passed (5 new), warnings as errors. Full regression remains 2129 at bba3b0d. No original M3 data, no performance validation, no purchase or execution. Fabio paused.
