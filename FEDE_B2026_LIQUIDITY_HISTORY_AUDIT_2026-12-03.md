# Fede B-2026: historia causal de niveles y objetivos (2026-12-03)

## VERIFIED: local MNQ, 7 variants / 6 sweeps

Reconstructed the complete minute sequence from CME session open through IFVG availability (exclusive of the minute starting at that cutoff). Prior penetration counts exclude the penetration candle. Earlier-week counts describe observed minutes of earlier sessions in the current calendar trading week, not proof of complete week coverage. Strict beyond uses high > high level or low < low level; target reached includes equality. Timestamps denote availability after the minute closes. Counts are minutes, not independent sweeps or trades.

| Date | Prior session minutes beyond swept level | Earlier week observed beyond (weekly levels only) | Post-reclaim closes beyond level | Decision close beyond | Target already reached minutes |
|---|---:|---:|---:|---|---:|
| 2026-06-03 | 949 | 1406 | 5 | yes | 0 |
| 2026-07-31 | 0 | 4407 | 4 | no | 860 |
| 2026-08-07 | 0 | n/a | 0 | no | 0 |
| 2026-09-25 (5m) | 0 | n/a | 30 | no | 0 |
| 2026-09-25 (15m) | 0 | n/a | 30 | no | 0 |
| 2026-10-07 | 781 | 1582 | 0 | no | 0 |
| 2026-10-14 | 0 | n/a | 7 | no | 0 |

## PROVISIONAL: adjudication questions per unique sweep

- June 3: session opens at 30743 above previous-week high 30535.75; the 09:50 reclaim closes 30524, but all five following minute closes are above the level, including IFVG close 30572.50. Is this repeated interaction with already-crossed liquidity rather than the source example of opening manipulation? Which independently identified POI and target justify the short?
- October 7: previous-week high 31282.75 had already been exceeded in the current session and earlier week. The 10:26 reclaim and subsequent IFVG close remain below. Is a fresh local swing or a previously crossed weekly level the relevant external liquidity? Compare the source chart and select the target independently.
- October 14: first observed strict break of previous-day low in this session; seven post-reclaim closes return below the level. IFVG close is back above. Does the intervening sequence satisfy the chosen model?
- July 31: prior-week low had been exceeded during earlier observed sessions of the current week. The previous-day-high target proxy 28410 was already reached by July 30 18:03 ET (same CME trading-date session), 860 minutes before/through decision reached it. Do not treat that proxy as untouched liquidity; identify an independently justified target or keep pending.
- August 7: first strict break of prior-day high in this session, no later closes beyond it after reclaim before IFVG. The penetration belongs to the earlier candidate window. Does the source justify the cross-window sequence?
- September 25: first strict break of prior-day high in this session, 30 post-reclaim closes beyond before the primary IFVG. Both variants share the sweep; review 5m before 15m and determine whether the out-of-window penetration is attributable to a source model.

## Source boundary

Reviewed the archived timestamped automatic-caption audits FEDE_PRIMARY_VIDEO_RULE_AUDIT_2026-11-29.md (14:02-14:26, 16:22-16:35, 17:21-17:45) and FEDE_IFVG_DAY28_EXTRACTION_2026-11-28.md (9:29-10:37). The recorded excerpts do not establish universal reuse/consumption rules for previously crossed levels or a maximum allowed reclaim latency. Original video visuals were not accessible in this review; no visual adjudication is claimed. The new descriptors must not be used as an automatic rejection or acceptance rule. OHLC alone cannot establish intraminute order. The six cases remain pending, all 35 decision fields per case blank, zero signals and zero backtest operations. Fabio/Mixta unchanged.

Reproduce with .venv/Scripts/python.exe fede_b2026_liquidity_history_audit.py; machine-readable report: reports/fede_b2026_liquidity_history_audit_2026-12-03.csv.
