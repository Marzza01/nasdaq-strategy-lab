# Fede B-2026 — IFVG wick/body-close sensitivity audit

Date: 2026-12-05

## Result

- Selected IFVG variants examined: 11.
- First wick crossing and body close occur in the same bar: 4.
- Wick-only crossing occurs before the first body-close inversion: 7.
- Wick-only bars before body-close inversion: 10.
- Maximum wick-to-body delay: 95 minutes.
- First wick cross before penetration: 1.
- First wick cross at the same availability time as penetration: 1.
- First wick cross after penetration but before reclaim: 2.
- First wick cross after reclaim: 7.
- Recomputed body-close timestamps matching the selected candidates: 11/11.

| Date | TF | First wick cross | vs penetration | vs reclaim | Body close / selected IFVG | Delay (min) | Wick-only bars |
|---|---:|---|---|---|---|---:|---:|
| 2026-06-03 | 1m | 09:55 | after_penetration | after_reclaim | 09:55 | 0 | 0 |
| 2026-07-31 | 5m | 10:25 | after_penetration | after_reclaim | 10:30 | 5 | 1 |
| 2026-07-31 | 1m | 10:07 | same_availability_as_penetration | before_reclaim | 10:36 | 29 | 4 |
| 2026-08-07 | 5m | 09:35 | after_penetration | before_reclaim | 10:00 | 25 | 1 |
| 2026-08-07 | 15m | 09:45 | after_penetration | before_reclaim | 10:00 | 15 | 1 |
| 2026-08-07 | 1m | 08:30 | before_penetration | before_reclaim | 10:05 | 95 | 1 |
| 2026-09-25 | 1m | 09:31 | after_penetration | after_reclaim | 09:31 | 0 | 0 |
| 2026-09-25 | 5m | 09:35 | after_penetration | after_reclaim | 10:05 | 30 | 1 |
| 2026-09-25 | 15m | 09:45 | after_penetration | after_reclaim | 10:15 | 30 | 1 |
| 2026-10-07 | 1m | 10:28 | after_penetration | after_reclaim | 10:28 | 0 | 0 |
| 2026-10-14 | 1m | 08:47 | after_penetration | after_reclaim | 08:47 | 0 | 0 |

## Variants where a wick-only reading changes the event sequence

- Variants whose first wick cross is available before the reclaim: 4.
- 2026-08-07 1m: first wick cross at 08:30 ET, one minute before the first penetration at 08:31; the selected body-close IFVG is not available until 10:05.
- 2026-07-31 1m: first wick cross is available at 10:07, the same availability time as the penetration and before the 10:21 reclaim; the selected body-close IFVG is not available until 10:36.
- 2026-08-07 5m and 15m: first wick crosses at 09:35 and 09:45, respectively, both before the 09:58 reclaim; the selected body-close IFVGs are available at 10:00.
These are sensitivity observations on the selected zones only. They show why the invalidation definition affects chronology; they do not establish wick-only IFVGs or alternative trades.

## Source boundary

The definitive 2026 video says that an FVG on the path is invalidated rather than respected and then used as an IFVG entry trigger. It does not define in the reviewed passage whether invalidation requires a body close beyond the boundary or whether a wick crossing is sufficient. The strict body-close detector used to generate this candidate set is traceable to the historical Bootcamp Day 28 / 2025 IFVG material, which explicitly rejects wick-only penetration. That historical rule is not silently promoted to the definitive 2026 model.

This audit examines only the eleven already-selected candidate FVG zones. It does not discover a new full-session wick-only candidate inventory, choose a POI, infer a target, or determine whether a wick-cross event would be tradable. Wick-only timestamps are sensitivity data, not alternative entries.

## Engineering decision

- Keep the existing Day-28 body-close detector as a versioned historical component.
- Mark its use in B-2026 candidate chronology as an engineering proxy, not a confirmed 2026 invalidation rule.
- Keep all six event adjudications pending until the 2026 IFVG invalidation criterion is supported by primary evidence or manually adjudicated.
- No detector default, signal, backtest or live-order behavior is changed by this audit.
