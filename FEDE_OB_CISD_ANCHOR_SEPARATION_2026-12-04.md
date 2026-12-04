# Fede Order Block / CISD anchor separation

Date: 2026-12-04

## Why this separation matters

The historical sources describe two related but different objects:

1. **Order Block zone (Day 18):** the last opposing candle before MSS/CHoCH. The lesson initially permits discretionary body/wick or full-candle rectangles, later states body-only as the practice in that lesson, and describes 4H-to-1H-to-30m refinement.
2. **CISD reference anchor (Day 34):** the CISD source describes the Order Block candle open as a reference, requires a candle-body close beyond the reference, and also gives an example using the close of the last opposing candle before the first candle in the new direction. The 2025 live backtest describes an opposing candle or series followed by displacement, but does not settle one unique anchor.

A zone boundary and a CISD reference price are not interchangeable. A close beyond the CISD reference is not the same as an OB zone being mitigated or invalidated.

## Candidate reconciliation

The existing six-event engineering inventory retains three zone geometries and four anchor variants. The Day 34 open-of-OB-candle formulation maps only as a candidate to last-opposite-open; the last-opposing-candle-close example maps only as a candidate to last-opposite-close. Neither is selected as canonical. Multi-candle series selection remains unresolved.

## Current inventory

- 42 OB-zone geometry rows (36 primary-event rows)
- 56 anchor-variant rows (48 primary-event rows)
- 0 source-adjudicated OBs
- 0 source-adjudicated CISD anchors
- 0 source-adjudicated Breakers

These are engineering sensitivities, not source-labeled patterns.

## Implementation limits

- Do not promote Day 18's body-only practice to a definitive 2026 rule.
- Do not resolve the OB zone boundary using the CISD anchor.
- Do not treat CISD close qualification as OB mitigation/invalidation.
- Do not infer Breaker formation from an OB/CISD overlap.
- Keep OB, CISD and Breaker detectors disabled pending original chart/audio and definitive-2026 adjudication.
- No trade signals, backtest trades, P&L or live orders are generated.

## Verification

Run python -m unittest test_fede_ob_cisd_anchor_separation test_fede_order_block_primary_review test_fede_cisd_primary_source_review test_fede_b2026_ob_breaker_lifecycle_audit.
