# Fede B-2026: numerical bracket replay scaffold v3

Date: 2026-11-29

## Scope

The offline module fede_b2026_bracket_replay.py provides a fixed-bracket MNQ
simulation primitive, an optional manually evidenced break-even scenario, and
a contract multiplier. It is not a complete implementation of Fede's strategy.
The bridge to historical MNQ 1m data is documented separately in
FEDE_B2026_SCENARIO_REPLAY_2026-11-29.md.

## Entry and bracket assumptions

- Entry reference can be the first bar open or an explicitly verified boundary
  price supplied by the scenario bridge.
- Inversion-close references must match the previous 1m bar close; next-bar-open
  references must match the next 1m bar open. These checks are performed by the
  scenario bridge, not inferred by the bracket primitive.
- Fixed stop and target must be finite positive tick-aligned prices; the bracket
  must remain valid at the entry reference after adverse entry slippage.
- MNQ tick: 0.25 points; USD 0.50 per tick per contract.
- The scenario bridge supplies the integer contract count calculated from the
  risk budget. Gross P&L and round-trip commission are multiplied by that count.
  Commission and adverse slippage are supplied per contract; no zero-cost default.
- Stop gaps use the worse opening price plus adverse slippage. Target gaps
  receive no favorable opening-price improvement.
- When both stop and target are touched in the same bar, assume stop first and
  mark the ambiguity. This is a conservative OHLC assumption, not observed order.
- If neither level is hit, the final window bar closes the position with adverse
  slippage. A complete contiguous minute path to window end is required.

## Manual break-even scenario

- BE is disabled unless both break-even trigger timestamp and price are supplied.
- The trigger must be timezone-aware, after entry, inside the same session,
  present in the replay path, tick-aligned and between the actual entry fill
  (including entry slippage) and target.
- The trigger is checked against the named minute bar's high/low. It is
  considered confirmed only after that bar completes; the entry-price stop is
  active from the next minute bar. No same-bar intrabar path is invented.
- If the original stop is touched in the trigger bar, the original stop wins.
  If the target is reached in the trigger bar, the target exit occurs before
  any BE stop can activate.
- A stop at entry is not necessarily net break-even: exit slippage and round-trip
  commission can still make the result negative.
- This is a manual scenario convention, not a universal Fede rule. The source
  material does not define a universal BE trigger.

## Sizing limitations

The sizing module estimates contracts from account equity, 0.5-0.7% risk,
stop distance, two-sided slippage and per-contract commission. This is nominal
risk only: gaps can exceed the stop, and broker margin, liquidation and account
rules are not modeled.

## Gate

The bracket primitive's own readiness command checks the visual review gate.
The integrated scenario bridge also requires manually adjudicated valid cases
and a complete numeric execution specification. The default 423-event queue
still has zero ready execution specs; no historical strategy replay has been
executed and no historical performance is reported.

## Verification

- 25 focused bracket replay tests pass.
- 14 execution-specification tests pass.
- 12 scenario-bridge tests pass.
- 5 priority boundary-audit tests pass.
- Full repository suite: 564/564 tests pass.

Synthetic tests validate mechanics only; they do not establish historical
strategy profitability, independent out-of-sample performance, or permission
to trade real money.
