# Fede B-2026 priority reclaim latency audit

Date: 2026-11-29 | Seven visual-priority rows | Research QA only

- Priority candidates: 7
- Unique penetration/reclaim events: 6
- Same-bar penetration/reclaims: 3
- Delayed reclaims: 4
- IFVG body-close checks passed: 7/7
- FVG older than 60 minutes at reclaim: 3/7
- FVG created after reclaim: 2/7
- Exactly one untouched FVG proxy: 6/7

| Date | Level | Penetration available ET | Reclaim available ET | Delay min | IFVG TF | FVG age start / available min | Geometric / untouched path FVGs |
|---|---|---|---|---:|---:|---:|---:|
| 2026-06-03 | prev_week_high | 09:50 | 09:50 | 0 | 1m | -3 / -4 | 3 / 1 |
| 2026-07-31 | prev_week_low | 10:07 | 10:21 | 14 | 5m | 11 / 6 | 7 / 1 |
| 2026-08-07 | prev_day_high | 08:31 | 09:58 | 87 | 5m | 83 / 78 | 33 / 1 |
| 2026-09-25 | prev_day_high | 01:32 | 09:30 | 478 | 5m | 475 / 470 | 18 / 1 |
| 2026-09-25 | prev_day_high | 01:32 | 09:30 | 478 | 15m | 465 / 450 | 1 / 0 |
| 2026-10-07 | prev_week_high | 10:26 | 10:26 | 0 | 1m | 4 / 3 | 23 / 1 |
| 2026-10-14 | prev_day_low | 08:36 | 08:36 | 0 | 1m | -6 / -7 | 181 / 1 |

## Duplicate liquidity event

- 2026-09-25 2026-09-25T09:30:00-04:00: one prev_day_high reclaim generated 2 timeframe candidates ([5, 15]m). This is one liquidity event, not two independent trades.

## Findings and limits

- The existing visual marker called “sweep” is the reclaim availability time. The original penetration can occur earlier and must be shown separately to interpret freshness.
- Delayed reclaims are exposed for manual source review; no maximum delay is specified by the primary source, so none is imposed here.
- FVG age is reported two ways: from the third candle start (matching the existing chart label) and from its close/availability (causal age). The FVG is not knowable until the third candle closes. Old zones are flagged, not auto-rejected.
- Geometric FVG counts are not visual clarity labels. The single-untouched count is a sensitivity only.
- The September 25 5m and 15m candidates share the same PDH reclaim. The one-trade-per-window rule prevents treating them as two independent entries.
- No manual labels were populated and no candidate was adjudicated.

## Outputs

- reports/fede_b2026_priority_reclaim_latency_audit_2026-11-29.csv
- reports/fede_b2026_priority_reclaim_latency_audit_2026-11-29.json
- Run: py -3 fede_b2026_priority_reclaim_latency_audit.py


## Verification and primary source

- Primary source video: https://www.youtube.com/watch?v=IzV6U0RjU7k (Fede Esses, 27-Aug-2026).
- Focused tests: 8 passed.
- Full repository suite after integration: 498/498 passed.
- The audit does not populate manual Daily Bias, day quality, POI, FVG clarity, target, entry, stop or final trade adjudication.
