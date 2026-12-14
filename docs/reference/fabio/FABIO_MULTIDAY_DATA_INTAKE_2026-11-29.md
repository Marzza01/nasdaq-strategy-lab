# Fabio multi-day dated-contract tick intake

Date: 2026-12-01

Offline data validation only. No order-flow strategy, signals, fills, P&L or edge claim.

- Status: one_session_only_descriptive
- Files scanned: 2
- Valid filename dates: 1
- ISO weeks represented: 1
- NQ/ES same-contract valid pairs: 1
- Multiweek research intake gate: False

| File | Instrument | Contract | Date | Rows | RTH rows | RTH volume | RTH delta | Filename-date print coverage | Validation |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| ESZ6_2026-11-09_ticks.parquet | ES | Z6 | 2026-11-09 | 1481669 | 1141432 | 1444967 | -15579 | 100.0% | pass |
| NQZ6_2026-11-09_ticks.parquet | NQ | Z6 | 2026-11-09 | 710815 | 488749 | 526348 | -1302 | 100.0% | pass |

## Interpretation and limitations

- Filename-date coverage counts only 09:30-16:00 ET minutes on the date encoded in the filename; additional RTH dates remain visible and force needs_review.
- A minute without a print is not automatically a feed gap.
- Same-contract NQ/ES pairing is checked by filename date and contract code; matching dates alone are not enough.
- The current sample is not considered multiweek merely because OHLCV bars exist for more dates. This intake gate only scans dated-contract tick files.
- Multiweek presence is an intake condition, not a statistical sufficiency threshold.
- BBO/MBP or MBO data must be stored separately with sequence/timestamp provenance; executed bid/ask volume cannot substitute for resting depth.
- No data is uploaded, purchased, altered or redistributed by this script.

## Next gate

Place licensed dated-contract NQZ6/ESZ6 or other matching expiry tick files in a separate intake folder using the filename pattern INSTRUMENTCONTRACT_YYYY-MM-DD_ticks.parquet, then rerun this validator. Preserve the original source files and record timestamp semantics, vendor, timezone and license before analysis.
