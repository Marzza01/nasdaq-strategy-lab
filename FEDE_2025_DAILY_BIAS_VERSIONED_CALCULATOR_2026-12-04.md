# Fede 2025 - version-scoped Daily Bias calculator

Date: 2026-12-04

## Source rule

Fede's 2025 four-step checklist states:
- A completed Daily candle close above the previous day's high supports bullish Daily Bias.
- A completed Daily candle close below the previous day's low supports bearish Daily Bias.
- 4H structure and liquidity can supplement or confirm the Daily direction.

The 2025 source review is recorded in FEDE_DAILY_BIAS_HTF_CONTEXT_REVIEW_2026-12-04.md.

## Implementation

fede_daily_bias_2025.py implements only that historical, version-scoped rule. A close inside or exactly at the previous day's range is non-directional. Both daily candles must be explicitly marked complete. Optional 4H context is reported as agreeing, conflicting or non-directional; it never overrides the calculated Daily label.

## Version boundary

The definitive 2026 strategy captions explicitly reference 1H/4H/15m trend alignment but do not establish that the 2025 PDH/PDL formula remains a mandatory current rule. This calculator therefore returns applicable_to_definitive_2026_model=False and never creates a signal.

## Limits

It does not calculate 2026 Daily Bias, market structure, liquidity, POIs, entries, stops, targets, performance or orders. Use source-reviewed completed daily candles only.

## Verification

Run python -m unittest test_fede_daily_bias_2025 test_fede_daily_bias_htf_context_review.
