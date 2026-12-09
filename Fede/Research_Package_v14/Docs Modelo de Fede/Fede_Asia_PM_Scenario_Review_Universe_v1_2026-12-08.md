# Asia PM chronological scenario review universe

Date: 2026-12-08. Source window 20:00-21:30 New York (visual resolution section 108). Historical body-close IFVG geometry remains distinct from definitive 2026 rule. No scenario classification asserted.

## Source boundary

Definitive video IzV6U0RjU7k 09:32-12:39 describes M1 opening manipulation, M2 expansion/pullback/continuation without an early M1 entry (including pre-open manipulation or no opening manipulation), M3 retracement after expansion without suitable continuation, and abstention on unsuitable days. 13:12-13:27 and 16:02-16:21 describe co-occurrence and missed opportunities. 18:24-18:56 and 20:05-20:30 establish session participation constraints. Do not map NY examples' approximate model times directly onto Asia, or require the same M1 opening sweep for M2. Do not classify an unlinked inversion as M2 or M3. Liquidity, meaningful POI reaction, target, HTF context and IFVG invalidation still require adjudication.

## Independent cohort reconstruction

Read the original MNQ 1m sample, rebuild the 18:00-21:30 contiguous prefix and complete 1m/5m/15m buckets. Scan all historical strict-close first FVG inversions, irrespective of previously identified first-reclaim references. Filter availability to the half-open Asia window. Match existing consolidated associations by research date, timeframe, creation availability, decision availability and directional side. Reject duplicate associations, promoted source fields, invalid clocks and missing archived inversion identities. All 1065 distinct archived inversion identities and 1174 linked associations are recovered.

Group candidates by decision availability within each date; ties are a batch, not an order. Store whether the completed post-opening bars up to the decision breached the 18:00-20:00 high, low, both or neither. This range is an engineering proxy only; no prior range break does not imply no liquidity manipulation. Earlier prefix geometry remains limited to the current session. No 2m/3m/30s or prior-session inversions added here. Future bars may not change earlier batches; regression fixture verifies this. No raw prices versioned.

## Findings

132/132 dates contain strict-close geometric inversions; 112 dates contain archived linked ones, 127 contain unlinked ones (overlap). Total 2573 distinct inversion identities, 1065 linked and 1508 unlinked. 1m 865 linked/1259 unlinked; 5m 161/196; 15m 39/53. 887 unlinked inversions have no observed post-opening breach of the fixed opening range at decision, as do 13 linked ones. These are descriptive observations, not independent trades or valid entries.

2135 decision batches; 353 with multiple candidates, seven with opposite directions in the same batch, 1253 contain only unlinked inversions. Do not break ties by row, direction, count, or timeframe. Every batch remains M1/M2/M3 unresolved, manual day suitability and actual session trade status unknown. The existing source-order manual review function is invoked with unresolved inputs, so no selection or authorization. No assumption that absence of an archived link establishes no entry, missed opportunity, or permission for fallback.

## Reproduction and outstanding work

Run fede_2026_asia_pm_scenario_review.py after regenerating section 115's local consolidated inventory. New detailed file data/derived/fede_full_session/asia_pm_scenario_review_inventory.json is Git-ignored; public aggregate report reports/fede_2026_asia_pm_scenario_review_summary_2026-12-08.json records source hashes. 23 focused tests passed. Full suite not rerun. New cohort must receive causal liquidity, POI and target evidence independently of the old reclaim filter; then expansion/retracement and HTF context review, explicit timestamped manual annotations and source-scoped precedence. No automatic M1/M2/M3 classification, signal, simulated fill or backtest; authorization unchanged. F01-07 PARTIAL.
