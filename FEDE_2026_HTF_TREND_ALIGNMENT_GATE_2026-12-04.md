# Fede 2026 ? conservative HTF trend-alignment gate

Date: 2026-12-04

## Source boundary

The definitive 2026 strategy review records explicit alignment with 1H, 4H and 15m trend. The same source describes M1 (opening manipulation) and M2 (expansion/continuation) as trend-direction scenarios. M3 is a retracement fallback; its visual example is counter-directional, but one example does not establish a general countertrend permission.

The separate historical Daily Bias review records 2024/2025 previous-day-close and previous-day-high/low rules. The definitive 2026 captions do not establish that old formula as a mandatory 2026 filter.

Primary project references:
- FEDE_DEFINITIVE_2026_MODEL_FRAMEWORK_POI_REVIEW_2026-12-04.md
- FEDE_DAILY_BIAS_HTF_CONTEXT_REVIEW_2026-12-04.md

## What is implemented

fede_2026_htf_alignment.py accepts source-reviewed/manual 1H, 4H and 15m direction annotations and reports whether they are aligned, mixed or insufficient.

- M1/M2 expose a context direction only when all three reviewed labels agree.
- Mixed or non-directional context remains a manual-review case.
- M3 always remains manual review; the one counter-directional example is not generalized.
- Historical PDH/PDL Daily Bias is not silently imported into the definitive 2026 model.

## Limits

This helper does not calculate HH/HL, LL/LH, swings, market structure, Daily Bias or a trend label from OHLC candles. It does not choose a POI, detect liquidity, confirm IFVG, authorize an entry, create a signal or submit an order. Every direction annotation must be adjudicated separately against the source charts and evidence.

## Verification

Run test_fede_2026_htf_alignment and test_fede_daily_bias_htf_context_review.
