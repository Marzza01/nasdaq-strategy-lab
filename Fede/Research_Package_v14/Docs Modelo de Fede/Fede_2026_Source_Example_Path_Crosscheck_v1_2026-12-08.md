# Definitive 2026 source example path crosscheck

Date: 2026-12-08. Source IzV6U0RjU7k. Extend section 122, compare original video M1 and M2 with local minute data. Source footage is from previously hash-verified 2160p VP9 format 625; five newly inspected full-frame samples, 17:39 (1059), 17:42 (1062), 17:45 (1065), 17:54 (1074), 19:36 (1176); three previously reviewed chart crops also inspected. New full frames remain Git-ignored. Not a continuous video or independent human audio verification.

## M2 (19 August 2026)

17:39: 1m chart, cursor on 09:42 and broad higher POI visible; 17:42: narrow rectangle explicitly labeled IFVG, approximate top/bottom y=595/630 in 2104x1184 displayed frame. Its 09:45 candle wick extends beneath the rectangle but body ends above it. 17:45: chart zoomed out, lower horizontal target visible along with rectangle; earlier 5m reviewed frame at 17:30 already shows a lower reference. 17:54: position tool anchored at chart label 09:45, below rectangle; actual additional 1m candles visible. Drawing timestamp is not a fill. Exact selected target price and causal availability not certified.

## M1 (17 August 2026)

19:36 full frame: 1m replay after opening spike and bearish displacement; broad 30m POI retained, lower horizontal line near prior low, position drawing. The lower-timeframe trigger rectangle is not independently marked with unambiguous bounds. 19:30 narration describes two swept highs and unique invalidated FVG. We cannot equate the drawn risk rectangle with the source-selected IFVG.

## Geometric alignment and local leg sensitivity

Manually approximate nine candle-close y coordinates for each of 19:36 and 17:42. Use timestamp labels/one-minute bar spacing, compare local NQ/MNQ/ES closes with separate least-squares affine transformations of price into screen y. Normalize residual RMSE by observed y span. This is descriptive alignment of selected closes, not a statistical identification test; no absolute price-axis calibration, exact feed match, or proof that instrument MNQ is displayed. NQ/MNQ close series similar.

| Case | NQ normalized RMSE | MNQ | ES |
|---|---:|---:|---:|
| M1 | 0.5013% | 0.2179% | 20.0434% |
| M2 | 0.4728% | 0.2024% | 21.1736% |

M1 bounded sample 09:24?09:36, historical strict-close detector on 1m: NQ and MNQ both have two bullish FVGs inverted on the 09:32 candle (available 09:33). Formation candle labels 09:26 and 09:31; strict wick first 09:30 and 09:32 respectively. Restricting the three-candle origin to a local leg starting 09:29 retains only 09:31. This is an illustrative retrospective boundary sensitivity, not an adjudicated source leg, and not a complete count of all FVGs on the source path. ES has one inversion on 09:32. M2 sample 09:36?09:50, NQ/MNQ each have one bullish FVG inverted on 09:46 (available 09:47), formed 09:44 (available 09:45), first strict wick 09:45. Triplet 09:42?09:44 lies within illustrative local leg. Projected y bounds from NQ 594.1/631.9 and MNQ 601.3/630.9 approximately coincide with marked rectangle. ES has no bearish strict inversion on 09:46. These are chart candle labels, not trade fill timestamps.

This strengthens example-level body-close-compatible chronology and identifies a reason why a full-history FVG count may disagree with source narrative. Does not settle whether the source path starts at selected sweep, impulse origin, previous close or another anchor; the later target is not independently price-calibrated. M1 exact source-selected gap unresolved. No mandatory local-leg gate, universal close rule, model classification, signals, trades or execution authorization.

## Reproduction

Tool fede_2026_source_example_path_crosscheck.py, public aggregate and screen-coordinate report reports/fede_2026_source_example_path_crosscheck_2026-12-08.json. Restore licensed local CSV and cached source media. Extract exact frames from reports/_source_video_temp/definitive_2026_strategy.f625_2160p_vp9.mp4 with repo venv imageio_ffmpeg executable: ffmpeg -hide_banner -loglevel error -ss OFFSET -i SOURCE -frames:v 1 -q:v 2 -y data/derived/fede_full_session/source_path_review/full_OFFSET.jpg (offsets above); create directory first. Compare fingerprints; serialization/ffmpeg versions may differ. No raw prices or newly extracted video frames versioned. Focused tests passed; full suite not rerun. Next: test causal local-leg anchors derived from already-confirmed pivots/liquidity rather than retrospective example selections; retain source ambiguity.
