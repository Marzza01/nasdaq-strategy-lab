# Fede B-2026: numerical bracket replay scaffold v2

Date: 2026-11-29

## Scope
The offline module \`fede_b2026_bracket_replay.py\` provides a fixed-bracket MNQ
simulation primitive and an optional, separately evidenced manual break-even
scenario. It has only been exercised on synthetic minute-bar paths. It is not a
complete implementation of Fede's strategy and has not replayed the historical
423-event queue or the seven earlier visual-priority cases.

## Fixed-bracket assumptions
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

## Manual break-even scenario
- BE is disabled unless both \`break_even_trigger_at\` and
  \`break_even_trigger_price\` are explicitly supplied.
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
  commission can still make the result negative. The report separates gross
  after-slippage P&L from net P&L after commission.
- This is a manual scenario convention, not a universal Fede rule. The source
  material does not define a universal BE trigger.

## Gate
Running \`py -3 fede_b2026_bracket_replay.py\` checks readiness only.
Current result: blocked_missing_review; seven expected cases;
\`historical_replay_executed=false\`. A completed visual review would still
require numeric stop/target evidence, entry convention, explicit BE/no-BE
scenario, risk budget, sizing and costs. No historical performance is reported.

## Verification
20 focused bracket replay tests and 14 execution-specification tests pass.
The full repository suite is run separately after this change. All replay
scenarios remain synthetic; no historical trade or profitability claim is made.
