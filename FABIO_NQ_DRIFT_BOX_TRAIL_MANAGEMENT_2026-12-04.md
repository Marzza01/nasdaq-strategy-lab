# Fabio NQ drift model - box-trailing management component

Date: 2026-12-04

## Source basis

Fabio's 2026-08-19 IQCapital interview (video HUYBdYnXUNc) describes a Nasdaq directional-drift management sequence:

- He moves the stop to risk-free after the second box prints.
- Each subsequent box advances the trailing stop below the previous box.
- He says partial profits reduced gains disproportionately in this NQ model.
- The same source distinguishes this longer drift model from candle-profile scalping and Deep Effort, whose examples have different management.

The source review is recorded in FABIO_OFFICIAL_TOOL_SPECIFICATION_2026-12-03.md, section 8, and FABIO_SOURCE_RULEBOOK_2026-12-01.md, section 251 onward.

## What is implemented

fabio_drift_box_trail.py is an evidence-bounded management review helper. It accepts manually identified box boundaries and timestamps:

1. First box: no stop change is inferred.
2. Second box: stop advances to entry, unless the existing stop is already tighter.
3. Each later box: the caller must provide a stop level strictly below the immediately preceding box and tighter than the existing stop.

The helper rejects lookahead, unordered boxes, non-tick-aligned levels and mismatched trail references. If the source does not provide enough geometry, it returns a manual-review state rather than inventing a stop.

## Explicit limits

- The source does not define a mechanical box-construction algorithm or a universal buffer below a box. Those are manual inputs, not defaults.
- This implementation only encodes the documented long-side sequence; no short-side symmetry is assumed.
- "Risk-to-zero" means stop price at entry only. Fees, slippage, queue priority and fill quality can still produce a net loss.
- No partials are encoded for this particular NQ drift model. This must not be transferred to Deep Effort, which shows partial plus runner, or other Fabio models.
- The component does not simulate fills, create trade signals, authorize orders, or establish performance.

## Verification

Run python -m unittest test_fabio_drift_box_trail test_methodology_integrated_management.
