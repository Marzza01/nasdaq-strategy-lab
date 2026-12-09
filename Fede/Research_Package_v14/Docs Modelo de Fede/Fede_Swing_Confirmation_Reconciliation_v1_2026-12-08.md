# Frozen causal swing references and confirmation reconciliation

Date: 2026-12-08.

Historical source boundaries: Day 9 (03:47-03:55) describes a close beyond the relevant high/low for BOS; Day 13 (06:39-07:05) asks which high caused the relevant low; Day 47 illustrates a causal swing and lower-timeframe internal structure. These caption-derived historical examples do not select the definitive 2026 pivot width, external range or break rule.

Protected High: Day 26 (15:31-16:38) illustrates aligned SMT, downside structure break and FVG/POI reaction, with stop above the high. Protected Low: 2025 checklist (15:00-16:00) illustrates a swept low, 5m FVG reaction and lower-timeframe IFVG; the separate negative example (21:00-22:00) lacks prior liquidity take. These are not symmetric universal rules. Day 26 SMT expiry at the intended objective is distinct from protected-swing expiry. The other mentor's failed-BOS rule is excluded.

## Reconciliation

Input is the previously generated causal swing audit (151 rows, seven IFVG event variants, six unique sweep groups). Group by event variant, chart timeframe, side, pivot start and price. Preserve width-specific confirmation timestamps, first strict wick and close events, and pre-penetration/decision states. Do not use an earlier confirmation from one width to satisfy a different width. Do not merge the September 25 alternative decision with the primary event.

| Observation at decision | Unique event/pivot references |
|---|---:|
| No strict wick breach | 41 |
| Wick and close beyond on same bar | 44 |
| Wick only | 14 |
| Wick then close beyond on later bar | 17 |
| Total | 116 |

35 references occur under both pivot widths; all 35 have different confirmation times but agree on observed transitions. 15 references change state between freeze and decision (14 from no breach to same-bar wick/close, one from wick-only to later close). The other 101 keep their observed classification. These counts are per event variant and pivot identity, not independent trades or source-confirmed causal swings. Same classification is not proof of identical availability. A no-breach observation is not proof of protected status or uninterrupted data coverage.

The new tool rejects inconsistent identity, timestamps, retroactive observations and duplicate width rows. It compares existing OHLC-derived evidence rather than recomputing original OHLC. The protected-swing worksheet remains unchanged and no automatic selection, BOS/CHoCH/MSS label, lifecycle, signal or backtest is enabled.

Output: reports/fede_swing_confirmation_reconciliation_2026-12-08.json. F01-01/F01-04 remain PARTIAL; definitive 2026 swing qualification, protection, expiry and structural promotion remain unresolved.
