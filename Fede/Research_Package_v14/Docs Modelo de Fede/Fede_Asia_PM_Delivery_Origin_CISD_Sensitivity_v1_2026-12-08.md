# Asia PM delivery origin and CISD sensitivity

Date: 2026-12-08. Historical Day 34 source 9p50OI_ZkOQ, 02:18-02:45, 03:38-04:23, 05:00-05:36: opposing candle/series and close/open anchor ambiguity; strict body close beyond level. Day 34 also requires relevant liquidity and context; a body close alone is not a CISD classification. Definitive 2026 mandatory CISD and exact origin remain unconfirmed. Section 124 latest pivot failed to reproduce bounded M1 example.

## Method

Reconcile section 121/122 exact inversion identities and bounds against recomputed 1m/5m/15m historical IFVGs on complete 18:00 evening prefixes. At formation close and inversion candle start, take latest contiguous run of strictly opposite-direction candle bodies in the inversion TF, ending at or before cutoff; doji breaks run, active run is not called ended. Four level proxies: first opposite open, last opposite open, last opposite close, next completed candle open (unavailable unless that next candle completed by freeze). Whole run known at freeze. Compare observed close strictly beyond level after level availability and by freeze, and first completed same-TF strict close after freeze through decision, excluding straddling bars. Conservative convention excludes the very candle at level release from prior close count. Already-beyond and postfreeze timestamps kept independently; states prioritize already-beyond. No wick or close equality confirmation, no source-selected anchor or CISD event. Postfreeze observations are retrospective, not available at freeze.

Compare two possible local leg starts: first candle of run, or one preceding complete candle if available. Full three-candle FVG triplet must start at or after origin. Restrict to current-session same-TF zones, all directions, frozen target prices from section 122 at each cutoff; ignore later reach flags. Unique exact trigger with full price overlap assessed under three lifecycle definitions. No claim that preceding bar or latest run is source-selected. Historical inversion-conditioned cohort is not an ex-ante scan.

## Results

2573 inversion identities, 132 dates. Opposing run available in all selected inversion cases at both cutoffs (conditional sample). Formation / inversion-start respectively: run-start full trigger geometric unique in 1227/309 distinct inversions, preceding-bar variant 1758/442. These sets need not be nested since additional zones may enter the path. Next completed open differs from last opposite close in 574/1499; unavailable next open for 1814/688 (run has not ended at freeze). Different observed confirmation states among available level proxies in 2491/1469. Counts are inversion identities, not trades.

| TF | Formation run / preceding bar | Inversion-start run / preceding bar |
|---|---:|---:|
| 1m | 998 / 1455 | 228 / 349 |
| 5m | 178 / 245 | 56 / 65 |
| 15m | 51 / 58 | 25 / 28 |

Bounded MNQ examples from section 123: M1 2026-08-17, latest opposing run starts 09:30; no full formation triplet retained among two same-close inversions. One preceding candle 09:29 retains one. M2 2026-08-19, run starts 09:42; both 09:42 and preceding 09:41 retain its single same-close inversion. These are local triplet counts, not target-path counts or verified source zone selections. M1 first/last opposite open and next completed open show strict close beyond at inversion decision, last opposite close already exceeded earlier. M2 first/last opposite open not exceeded by inversion decision; last opposite close and next completed open already exceeded earlier. Neither supports a universal simultaneous CISD/IFVG requirement.

## Reproduction and limits

Tool fede_2026_asia_pm_delivery_origin.py. Run after sections 121 and 122. Local ignored compact data/derived/fede_full_session/asia_pm_delivery_origin_inventory.json. Public aggregate reports/fede_2026_asia_pm_delivery_origin_summary_2026-12-08.json with hashes, no raw market prices. Regression tests cover run/next open availability, doji, strict closes, straddling cutoff, full cohort reproduction and local-leg/CISD comparisons. Full suite not rerun. No source selection, execution, signal, backtest or trade classification. Next: source-scoped chronology review of confirmed liquidity and POI relative to selected delivery run, explicitly separate prior/same/late observations and preserve unresolved M1/M2/M3 conditions; do not infer a mandatory 2026 CISD gate.
