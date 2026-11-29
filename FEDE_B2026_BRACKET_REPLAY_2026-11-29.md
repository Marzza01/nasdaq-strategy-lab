# Fede B-2026: numerical bracket replay scaffold

Date: 2026-11-29

## Scope
The new offline module fede_b2026_bracket_replay.py provides a fixed-bracket MNQ
simulation primitive, tested on synthetic minute-bar paths. It is not a complete
implementation of Fede's strategy and has not replayed the seven historical cases.

The manual evidence validator previously returned tuple-keyed groups that JSON
could not serialize when at least one valid candidate existed. The CLI now emits
a JSON-safe list of date/window/event-ID records; internal grouping is preserved.

## Explicit research assumptions
- Entry reference: first bar open at the confirmed candidate availability time.
  No prior-bar close is used as a simulated fill.
- Fixed stop and target must be finite positive tick-aligned prices; the bracket
  must remain valid at entry after adverse slippage.
- One MNQ contract, 0.25-point tick, USD 0.50 per tick. Commission and adverse
  slippage in whole ticks are supplied explicitly; no zero-cost default.
- Stop gaps use the worse opening price plus adverse slippage. Target gaps
  receive no favorable opening-price improvement.
- When both stop and target are touched in the same bar, assume stop first and
  mark the ambiguity. This is a conservative OHLC assumption, not observed order.
- If neither level is hit, the final window bar closes the position with adverse
  slippage. A complete contiguous minute path to window end is required.
- No inferred break-even trigger, risk-based sizing, quote-aware fills or broker
  execution is implemented. The fixed-bracket scenario must not be substituted
  for the source strategy without evidence.

## Gate
Running py -3 fede_b2026_bracket_replay.py checks readiness only.
Current result: blocked_missing_review; seven expected cases;
historical_replay_executed=false. A completed visual review would still require
numeric stop/target evidence, entry convention, break-even definition, risk
budget, sizing and costs. No historical performance is reported.

## Verification
28 focused tests pass across review validation and the bracket replay module.
Full suite: 423/423 passed. Baselines and strategy signals are unchanged.
