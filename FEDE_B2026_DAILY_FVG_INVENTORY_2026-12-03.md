# Fede B-2026 - Daily FVG candidate inventory

Date: 2026-12-03

Day 32 describes Daily internal liquidity as a three-candle FVG. This report creates a transparent geometric candidate inventory from complete nominal 1380-minute futures-session bars (complete early-close sessions may be 1140 minutes); it does not select relevant FVGs or define their lifecycle.

- Total candidates: 88
- Event-context rows formed by each decision: 242
- Source history: 2026-05-26 to 2026-11-25 (truncated before start)
- Daily session: nominal 18:00-17:00 ET / 1380m; complete early-close sessions may be 1140m

| Symbol | Candidates | Bullish | Bearish |
|---|---:|---:|---:|
| MNQ | 32 | 15 | 17 |
| NQ | 31 | 15 | 16 |
| ES | 25 | 13 | 12 |

## Source session coverage

| Symbol | Daily rows | Complete sessions | Incomplete sessions excluded from FVG triples |
|---|---:|---:|---:|
| MNQ | 132 | 132 | 0 |
| NQ | 132 | 131 | 1 |
| ES | 132 | 125 | 7 |

## Event context

| Date | MNQ Daily FVGs | NQ Daily FVGs | ES Daily FVGs | Pre-decision history truncated |
|---|---:|---:|---:|---|
| 2026-06-03 | 0 | 0 | 1 | yes |
| 2026-07-31 | 11 | 10 | 8 | yes |
| 2026-08-07 | 13 | 12 | 11 | yes |
| 2026-09-25 | 21 | 20 | 15 | yes |
| 2026-10-07 | 22 | 21 | 16 | yes |
| 2026-10-14 | 23 | 22 | 16 | yes |

## Interpretation limits

- A candidate is formed only after the third daily session bar has closed; event context excludes any candidate formed after the event decision.
- The formula is geometric: bullish when third-bar low exceeds first-bar high; bearish when third-bar high is below first-bar low.
- The current sample starts 2026-05-26. June 3 has zero MNQ/NQ candidates inside the available sample, but earlier Daily FVGs may exist outside the sample.
- No candidate is declared active, unfilled, mitigated, invalidated, relevant, target, or selected.
- No source-chart adjudication, trade signal, backtest trade, or live order is produced.

- Candidate CSV: reports/fede_b2026_daily_fvg_candidates_2026-12-03.csv
- Event context CSV: reports/fede_b2026_daily_fvg_event_context_2026-12-03.csv
- Event summary CSV: reports/fede_b2026_daily_fvg_event_summary_2026-12-03.csv
- Summary JSON: reports/fede_b2026_daily_fvg_inventory_2026-12-03.json
