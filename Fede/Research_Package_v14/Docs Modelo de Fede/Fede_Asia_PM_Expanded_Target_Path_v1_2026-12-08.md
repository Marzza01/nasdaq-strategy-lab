# Asia PM expanded target-path sensitivity

Date: 2026-12-08. Source-confirmed Asia clock 20:00-21:30 NY. Section 117's 2573 distinct historical strict-close inversions; no definitive 2026 IFVG adjudication.

## Scope

Recompute the 1m/5m/15m inversion identities against MNQ minute history and match the local section 117 cohort. Audit every archived directional target-price/inversion combination, independently rechecking target direction, provenance, availability and observed reach flags. This validates the stored targets, not the completeness of all possible liquidity levels. Five path timeframes (1/2/3/5/15m), complete session-anchored buckets, no cross-session FVG triples. Compare current evening prefix versus current plus immediately previous complete observed session; missing previous full session is unavailable, never zero prior zones. No 30s data, older intraday zones, HTF/Daily path zones or target ranking.

Only zones formed by decision and intersecting the open price segment toward target count. Three definitions: all geometry, no observed post-formation range intersection, or far edge not observed reached. A gap across a zone can reach the far edge without range intersection, so these last two definitions are not nested. Track first contact/edge at actual bar close; future contacts cannot change earlier counts. Store exact identity for each single-zone result locally. Include reached targets in detailed review but summarize single-gap sensitivities for observed-unreached targets only. Exactly one geometric zone does not prove visual clarity, source relevance or valid entry.

## Results

132 dates, 128 with full previous observed session; 2573 inversions, 80 lack prior full context, 16 lack archived directional targets. 14819 grouped target-price/inversion combinations; 9860 observed-unreached, 9728 of these have prior full context.

| Definition | Current same TF single | Current any TF single | Current+prior same TF single | Current+prior any TF single |
|---|---:|---:|---:|---:|
| All geometry | 633 | 4284 | 103 | 1169 |
| Untouched | 1960 | 5078 | 1531 | 5198 |
| Far edge not reached | 1953 | 5695 | 1254 | 4637 |

Different coverage denominators above: 9860 vs 9728. On the paired 9728 references, same-TF count changed for 9190/4454/5348, single lost for 566/850/1058 and single gained for 43/441/385 respectively. More than one timeframe has exactly one zone for 943/2715/3058 current-prefix references and 200/2492/2243 current+prior references. Alternative-only timeframe matches require separate review; do not automatically switch entry timeframe. Multiple references can share an inversion; counts are not trades.

Tool fede_2026_asia_pm_expanded_target_path.py. Detailed local-only output data/derived/fede_full_session/asia_pm_expanded_target_path_inventory.json. Public reports/fede_2026_asia_pm_expanded_target_path_summary_2026-12-08.json contains hashes and aggregate counts. 15 targeted tests passed; full suite not rerun. No selected target, timeframe, visual clarity, model, signal, simulated fill or authorization. Next: reconcile source-scoped scenario evidence, historical vs definitive path criteria, and construct chronological manual adjudication packets. F01-06/F01-07 remain PARTIAL.
