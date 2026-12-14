# Fede 2025 - version-scoped Daily Bias calculator

Date: 2026-12-04

## Source rule

Fede's 2025 four-step checklist states:
- A completed Daily candle close above the previous day's high supports a bullish PDCC component.
- A completed Daily candle close below the previous day's low supports a bearish PDCC component.
- PDCC is not a complete Daily Bias decision by itself: Day47 shows a prior Daily close above a reference high while Daily structure remains bearish, and Fede says to follow structure.
- The July source explicitly says the PDCC and 4H trend/liquidity approaches can act in conjunction.
- The exact 4H causal-swing selector and precedence when the two readings disagree are not fully defined.

The 2025 source review is recorded in FEDE_DAILY_BIAS_HTF_CONTEXT_REVIEW_2026-12-04.md.

## Implementation

fede_daily_bias_2025.py implements only the historical PDCC/PDH/PDL component, not the full Daily Bias methodology. Its daily_bias field is retained as a compatibility alias for the PDCC component; pdcc_component_bias, daily_bias_complete=False and classification_scope make the limited scope explicit. A close inside or exactly at the previous day's range is non-directional. Both daily candles must be explicitly marked complete. Optional 4H context is a caller-supplied manual label; the helper reports agreement/conflict but does not calculate 4H trend, causal swings or liquidity. The output marks the two source methods as usable together. Its no-automatic-override behavior is an engineering safeguard because source precedence in a conflict is unresolved, not a claim that Fede's 4H method is subordinate.

## Version boundary

The definitive 2026 strategy captions explicitly reference 1H/4H/15m trend alignment but do not establish that the 2025 PDH/PDL formula remains a mandatory current rule. This calculator therefore returns applicable_to_definitive_2026_model=False and never creates a signal.

## Limits

It does not implement the 4H trend/liquidity method, select causal swings, calculate 2026 Daily Bias, market structure, liquidity, POIs, entries, stops, targets, performance or orders. Use source-reviewed completed daily candles and manually reviewed 4H context only.

## Verification

Run python -m unittest test_fede_daily_bias_2025 test_fede_daily_bias_htf_context_review.
