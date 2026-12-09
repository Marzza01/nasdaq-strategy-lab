# Fede liquidity hierarchy: causal inventory reconciliation

Date: 2026-12-08.

## Historical source boundary

Day 13 06:39-07:50 describes internal liquidity relative to the causal swing and liquidity above/below swing extremes. Day 22 16:36-17:08 identifies Daily FVGs as Daily internal liquidity and Daily highs/lows as external liquidity; Day 32 00:00:30-00:01:11 independently describes the Daily three-candle FVG. Day 26 18:13-18:24 contrasts the relevance of a 3m swing low with a prior-day low. See FEDE_DAY13_DAY22_DAY26_LIQUIDITY_HIERARCHY_CROSSCHECK_2026-12-05.md. These are historical caption-derived definitions; a Daily external reference is not automatically the selected external range, and a generic HTF pivot is not necessarily a protected swing. No numerical relevance weights, exact lifecycle or automatic selection order are specified. No mandatory transfer to definitive 2026.

## Reconciliation of existing causal inventories

New tool fede_b2026_liquidity_hierarchy_inventory.py joins the previously computed prior-period target inventory, Daily FVG event context and summary, and confirmed 15m/1H/4H pivot review (widths 1 and 2). Uses six primary sweep events, not the seventh alternate IFVG variant. All timestamps are checked against the original candidate decision. For Daily zones use MNQ only; NQ and ES remain separate cross-market references. HTF pivot prices and prior-period levels are grouped by exact price with all reference origins retained, never collapsed into a single claimed liquidity type.

| Date | MNQ Daily FVG candidates | Entirely ahead | Positive-width overlap with existing proxy path | Unique directional point prices | HTF point prices strictly before proxy |
|---|---:|---:|---:|---:|---:|
| 2026-06-03 | 0 | 0 | 0 | 3 | 1 |
| 2026-07-31 | 11 | 11 | 0 | 8 | 0 |
| 2026-08-07 | 13 | 5 | 5 | 7 | 5 |
| 2026-09-25 | 21 | 21 | 2 | 5 | 3 |
| 2026-10-07 | 22 | 21 | 2 | 5 | 4 |
| 2026-10-14 | 23 | 2 | 1 | 8 | 5 |

A Daily zone entirely ahead has both boundaries strictly beyond the decision price in the candidate direction. Positive-width overlap with the open price segment toward the original proxy is geometry only, not proof of mitigation, reaction, relevance or a valid objective. A directional HTF point before proxy lies strictly between decision close and original proxy. It may already have been reached; the upstream HTF snapshot does not establish its untaken status. The existing July 31 prior-period proxy was previously touched in the observed session; no automatic replacement. Daily history begins May 26; June 3 zero candidates does not prove no older gaps existed.

Five of six events contain directional Daily zones ahead; four have positive overlap with proxy path. Five have nearer HTF pivot candidates. The original nearest favorable day/week proxy is not a complete source-supported target universe. The new tool does not recompute OHLC, reconstruct original audio or adjudicate any source event. Equal highs/lows, session pivots and opening-range research remain in other inventories; this is not exhaustive. No target, protected swing, external range, or trade selected. No new backtest or signal.

Output: reports/fede_b2026_liquidity_hierarchy_inventory_2026-12-08.json. F01-01/F01-02/F01-06 remain PARTIAL. Daily internal/external historical definitions remain source-scoped; definitive 2026 selection blocked pending matched source evidence.
