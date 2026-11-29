# Chronological tail diagnostic - 2026-11-29

- Source sessions: 132
- Train partition: 105 sessions through 2026-10-19
- Chronological tail: 27 sessions from 2026-10-20 through 2026-11-25
- Instrument: MNQ, frozen proxy baseline; costs from source execution assumptions.

**Critical limitation:** this is not an untouched out-of-sample test. The sample and variants were previously inspected. No rules or parameters were optimized or changed.

| Variant | Train net | Tail net | Tail avg/day | Tail PF | Tail DD daily | Tail +$1/trade | Tail +$2/trade |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fabio migration | -3709.50 | -816.50 | -30.24 | 0.846 | 1312.00 | -1022.50 | -1228.50 |
| Fabio rejection | -1976.50 | -952.50 | -35.28 | 0.761 | 1120.50 | -1103.50 | -1254.50 |
| Fede IFVG proxy | -4041.00 | -1104.50 | -40.91 | 0.663 | 1310.00 | -1221.50 | -1338.50 |
| Hybrid migration | -497.50 | 12.00 | 0.44 | 1.036 | 194.00 | -2.00 | -16.00 |
| Hybrid rejection | 228.00 | -210.00 | -7.78 | 0.0 | 210.00 | -215.00 | -220.00 |

## Reading the result

- Inactive sessions remain in the daily average denominator.
- Daily drawdown uses session-end realized P&L and does not capture intraday heat.
- Trade closed drawdown is calculated in ledger order, starting at zero.
- Cost stress deducts the additional amount from every executed trade, including losers.
- These are historical proxy variants; this does not validate the full Fede B-2026, Fabio's source strategy, or the hybrid as deployed.
- No live data, paper orders, broker connection, or money was used.
