# Fede protected-swing source protocol

Date: 2026-12-04

## Source-separated findings

- **Protected High:** one historical Day 26 example. SMT aligned with higher-timeframe direction, a downside structure break, and a medium-timeframe FVG/POI reaction are described; the stop is placed above the high.
- **Protected Low:** one separate 2025 checklist example. A low is swept, price reacts from a 5m FVG, and a lower-timeframe IFVG forms. A separate low without a prior liquidity take is explicitly not protected.
- **SMT confluence:** the 2024 definition is correlated-pair divergence where one instrument takes a relevant swing/liquidity level and the other does not take its counterpart. Both instruments do not need to sweep. It is confluence, not a standalone trigger.

## New lifecycle clarification

Day 26 (00:17:15.470-00:18:04.110) explicitly says the SMT is not kept active forever: it remains relevant until the intended movement/objective is reached; after that, the former SMT level becomes liquidity. This is an objective-based expiry for the **SMT confluence** only. It does not define invalidation or expiry of the Protected High/Low swing.

## Six-event review control

The six-event worksheet retains eight decision fields and three reviewer evidence fields per event. All remain blank and all six rows remain pending. The source protocol does not fill them from OHLC candidates or infer protected swings.

## Implementation gates

- Do not derive one protected-swing rule by reversing the other.
- Do not adopt the failed-BOS method attributed to another mentor.
- Keep protected-swing automation and standalone SMT entries disabled.
- Keep 2024/2025 source behavior versioned and separate from definitive 2026.
- No trade signal, backtest trade, P&L or live order is produced.

## Verification

Run python -m unittest test_fede_protected_high_low_primary_review test_fede_protected_swing_source_protocol test_fede_b2026_structure_poi_gallery.
