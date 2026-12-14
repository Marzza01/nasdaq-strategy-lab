# F01 / A01 visual source audit - 2026-12-03

## A01: new source and visual inspection

Source: https://www.chartfanatics.com/strategies/auction-market-strategy (accessed 2026-12-03), a public playbook credited to Fabio Valentini. It is a publisher's presentation of his methodology, not an independently verified verbatim transcript, complete execution specification, or audit of trading performance.

All four linked PNGs were downloaded to the remote machine's temporary directory and visually inspected. No images are included in the Git repository or distributed. CDN prefix: https://cdn.prod.website-files.com/688bb7e417c433d44be361dd/

| Image suffix | SHA-256 | Visible evidence |
|---|---|---|
| 68cb46c7a0bc318b4bb415c6_30cc3353.png | 3157817ada1a0f9c548c2c4cd171f7da1f633e76a5e56d12ad83447bc86d71da | NQ-202509, 5m; boxed distribution, upward breakout, later price reversal. |
| 68cb46c7a0bc318b4bb415cc_fa3f38e7.png | a78c51d93262977d4c334a18cc9054bacea6ded81ec6dc0efeaa03b09c51572b | NQ-202509, 1m; impulse-anchored profile, horizontal marked zone, colored trade bubbles, pullback. |
| 68cb46c7a0bc318b4bb415c9_d8f3c003.png | 813d977c23b8ce01430d00ca6c92052497b9763156b66cd64c0c640b048e7b35 | NQ-202509, 1m; additional marked zones, rising price with green/red bubbles, subsequent downward move. |
| 68cb46c7a0bc318b4bb415cf_ba8c58fc.png | bf8c233179b83c5e2c585b6e9ea589d80f1c012b9f5eaeabe9b6c40069e65435 | Same overall 5m chart as image 1, annotated with POC and value area. Does not independently demonstrate the stated mean-reversion execution. |

The narrative separates trend continuation after displacement from failed-breakout mean reversion. The former uses an impulse profile and confirmation on a return to an LVN; the latter requires return inside balance and describes a profile of the reclaim leg. The trend target paragraph points to a prior balance POC, but its example describes exiting as opposing aggression appears. Stop descriptions also differ between print-relative rules and example zones/swings. Preserve these distinctions; do not impose a single fixed exit or stop. Model-specific reference selection and quantitative thresholds remain unresolved.

## Evidence limitations and next acceptance criteria

- VERIFIED: source retrieval, image identities and the visible annotations described above.
- PROVISIONAL: the publisher's examples are consistent with layered market-state/location/aggression review. Static retrospective charts cannot establish what was known at decision time, exact trade prints, precise time zone, order fills or confirmed acceptance. Chart 4 is not an independent mean-reversion example.
- PENDING: independent source example of the failed-auction sequence, exact profile reference and acceptance judgment, original source video/audio review, multi-session ticks, comparison against raw-data replay. Do not import the publisher's statistical or marketing claims as project evidence. Do not equate colored bubbles with a validated Big Trades implementation. No task closed.

## F01: alternative original lesson located

Fede's older official video, Daily Bias - How to Find the Daily Address (2023-12-20): https://www.youtube.com/watch?v=zk7G3yESyEI. Public metadata and remote watch page confirm identity and an available Spanish automatic-caption track. Request to the advertised caption endpoint returned zero bytes; alternate public transcript route also inaccessible. No rule extraction or visual confirmation from this lesson. The 2026 definitive strategy and existing archived rulebook retain priority over the older source. Unverified third-party course copies not adopted as original-author evidence. F01 remains in progress.

## Project restrictions

No new model, signal, P&L, backtest, parameter tuning, purchase, mixed strategy or real-money execution. Task tracker updated with both source findings; no status promotions. Only documentation/tracker changes.
