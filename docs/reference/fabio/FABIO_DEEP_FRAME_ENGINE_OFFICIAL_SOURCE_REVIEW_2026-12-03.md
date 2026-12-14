# Fabio ? Deep Frame Engine: official vendor-source review

Date: 2026-12-03

## Primary source
- DeepCharts official LinkedIn post: https://es.linkedin.com/posts/deepcharts_deep-frame-engine-activity-7529500412362760192-tduT
- Presentation: https://www.youtube.com/watch?v=rqNVsUcgroU (Fabervaale - Deep Frame Engine, 59:19, 2026-11-13). Full captions/manual not recovered.

## Confirmed by DeepCharts
- Plots zones/levels with percentages representing probability of being touched during a session.
- Uses more than five years of Nasdaq tick-by-tick data and updates weekly.
- Measures directional-bias persistence and average consecutive-session streak.
- Official post example: RTH long bias average streak of 3.3 sessions.
- Around 50% statistical separation, no levels are drawn; vendor says these conditions are often lateral.
- Vendor says these are historical probabilities, not predictions, and recommends context such as VWAP, Dynamic Walls, GEX or delta.

## Secondary capture evidence ? not official calculation documentation
The OrderFlowFutures guide (https://orderflowfutures.com/en/deepcharts/deep-frame-engine) reports a Session Persistence panel split by RTH/ETH and long/short, with 70-76% hold rates, 3.3-4.1 average streaks and about 60 sessions in one presentation capture. These extra numbers remain secondary observations, not official formula documentation or trade win rates.

## Interpretation for Profile Framing
Deep Frame Engine appears to operationalize part of profile framing as statistics. It is not identical to the discretionary weekly profile-framing process and does not provide timing/entry by itself. A level-touch probability, directional persistence and trade win probability are different measures.

## Still unknown
- Profile distribution calculation and directional-bias derivation.
- Exact touch definition, horizon and probability calibration.
- Hold/streak definition, sample windows and RTH/ETH cohort counts.
- Weekly update mechanics and rolling sample boundaries.
- Full presentation transcript, original chart frames and official calculation manual.
- No strategy engine, signal, backtest or live order created.


## Primary English-caption review ? 2026-12-04

The full 59:18 DeepCharts presentation was recovered and reviewed from its English `en-orig` automatic-caption track (2,943 cues; SHA-256 `9f79eb989fa0f1c1b907a71f849b0eea5e6d22ab81f5a3fce7ba22cf69a452fb`). See `FABIO_DEEP_FRAME_ENGINE_PRIMARY_CAPTION_REVIEW_2026-12-04.md` and `reports/fabio_deep_frame_engine_primary_caption_review_2026-12-04.json`. The presentation adds timestamped evidence for the DFE's session-level level-reach probabilities, RTH/ETH distinction, directional drift persistence, no-edge filter, seven/eight-score reference and the five-minute/time-chart versus range-chart separation. It does not disclose the proprietary profile, touch/acceptance, scoring or calibration formulas. The 11:57 chapter is titled ?Five Candle Rule?, but the automatic caption is incomplete at the exact rule; do not infer its condition.
