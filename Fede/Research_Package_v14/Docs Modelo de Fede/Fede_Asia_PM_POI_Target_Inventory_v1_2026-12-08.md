# Asia PM causal POI and target geometry

Date: 2026-12-08. Source-clock Asia 20:00-21:30 NY. Historical Day28 path and definitive 2026 M1/M2/M3 observations remain distinct. POI, IFVG trigger and target path are separate roles.

## Scope and causality

Rebuild the 1174 existing MNQ level/IFVG associations from actual minute data. Context FVGs: 5m, 15m, 60m complete buckets anchored at 18:00, in the hypothetical direction opposite the reference breach. A zone must exist at the penetration bar start. Record range intersection during penetration through IFVG availability, first intersection after formation, far edge reached and decision close beyond near edge. A far-edge observation may be a gap beyond the zone, not a proven fill. A close beyond the near edge is geometry, not confirmation of a reaction, displacement or valid POI. No requirement for first touch is attributed to Fede.

Targets: own-session 18:00-20:00 extremes, previous complete observed session extremes, latest strict width-2 pivot of the relevant side on 5m and 15m. Pivots release after two right bars close. Retain only prices in the candidate direction, group exact price with provenance, and check whether each reference was reached since availability through decision. A price is called unreached only if all its grouped references are unreached. This is an engineering definition, not a source-adjudicated liquidity lifecycle; unobserved maintenance gaps and earlier history not covered. No target ranking or selection. For unreached targets, count intersecting 1m/5m/15m FVGs on the open price segment at the cutoff, separately all geometry, untouched and far edge not reached. Count reference-price/association combinations, not unique trades. All cutoffs precede 21:30.

## Aggregate results

132 dates; 1174 associations. 527 with at least one overlapping preexisting directional POI, 519 at 5m and 163 at 15m (overlap across TFs), zero at 60m. 14 with first POI contact in event, zero with first contact and decision close beyond that zone's near edge. These strict engineering criteria are not required or sufficient for Fede's reaction rule. A zero count cannot rule out HTF POIs: no prior-session FVGs are included, 60m requires three complete buckets, 4H unavailable within current evening.

All 1174 associations have at least one directional and unreached reference under this limited inventory. 3435 grouped target-price/association references, 3066 unreached. 527 associations have both a POI intersection and at least one unreached target. Of the 3066 unreached target-price/association references, exactly one gap on the original IFVG timeframe occurs in 144 (all geometry), 661 (untouched), 592 (far edge not reached). These are counts of target-price/association combinations, not independent candidates. No policy adopted, no visual clarity or profitability inferred.

Tool fede_2026_asia_pm_poi_targets.py; public aggregate summary reports/fede_2026_asia_pm_poi_targets_summary_2026-12-08.json; detailed prices remain local in data/derived/fede_full_session/asia_pm_poi_targets_inventory.json. No previous-session FVGs, weekly or daily gaps, 4H structure, SMT expiry, full pivot universe or M1/M2/M3 selection. No source rule promoted, signals, simulated fills or backtests. Next: prior-session HTF context and temporal availability, before scenario classification.
