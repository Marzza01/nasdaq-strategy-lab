# Trade-level exclusive A/B/C portfolio replay

Date: 2026-11-29 | Research-only | One MNQ position at a time

- Source sessions: 132 (2026-05-26 to 2026-11-25)
- Frozen source SHA-256: 39305de94fd39e5cb3e4fbce8991e8cc1911fef3bb8d51a9f1934fdc3427cc9b
- Candidate trades across five proxies: 2126
- Independent-book aggregate net (five full-size books): USD -13068.00

## Neutral first-entry policy

The earliest executable entry is accepted. Exact simultaneous entry ties are all rejected. Any entry during an open position is skipped. An exit occupies its full 1-minute exit bar.

| Metric | Result |
|---|---:|
| Selected trades | 1734 |
| Skipped candidates | 392 |
| Skipped while a position was open | 225 |
| Simultaneous tie groups rejected | 73 |
| Net P&L | USD -10796.00 |
| Trade-level PF | 0.76203 |
| Win rate | 36.5629% |
| Max closed-trade drawdown | USD 11109.50 |
| Max consecutive losses | 16 |
| Positive / negative / flat sessions | 39 / 93 / 0 of 132 |
| Negative months | 7 / 7 |

### Selected trade count by proxy

- A_migration_breakout: 771
- A_value_rejection: 586
- B_refined_baseline: 376
- C_migration_context: 1
- C_rejection_context: 0

### Monthly result under the neutral policy

| Month | Net USD |
|---|---:|
| 2026-05 | -364.50 |
| 2026-06 | -3213.00 |
| 2026-07 | -1388.50 |
| 2026-08 | -1850.50 |
| 2026-09 | -1185.00 |
| 2026-10 | -306.00 |
| 2026-11 | -2488.50 |

## Cross-model overlap pairs

| Model | A_migration_breakout | A_value_rejection | B_refined_baseline | C_migration_context | C_rejection_context |
|---|---:|---:|---:|---:|---:|
| A_migration_breakout | 0 | 111 | 58 | 15 | 2 |
| A_value_rejection | 111 | 0 | 119 | 13 | 21 |
| B_refined_baseline | 58 | 119 | 0 | 59 | 18 |
| C_migration_context | 15 | 13 | 59 | 0 | 2 |
| C_rejection_context | 2 | 21 | 18 | 2 | 0 |

## Fixed-priority sensitivity (all 120 permutations)

| Metric | Result |
|---|---:|
| Positive-net priority orders | 0 / 120 |
| Net minimum | USD -11453.50 |
| Net 5th percentile | USD -11453.50 |
| Net median | USD -11286.75 |
| Net 95th percentile | USD -11020.00 |
| Net maximum | USD -11020.00 |
| Trade count min / median / max | 1804 / 1805.0 / 1806 |

The priority orders are not ranked or selected. A positive maximum is not evidence of a valid strategy.

## Standalone frozen proxies

| Proxy | Trades | Net USD | PF |
|---|---:|---:|---:|
| A_migration_breakout | 827 | -4526.00 | 0.78789 |
| A_value_rejection | 699 | -2929.00 | 0.833688 |
| B_refined_baseline | 518 | -5145.50 | 0.638506 |
| C_migration_context | 61 | -485.50 | 0.703602 |
| C_rejection_context | 21 | 18.00 | 1.035714 |

## Limitations and controls

- The five models are research proxies, not authenticated reproductions of the proprietary strategies.
- All 132 sessions were previously inspected during development; no result here is out-of-sample.
- The source outcomes were simulated from 1-minute OHLC bars; intrabar ordering, bid/ask spread, queue position, latency and real fills are unknown.
- One-minute exit-bar occupancy is conservative but cannot recover the true intrabar exit instant.
- C variants derive from A/B logic; treating them as competing signal sources does not make them independent strategies.
- This diagnostic does not optimize model weights, risk, parameters or entry/exit rules.
- A positive outcome under any priority permutation would be a selection-sensitive in-sample artifact until independently validated.
- Source ledgers already include the frozen one-MNQ trade P&L, $1.50 round-trip fee and 0.25-point per-side slippage; no extra cost is added.
- Each trade's exit timestamp is interpreted as the start of its 1-minute exit bar; the position is held until that bar ends.
- At most one position is active across all five research proxies.
- Signals whose entry falls during an open position are discarded, not queued or shifted to a later price.
- Exact simultaneous entry ties are all discarded in the neutral policy to avoid inventing model priority.
- The 120 fixed-priority permutations are a sensitivity envelope only and are not used to select a profitable ordering.

## Reproducibility

Run py -3 exclusive_portfolio_replay.py. Outputs: reports/exclusive_portfolio_replay_2026-11-29.json, reports/exclusive_portfolio_selected_trades_2026-11-29.csv, and reports/exclusive_portfolio_skipped_trades_2026-11-29.csv.

No strategy parameters were changed. No broker, orders or live feed are connected.


## Conclusion for model development

Under this neutral single-position policy, the portfolio remains materially negative. The five proxies do not become profitable by competing for one MNQ slot. All 120 fixed model-priority permutations are negative, so no arbitration order is selected. The seven monthly results are also negative. This closes the current in-sample portfolio-mixing hypothesis; it does not prove that the authors' complete strategies are unprofitable, because the source implementations remain proxies.

The next useful evidence is not another priority optimization on the same 132 sessions. It is (1) manual, source-backed adjudication of the seven Fede B-2026 candidates, and (2) additional licensed, dated-contract Fabio order-flow sessions. No paid data, live feed, broker or real-money execution is authorized by this report.

## Verification

The 16 focused tests for this replay pass. The source SHA-256 is pinned to the previously audited frozen ledger. Full repository suite: 477/477 tests passed. This verifies software behavior, not profitability.
