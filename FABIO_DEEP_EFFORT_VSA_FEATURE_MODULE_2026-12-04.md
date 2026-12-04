# Fabio Deep Effort ? source-bounded VSA feature module

Date: 2026-12-04

## Primary-source basis

Fabio's "My Signature Orderflow Model" (2026-02-21; video ID Khgj5q1-ln8) describes a separate Deep Effort model family grounded in the Volume Spread Analysis law of effort and result:

- Volume represents effort/participation; price movement is the result.
- Heavy effort with weak or absent price progress suggests a potential passive-absorption/decision area.
- Low effort with strong price progress suggests the path of least resistance has shifted in that direction.
- The trigger is evaluated at a pre-framed point of interest, paired with Profile Framing or IVB bias.
- Counter-bias candidates are skipped. Areas that close through and do not retest within the timing window are unfilled and are not chased.
- The video illustrates partial profit and a runner; the example is not a universal management rule.

The source review is recorded in FABIO_OFFICIAL_TOOL_SPECIFICATION_2026-12-03.md, section 9, and FABIO_SOURCE_RULEBOOK_2026-12-01.md.

## What is implemented

fabio_deep_effort_vsa.py now adds three narrowly scoped, deterministic components:

1. classify_effort_result: compares observed volume to a caller-supplied reference volume and price progress to caller-supplied weak/strong result boundaries. It only returns the two qualitative source relationships or an unclassified result.
2. classify_aggressor_reward: compares executed bid/ask effort with signed price result. It can describe balanced-effort/result asymmetry and rewarded/unrewarded aggressor candidates, but cannot prove passive absorption or access order granularity.
3. evaluate_context_gate: requires a pre-framed POI, bias alignment, a confirmed retest and an in-window retest before a candidate is eligible for manual review.

## Explicit limits

- The numeric thresholds are mandatory caller-supplied research parameters. They are not claimed to be Fabio's thresholds.
- A high-effort/weak-result observation is only a potential absorption/decision area. Executed prints do not prove passive resting-order absorption.
- Side-specific bid/ask effort labels are caller-thresholded candidates; an unrewarded aggressor is not proof of passive absorption.
- The module does not reconstruct order granularity, iceberg orders or passive liquidity. Those require authorized MBO data and a validated order-book decoder.
- This is not a reproduction of the proprietary Deep-M Effort NQ 40-Range indicator, nor the separately documented NASDAQ Effort study.
- No entry, stop, target, backtest trade, automated signal or live order is generated.
- Partial-plus-runner management remains an example-specific source observation and is not encoded as a universal rule.

## Verification

Run the unit tests test_fabio_deep_effort_vsa, test_fabio_deep_effort_side_study and test_fabio_orderflow_features. See FABIO_DEEP_EFFORT_SIDE_EFFORT_STUDY_2026-12-04.md.
