# Fabio Deep Effort side-specific effort/result study

Date: 2026-12-04

## Source basis

Fabervaale ENG's 2026-02-21 My Signature Orderflow Model video describes the VSA law of effort and result: volume is effort, price movement is result. Heavy effort with weak result can mark a potential absorption/decision area; low effort with strong result suggests the path of least resistance. The source also describes equal buyer/seller effort with asymmetric price result (one side absorbed, the other rewarded), trigger areas on retest, daily-bias gating, and taking profit when an opposite area suggests the current pressure is exhausted.

The proprietary Deep Effort script additionally uses order granularity. This local study does not have that granularity, so it must not claim passive absorption or reproduce Deep Effort.

## Implemented extension

fabio_deep_effort_vsa.py now includes classify_aggressor_reward:
- compares executed bid-side and ask-side volume to caller-supplied balanced/dominance bands;
- reports which side's aggression was rewarded by the signed close-open price result;
- labels the opposite side only as an unrewarded-side candidate;
- never claims passive absorption, iceberg replenishment, queue changes or proprietary order-level granularity.

fabio_deep_effort_side_study.py applies the feature to the existing NQZ6 2026-11-09 reconstructed 40-tick high-low span bars. Total-volume VSA uses a causal prior-20-completed-bar median reference; the current bar is excluded. Three VSA configurations and twelve side-effort configurations are reported together rather than selecting an optimized threshold.

## One-session diagnostic

- 1,711 reconstructed span rows: 1,710 complete, one incomplete tail excluded.
- 1,690 bars have a prior-20 median volume reference; first 20 are warmup.
- Central total-volume VSA parameters: 3 high-effort/weak-result observations, 382 low-effort/strong-result observations, 1,305 unclassified.
- Conservative VSA parameters: 1 high-effort/weak-result, 198 low-effort/strong-result, 1,491 unclassified.
- Permissive VSA parameters: 12 high-effort/weak-result, 592 low-effort/strong-result, 1,086 unclassified.
- Baseline side parameters (ask/bid balance 0.80-1.25, dominance 1.50, minimum result 4 ticks): 761 balanced-effort/result-asymmetry observations, 450 mixed-effort directional results, 426 dominant-aggression/reward-aligned, 59 dominant-aggression/not-rewarded, four dominant-aggression/weak-result and eight balanced/weak-result.
- Across the twelve side configurations, balanced-effort/result-asymmetry counts range from 363 to 767; dominant-aggression/not-rewarded counts range from 15 to 61.

These are descriptive feature counts, not passive-absorption events, exhaustion confirmations, trades or performance statistics. The large sensitivity spread confirms that thresholds materially change labels.

## Limits

- The reconstructed 40-tick high-low span bars are not the vendor's proprietary DeepCharts 40 Range bars.
- Only one NQZ6 session is available; no multi-session validation.
- Bid/ask executions are coarse aggressive-flow proxies; no MBO, resting orders, queue updates, iceberg evidence or order granularity.
- No source-defined numerical threshold, minimum result, balance ratio or dominance ratio exists in the video.
- No pre-framed POI, profile/IVB bias labels or original chart-by-chart manual adjudication exists in the sample.
- Exhaustion remains contextual: the video describes an opposing Deep Effort area as a reason to consider taking profit, but does not define a universal numeric exhaustion classifier.
- No forward returns, fills, stops, targets, P&L, expectancy, signal or live order is produced.

## Verification

Run test_fabio_deep_effort_vsa and test_fabio_deep_effort_side_study. The extension is descriptive and does not complete A07; passive absorption/exhaustion validation remains blocked on authorized MBO-capable data and original visual review.
