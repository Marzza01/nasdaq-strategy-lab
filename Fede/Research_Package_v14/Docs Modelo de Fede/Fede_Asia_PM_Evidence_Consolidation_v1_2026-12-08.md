# Asia PM exact association evidence consolidation

Date: 2026-12-08. Consolidate the five local inventories from sections 110-114. No independent OHLC recomputation in this checkpoint. Source window 20:00-21:30 New York, historical body-close IFVG proxy; definitive 2026 invalidation still unresolved.

## Identity and provenance

Join on research date, named liquidity level, IFVG timeframe, creation availability minute and inversion availability minute. Verify exact date and association key sets, reject duplicates, require all nine swing configurations and reconcile penetration/reclaim clock convention (bar start index versus close availability), hypothetical direction, fixed SMT state from first-breach clocks, swing observation cutoffs and unadjudicated selection fields. Preserve same-availability ambiguity. Archive SHA-256 of five local inputs; hashes describe exact generated artifacts, not independent certification of original price data. Detailed inventories are not published.

The join contains 1174 associations, 1065 distinct directional inversion identities (109 associated with multiple named levels) and 150 directional penetration/reclaim clock groups that have IFVG associations; one further distinct reclaim clock in section 110 had no IFVG association. 21 paired clock groups have multiple associations tied at the earliest decision timestamp; no automatic tie-breaking.

Merge targets by exact price within each association, retaining current and prior provenance and separate observed reach flags. Only classify as observed unreached if every grouped reference has that state; never equate missing history with a confirmed untaken level. Path review is inherited only for the same price from current-prefix evidence; no path assigned to prior-only targets. There are 7694 merged price/association references, 5189 observed unreached, 970 shared prices across the two inventories and seven shared references with differing reach flags. 2130 unreached prior-only references lack path review. Do not sum prior and current inventories without deduplication.

## Descriptive overlap, not entry filters

| Observation | Associations |
|---|---:|
| Current or prior POI contact | 1071 |
| Both POI inventories contact | 462 |
| Any first observed POI contact | 220 |
| Fixed one-sided and swing prior observation | 341 |
| Fixed one-sided, no swing prior observation | 19 |
| Swing prior, no fixed one-sided observation | 687 |
| Of preceding row, fixed comparison unavailable | 15 |
| Of preceding row, fixed comparison known but not one-sided | 672 |
| At least one merged observed-unreached target | 1174 |
| POI contact + observed-unreached target + any prior same-side swing observation | 940 |
| Same plus fixed one-sided observation | 318 |
| POI contact + prior swing observation + merged unreached target with current path showing exactly one untouched FVG on IFVG TF | 260 |

Last two rows are different exploratory subsets, not successive gates. No visual clarity, selected POI or target, true SMT relevance or expiry, confirmed Fede rule, directional HTF interpretation, or trade suitability inferred. All M1/M2/M3 statuses remain unresolved; session trade status and day suitability unknown. Do not assume earlier opportunity absent from missing evidence. Asia scenario timing is not automatically transplanted from NY examples.

## Reproduction

With licensed local sample restored, regenerate in order using repo venv: fede_2026_asia_pm_candidates.py, fede_2026_asia_pm_smt.py, fede_2026_asia_pm_smt_swings.py, fede_2026_asia_pm_poi_targets.py, fede_2026_asia_pm_prior_htf.py; then fede_2026_asia_pm_evidence_join.py. These create Git-ignored detailed files in data/derived/fede_full_session. Exact artifact hashes can vary if serialization or line endings differ; compare counts and identities. New local output asia_pm_evidence_join_inventory.json; versioned summary reports/fede_2026_asia_pm_evidence_join_summary_2026-12-08.json. 15 focused tests passed (join and scenario precedence). Full suite not rerun. No signals, backtest trades, raw price publication or changes to authorization gates. Next: source-scoped scenario review and chronological opportunity worksheet, with unresolved fields retained.
