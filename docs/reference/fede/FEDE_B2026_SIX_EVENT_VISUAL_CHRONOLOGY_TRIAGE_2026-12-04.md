# Fede B-2026 ? six-event visual chronology triage

Date: 2026-12-04

## Scope and result
- Six unique sweep events represented by seven chart rows; 2026-09-25 has 5m/15m alternatives for the same event.
- All seven at-IFVG decision charts were rendered at native resolution and visually inspected.
- One 1m context chart was added for the 2026-07-31 5m IFVG event; it is now rendered and visually inspected at 1400x760. It corroborates the distinct-bar 10:07 penetration and 10:21 reclaim, without adding a strategy adjudication.
- This is chronology/geometry triage only. It does not fill the 210 manual decision fields or adjudicate Fede?s source rules.

| Date | Window | Penetration ? reclaim | IFVG available | Visual chronology |
|---|---|---|---|---|
| 2026-06-03 | ny_am_0930_1100 | 09:50:00 (ny_am_0930_1100) ? 09:50:00 (ny_am_0930_1100) | 09:55:00 (1m) | intrabar_order_ambiguous |
| 2026-10-07 | ny_am_0930_1100 | 10:26:00 (ny_am_0930_1100) ? 10:26:00 (ny_am_0930_1100) | 10:28:00 (1m) | intrabar_order_ambiguous |
| 2026-10-14 | asia_0800_0930 | 08:36:00 (asia_0800_0930) ? 08:36:00 (asia_0800_0930) | 08:47:00 (1m) | intrabar_order_ambiguous |
| 2026-07-31 | ny_am_0930_1100 | 10:07:00 (ny_am_0930_1100) ? 10:21:00 (ny_am_0930_1100) | 10:30:00 (5m) | chronology_only_pass_candidate |
| 2026-08-07 | ny_am_0930_1100 | 08:31:00 (asia_0800_0930) ? 09:58:00 (ny_am_0930_1100) | 10:00:00 (5m) | exclude_from_candidate_window_sample |
| 2026-09-25 | ny_am_0930_1100 | 01:32:00 (outside_strategy_windows) ? 09:30:00 (ny_am_0930_1100) | 10:05:00 (5m) | exclude_from_candidate_window_sample |

## Event-level observations
### 2026-06-03 ? short / prev_week_high 30535.75
- Penetration and reclaim share one OHLC candle; candle data cannot prove their intrabar order. Needs tick/sub-minute data or a source-matched chart/audio adjudication.
- Target proxy: prev_day_low 30317.75, 254.75 points from IFVG inversion close. This remains a geometric proxy, not a source-confirmed target.

### 2026-10-07 ? short / prev_week_high 31282.75
- Penetration and reclaim share one OHLC candle; candle data cannot prove their intrabar order. Needs tick/sub-minute data or a source-matched chart/audio adjudication.
- Target proxy: prev_week_low 30356.50, 892.50 points from IFVG inversion close. This remains a geometric proxy, not a source-confirmed target.

### 2026-10-14 ? long / prev_day_low 30591.25
- Penetration and reclaim share one OHLC candle; candle data cannot prove their intrabar order. Needs tick/sub-minute data or a source-matched chart/audio adjudication.
- Target proxy: prev_day_high 30905.50, 311.75 points from IFVG inversion close. This remains a geometric proxy, not a source-confirmed target.

### 2026-07-31 ? long / prev_week_low 28212.50
- Penetration, reclaim and IFVG all occur inside NY AM on distinct bars. The 5m decision chart shows the 10:07 penetration below 28212.50, 10:21 reclaim, and 10:30 5m IFVG close at 28250.75. The 35-bar 1m context chart is now visually reviewed and corroborates the distinct-bar penetration/reclaim chronology. HTF bias, POI selection, source-specific IFVG rule, entry, stop and actual target remain unadjudicated.
- Target proxy: prev_day_high 28410.00, 159.25 points from IFVG inversion close. This remains a geometric proxy, not a source-confirmed target.

### 2026-08-07 ? short / prev_day_high 29686.25
- Penetration occurs in asia_0800_0930, outside the candidate ny_am_0930_1100 window. Reclaim/IFVG later inside NY AM does not make the original sweep an in-window event.
- Target proxy: prev_day_low 29241.00, 437.75 points from IFVG inversion close. This remains a geometric proxy, not a source-confirmed target.

### 2026-09-25 ? short / prev_day_high 30827.50
- Penetration occurs in outside_strategy_windows, outside the candidate ny_am_0930_1100 window. Reclaim/IFVG later inside NY AM does not make the original sweep an in-window event. The 5m and 15m rows are alternative timeframes of the same 2026-09-25 sweep, not two independent events.
- Target proxy: prev_day_low 30370.75, 433.25 points from IFVG inversion close. This remains a geometric proxy, not a source-confirmed target.

## Summary
- **1/6** unique events has a distinct-bar penetration ? reclaim ? IFVG sequence inside its candidate window (2026-07-31).
- **3/6** have penetration and reclaim in the same OHLC candle (2026-06-03, 2026-10-07, 2026-10-14); the intrabar order is unknown.
- **2/6** have penetration outside the candidate window (2026-08-07, 2026-09-25); later reclaim/IFVG does not convert them into in-window sweeps.
- 2026-09-25 5m and 15m rows are one event, not two independent samples.
- The 2026-07-31 5m decision chart and 1m context chart are both visually reviewed. The 1m chart corroborates the 10:07/10:21 distinct-bar sequence; the 5m chart supports the 10:30 IFVG. HTF bias, POI, IFVG rule, entry, stop and actual target remain unadjudicated.
- The six target proxies are directionally aligned but 159.25?892.50 points away; none is verified as Fede?s selected target.

## Remaining manual adjudication
Daily bias, protected swing selection, external/internal liquidity, HTF structure, POI, OB/Breaker lifecycle, IFVG body-close confirmation, entry, stop, break-even, take-profit and no-trade conditions remain pending. The manual decision fields remain blank; no signals, backtest trades or live orders were created.


## Source-video provenance audit (2026-12-05)

The six events are an independent sample reconstructed from local MNQ market data. The reviewed definitive-2026 Fede video (published 2026-08-27) provides the methodology reference, but the reviewed chart examples are separate August 17, 19 and 20, 2026 examples. None of the six sample dates has a matched replay in that video. The three events dated September 25, October 7 and October 14 also occur after the video's publication date. Therefore source_video_timestamp remains blank intentionally; this is not a missing timestamp to infer. The packet now records source_video_match_status=not_matched_in_reviewed_definitive_2026_video and describes the charts as local MNQ reconstructions. This does not prevent later manual application of the documented methodology, but it prevents attributing the sample charts to Fede or treating them as his narrated examples.
