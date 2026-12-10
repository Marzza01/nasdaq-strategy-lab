# IFVG decision-time discrimination packet - section 184

Date: 2026-12-10. Source IzV6U0RjU7k. Reopened the original local automatic VTT and verified SHA-256 d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e. No new video-frame inspection or independent audio correction in this checkpoint. Earlier visual observations are attributed to their hashed reports.

## Distinct propositions
- M3 14:32-15:00: nonoverlapping first/third candle wicks define FVG formation; invalidation used as entry, threshold unspecified. Formation is not inversion.
- M3 15:11-15:29: alternative hypothetical entries/stop configurations; no actual fill.
- M2 17:29-17:54: POI then one-minute IFVG and continuation. Existing visual samples show wick 17:40, label 17:43, drawing 17:50, later visible body beyond 17:52. The original automatic caption describes entry around 17:52-17:54, not the earlier drawing alone. Video clock and market clock are distinct. Neither wording nor drawing certifies first accepted trigger.
- M1 19:30-19:50: two swept highs, one gap on path, entry on candle close in this example. Candle-close timing does not establish strict close beyond the exact gap edge.

## Discriminating completed-bar intervals (NY clock)
| Model | Local FVG formation bar | Wick observed at completion | Strict body close | Difference |
|---|---|---|---|---|
| M1 | 09:26 | 09:31 | 09:33 | 120 s |
| M1 | 09:31 | 09:33 | 09:33 | 0 s |
| M2 | 09:44 | 09:46 | 09:47 | 60 s |
| M3 | unresolved | unavailable | unavailable | native 30s absent |

First two policies distinguishable only on the two nonempty intervals for these exact local gap hypotheses; zero-difference case cannot distinguish them at completed-bar resolution. The intervals are not trades, trigger permissions or measured tick times. NQ/MNQ are correlated local comparator feeds; exact source instrument/feed, gap selection, acceptance/rejection and prior opportunities remain unknown. A contextual rule is also possible; no assumption of universal binary choice. M3 requires authorized original dated-contract subminute data and source decision evidence. No new data acquired.

## Implementation
Read-only structured packet binds prior reports by hashes, separates market and video clocks, rejects source promotion and conflicting comparator inputs, leaves source identity/decision fields null. No detector or execution changes. 25 focused tests passed (8 new) with warnings as errors; latest full regression 2050 refers to 56ebab2, not this checkpoint. No new backtest, live execution, raw captions or market prices published. Matrix v47 status unchanged. B-2026 blocked; Fabio paused.
