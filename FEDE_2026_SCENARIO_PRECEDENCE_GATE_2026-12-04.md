# Fede definitive 2026 scenario precedence gate

Date: 2026-12-04

## Primary-source rule

The definitive 2026 strategy video (IzV6U0RjU7k) describes an ordered sequence:

1. **M1 — opening manipulation:** first opportunity; a liquidity manipulation near the selected session open must be followed by a relevant POI/FVG reaction and IFVG trigger.
2. **M2 — expansion/continuation:** considered if M1 does not produce a valid entry; follow the directional trend, retrace to a relevant FVG and use lower-timeframe IFVG.
3. **M3 — retracement fallback:** considered only after neither M1 nor M2 has produced a valid entry.

The order is a source-described scenario fallback, not proof that a chart candidate is valid.

## Implemented gate

fede_2026_scenario_precedence.py accepts only explicit manual tri-state adjudications (true/false/None). Unknown earlier scenarios block later priority decisions. M1 wins when valid; M2 is considered only after M1 is false; M3 is considered only after both M1 and M2 are false. The selected scenario is for manual case review only.

## What remains outside the gate

- The gate does not detect manipulation, valid entry, expansion, FVG reaction, IFVG or retracement.
- It does not determine direction, HTF bias, POI quality, exact entry, stop, target or management.
- M3 remains a manual fallback candidate. One 20-Aug example is a counter-directional long retracement in a more-bearish global context; this single illustration is not general permission for countertrend trading.
- The six historical 2026 event cases still require source-chart adjudication.
- No trade, backtest trade, P&L or live order is generated.

## Verification

Run python -m unittest test_fede_2026_scenario_precedence test_fede_2026_htf_alignment test_fede_b2026_execution_spec.

