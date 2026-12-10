# HTF session continuity sensitivity - section 190

Date: 2026-12-10. Parent section 189, same hashed NQ/MNQ inputs and 32 record identities. The original automatic caption VTT IzV6U0RjU7k was reopened; SHA-256 d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e matched. Windows 824-838s and 974-986s support 1H/4H/15m trend context and a continuation in the direction of trend. They do not establish chart bucket anchors, pivot width or treatment of session boundaries. Historical Day22 and Day32 remain separately scoped. No new visual or independent audio review.

## Comparison

Same five completed prior weekday sessions and current prefix as section 189; same 15m/60m/240m complete buckets under two anchors, widths 1/2. Alternative compares neighboring observed complete buckets across known session boundaries, without synthesizing missing bars, interpolating prices or forming a candle across a closure. Partial buckets remain excluded. A cross-session pivot becomes observable only when its last right neighbor completes. Reproduced all prior within-session counts, latest pivot origins/availability and structural states before comparing. No inference of chart vendor policy or source-selected swing.

| 4h configuration | Prior sufficient | Alternative sufficient | State changes | Latest pair uses cross-session pivot |
|---|---:|---:|---:|---:|
| w1 session18 | 6/32 | 32/32 | 26 | 32 |
| w1 civil00 | 32/32 | 32/32 | 0 | 6 |
| w2 session18 | 0/32 | 32/32 | 32 | 32 |
| w2 civil00 | 0/32 | 32/32 | 32 | 32 |

All four alternative 4h states sufficient for all records, unanimous for 19/32; remaining 13 differ by width. Both anchors give the same state within each width for these records. Width1: 6 higher highs/lows, 13 mixed/equal, 13 lower highs/lows. Width2: 19 higher highs/lows, 13 lower highs/lows. 15m states unchanged, 60m width1 unchanged, 60m width2 changes in 13 records under both anchors. Counts are correlated record observations, not independent trades or evidence of profitable settings.

## Source boundary and verification

20 focused tests passed (5 new), warnings as errors. Source chart anchor, pivot width, neighbor policy, HTF direction and actual eligibility remain unresolved. No manual trend assertions, orders, signals or backtests created; no raw prices or captions published. Full regression still refers to 56ebab2. B-2026 blocked, Fabio paused. Next: reconcile alignment across timeframes for each engineering variant while keeping source direction unassigned, and seek exact chart settings/visual swing evidence.
