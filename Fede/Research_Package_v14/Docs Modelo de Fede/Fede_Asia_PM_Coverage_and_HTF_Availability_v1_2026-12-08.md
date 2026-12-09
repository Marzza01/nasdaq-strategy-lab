# Corrected Asia PM coverage and causal HTF availability

Date: 2026-12-08. Definitive 2026 source window visually confirmed at IzV6U0RjU7k 08:30: 20:00-21:30 New York, preparation 19:45-20:00. This module reads only timestamp columns from the three local multialphas sample 1m CSV files. No raw prices or volumes are published. SHA-256 source hashes are recorded. Exact UTC minute uniqueness and awareness are enforced; no synthetic bars or forward-fill.

## Observed sample

132 observed research trading dates, 2026-05-26 through 2026-11-25. Research date convention: timestamps at/after 18:00 New York map to the following date, before 17:00 to that calendar date. This is the existing research rollover convention, not a verified exchange holiday calendar. The Asia evening for each observed date is its preceding local calendar date. Do not infer absence of missing entire trading dates outside the observed sample.

All 132 dates have all 15 preparation and 90 operating minute timestamps in each of MNQ, NQ, ES; 132/132 cross-symbol matched complete windows (13,860 minute timestamps per symbol across preparation and operation). This establishes timestamp coverage, not tick/MBO coverage, valid fills, price quality or a complete market-activity history. The raw sample license remains private; only aggregate coverage metadata and code are versioned.

## Context availability at 20:00

| Symbol | 15m (19:45-20:00) | 1H (19:00-20:00) | Current-session complete 4H | Previous observed session 10:00-14:00 candidate |
|---|---:|---:|---:|---:|
| MNQ | 132 | 132 | 0 | 128 |
| NQ | 132 | 132 | 0 | 128 |
| ES | 132 | 125 | 0 | 128 |

The 18:00-22:00 current-session 4H bucket is not available at the source window opening or before the 21:30 closing. The previous observed session 10:00-14:00 full 4H bucket is a separately recorded engineering candidate, not proof of the most relevant swing, HTF direction, valid prior session or source chart alignment. First observed date has no previous observed session. Missing context remains missing. In particular, seven ES last-hour contexts are incomplete. No future bars used in the prep/open context checks; no automatic substitution or trend classification.

## Implementation and remaining work

fede_2026_asia_pm_coverage.py produces reports/fede_2026_asia_pm_coverage_2026-12-08.json with a separate row for every date and explicit context timestamps. Full-window coverage is an offline quality check, not information available to the strategy at opening. It cannot be used as a live predictive input. Legacy morning labels and datasets remain untouched. Asia PM candidate construction, source-matched HTF chart alignment, swing/POI adjudication, exchange-date/calendar verification and final engine migration remain pending. No signals or backtests. Historical Daily Bias not promoted.
