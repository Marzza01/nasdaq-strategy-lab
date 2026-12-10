# Expanded HTF context - section 189

Date: 2026-12-10. Parent individual queue section 188, same hashed NQ/MNQ minute input. All 32 records retained, 24 distinct instrument/cutoff pairs. Five complete prior weekday 18:00-17:00 NY session proxies plus current completed prefix: 7831-7853 observed minutes per record. No interpolation or joining across closed sessions. No official calendar/feed authentication.

## Results
12 engineering configurations per record (15m/60m/240m, pivot widths 1/2, session-18:00 and civil-00:00 bucket anchors). Full buckets only; pivot neighbors must be within the same session; compare last two confirmed highs and lows across sessions. No pivot formed/confirmed using future data. No source chart configuration assumed.

| TF | Bounded width 1 | Expanded width 1 session18 | Expanded width 1 civil00 | Expanded width 2 either anchor |
|---|---|---|---|---|
| 15m | 21/32 sufficient | 32/32 | 32/32 | 32/32 |
| 60m | 19/32 sufficient | 32/32 | 32/32 | 32/32 |
| 240m | 0/32 sufficient | 6/32 | 32/32 | 0/32 |

4h civil00 width1 states: 6 higher highs/lows, 13 mixed/equal, 13 lower highs/lows. No record sufficient across all four 4h configurations. Wider history changes observable structure but not source bias. Separate 20-prior-session sensitivity at fixed 09:33 NY on Aug17/19/20 for both feeds (six snapshots, not source decision cutoffs): width1 session18/civil00 states respectively higher/higher, higher/mixed, mixed/lower; width2 insufficient in all six for both anchors. Width2 constrained by few complete within-session 4h buckets and strict pivot definition; this does not establish that source 4h structure is unavailable. No selection of anchor or width based on favorable outcomes.

## Validation and scope
14 focused tests passed (8 new), warnings as errors. No new source assertions, bias, alignment, signals, trades or backtests. No raw prices published. No new audiovisual inspection. Full regression remains 2050 at 56ebab2. B-2026 blocked, Fabio paused. Next: assess source chart session/anchor provenance and review cross-session pivot variants as explicit comparators, not presumed source rules.
