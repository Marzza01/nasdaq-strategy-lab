# Fabio aggressive candle-profile source-bounded review

Date: 2026-12-04

## Primary-source interpretation

Fabio's IQCapital interview (2026-08-19; original English YouTube captions) explicitly separates aggressive candle-profile scalping from the longer intraday drift model. The scalping study reads each candle's value-area migration to understand who is dominating. In the worked sell example, Fabio says he skips a candle when value shifts lower but the candle is green, waits until the candle is red and value again shifts lower, and then considers another position. He also describes one-to-one scalps and occasional one-to-two when absorption is visible.

This supports a source-bounded skip rule: value-area migration, candle direction and delta direction must not conflict; a directional candidate for manual review requires all three to align. The explicit green-candle/lower-value example is a skip even if other context looks attractive. It does not establish a universal numeric magnitude threshold, a fully deterministic entry/stop/target algorithm, or a rule that POC, VAL and VAH must all migrate together on every candle.

Delta direction is part of the three-way directional alignment, but no numeric delta-magnitude threshold is imposed. POC migration is reported separately because the source does not establish that POC, VAL and VAH must all move together as a universal gate. Aggression and absorption remain additional context. The transcript describes zero price progress despite aggressive activity as absorption context, but passive order identity and iceberg confirmation require MBO/BBO evidence that this one-day trade-print archive does not provide.

## Implemented audit

fabio_candle_profile_scalp_review.py:
- restricts the reviewed source model to NQ; it refuses to transfer the candle-profile example to ES;
- compares only adjacent completed 1m/5m candles with complete observed minute coverage;
- resets at session boundaries and never bridges timestamp gaps;
- requires timezone-aware close availability and valid OHLC/profile geometry;
- defines directional value-area migration as VAL and VAH both shifting strictly in the same direction; this is a reproducible engineering proxy, not a confirmed vendor formula;
- classifies three-way value-area/candle/delta agreement as a manual-review candidate and value/candle or delta/value conflict as an explicit skip;
- records POC agreement/opposition separately without turning it into an unverified universal gate;
- emits no trade signal, execution, backtest, P&L or expectancy.

## One-session diagnostic

The sample contains one NQ session (2026-11-09). At 1m, 389 adjacent pairs yielded 73 value/candle conflicts, 44 cases where value and candle agreed but delta opposed, and 208 three-way manual-review candidates. At 5m, 77 pairs yielded 12 value/candle conflicts, 15 delta conflicts and 41 three-way manual-review candidates. These counts are descriptive candidate states, not trades. The audit is therefore an engineering/source-interpretation diagnostic, not a multi-session validation. It must not be used to infer a win rate or profitability. The original visual examples still need manual chart adjudication.

## Verification

Run python -m unittest test_fabio_candle_profile_scalp_review test_fabio_candle_profile_alignment test_fabio_candle_profile_context_review from the project root.

