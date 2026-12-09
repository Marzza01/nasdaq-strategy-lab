# Definitive 2026 subminute coverage and cross-model constraints

Date: 2026-12-08. Sections 127-129 establish approximate context identity on three NY examples, not a fully specified strategy. The M3 30-second trigger cannot be recovered from minute bars.

## Inventory and aggregation

Inspect repository data tree, Parquet schemas, ZIP member names and actual tick timestamp ranges; no exhaustive search of entire PC. Three MNQ vendor 10s files Sep-Nov contain 519825 bars; source attribution from section 99/December 5 provenance audit, exact public binary authentication still unavailable. Tick sample files for ESZ6, NQZ6, MNQZ6 contain 5447246 vendor records and span only 2026-11-09 UTC; records may aggregate trades. Sample ZIP duplicates ES/NQ, MarketParquet ZIP contains minute-or-coarser data, not an additional tick tape. No overlap with Aug 17/19/20 examples 09:15-11:00 NY. No purchase or download attempted.

Strict UTC start-grid, sorted unique timestamps, finite positive OHLC, valid ranges, nonnegative counts. Aggregate three complete 10s bars per 30s bucket (first open, max high, min low, last close, summed volume/trade count), publish availability at bucket close. 173207 complete buckets, 105 incomplete buckets discarded; missing entire buckets are absent rather than counted as partial. Never interpolate. Keep native vendor continuous basis in ignored local Parquet. Aggregate six to 1m for comparison; 85102 common complete minutes, 70376 exact OHLC, 82425 OHLC after existing roll-ledger mapping (subtract 289.5 before Sep15 22:00 UTC), 82370 mapped OHLCV. Mapping is a tested segment hypothesis, not universal equivalence; volume differences retained. No subminute accuracy certification from minute reconciliation, no intra-10s ordering, no tick completeness claim.

## Asia coverage

132 dates, 2573 archived historical strict-close inversions. 62 full operating windows (20:00-21:30 NY) with observed complete 30s; 55 complete 18:00-21:30 prefixes. 57 full operating windows and 49 full prefixes with mapped OHLCV match on every minute. 1082 inversion identities have complete 30s prefix through decision; 942 also have every baseline minute reconciled in OHLCV. Coverage is descriptive and conditioned on previously identified minute inversions; does not scan 30s IFVG or authorize trading. Missing/mismatched prefixes remain unavailable.

## Cross-model constraint ledger

- Shared: relevant liquidity, POI and IFVG, objective selection and session budget from definitive source; examples support multiple context/trigger timeframes. Neither contact nor a strict-close inversion alone establishes source-valid entry.
- M1: opening manipulation; compatible 30m bearish POI and 1m target, two simultaneous historical IFVGs, exact chosen gap/highs and drawing entry unresolved (section 128).
- M2: continuation after expansion/pullback; manipulation before opening or none possible. Compatible 5m POI and 1m FVG become available simultaneously; contact follows formation. Do not require prior contact before lower gap creation. Separate 5m final target and 1m management level (section 127).
- M3: fallback when continuation fails to provide a good entry; example uses 30s FVG, 5m POI, 1m low close below swept reference while completed 5m close stays above. Do not require absence of any lower-TF close beyond swept level. No exact 30s trigger adjudication or universal countertrend rule (section 129).
- No transfer of NY example clocks into Asia. No universal POI/target TF, stop buffer, path origin, pivot width, CISD prerequisite, or body-vs-wick rule confirmed. Actual subminute coverage for M3 original remains blocked: dated-contract or authenticated 10s/tick source for Aug20, verify basis and completeness before reconstruction.

## Reproduction

fede_2026_subminute_coverage.py, public aggregate reports/fede_2026_subminute_coverage_2026-12-08.json, ignored local data/derived/fede_full_session/MNQ_observed_30s.parquet. Full build executed and persisted. Ten focused tests (four new and six prior availability tests); full suite not rerun. No raw prices, signals, backtests, live orders or gate changes. Next: use this coverage as explicit availability for a bounded historical 30s geometry audit only if needed, and prioritize source-based model decision/abstention contract over further parameter sweeps.
