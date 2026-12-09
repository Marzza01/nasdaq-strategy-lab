# Definitive 2026 IFVG - source availability and targeted visual reconciliation

Date: 2026-12-08

Status: VISUAL_EVIDENCE_AVAILABLE; EXAMPLE_LEVEL_REVIEW_PARTIAL; unresolved_body_vs_wick.

## Provenance correction

The 7-Dec adjudication v2 correctly describes the Descript composition as audio-only, but its claim that visual evidence is unavailable for the source as a whole is superseded. Original YouTube video IzV6U0RjU7k (2026-08-27) is present in the local cache as 2160p VP9, 1,231,282,568 bytes, with SHA-256 matching the existing 5-Dec manifest. The retained Spanish automatic caption track also matches its manifest hash. Five previously versioned 4K frames were independently opened and their byte counts and SHA-256 hashes verified. The video itself remains local, not uploaded in this change.

Manifest: reports/fede_definitive_2026_primary_visual_evidence_2026-12-05/manifest.json

## Targeted frame observations

| Video time | Chart context | Observation | Evidential boundary |
|---|---|---|---|
| 14:48 | 20-Aug, chart header 5m | Marked FVG below current price, wick enters the region without crossing its far boundary. | POI reaction, not a discriminating IFVG inversion case. |
| 15:01 | 20-Aug, 30s | Narrow shaded zone above swept low; one rising candle appears to wick above the upper edge while its body ends inside the zone; a later rising body clearly extends above the edge. | Candidate discriminating geometry, but static frame does not establish which candle was accepted, when the zone was drawn or whether it was the first eligible gap. |
| 15:11 | 20-Aug, 1m | Narrow zone crossed by bullish body; broader FVG below. | Consistent with close-based inversion but different aggregation of same example, not an independent confirmation. |
| 17:42 | 19-Aug, 1m | Region explicitly labelled IFVG; bullish body extends through narrow zone. | ASR describes a short M2 context at 17:18-17:40; visual direction and exact POI/entry mapping need event-level reconciliation. Do not infer a trade direction solely from this frame. |
| 19:45 | 17-Aug, 1m | Short-position box and large bearish displacement candle visible; exact lower-timeframe FVG bounds not explicitly marked in this frame. | Nearby ASR at 19:46 describes entry at candle close, not a universal inversion threshold. |

## Evidence links and hashes

- 14:48: reports/fede_definitive_2026_primary_visual_evidence_2026-12-05/frames_4k/def2026_4k_001448.jpg - SHA-256 bf8561c8e085724a7e146e7d13b84e0a2625d471e4cfd379dac214c428f31d0d
- 15:01: reports/fede_definitive_2026_primary_visual_evidence_2026-12-05/frames_4k/def2026_4k_001501.jpg - SHA-256 5c34d48771dce54757fd2b0f4f93ce1c3a20406c5c92f9951c513922c3a5acf5
- 15:11: reports/fede_definitive_2026_primary_visual_evidence_2026-12-05/frames_4k/def2026_4k_001511.jpg - SHA-256 d29d9addb2a32d771d519ee5f5c9acb765db1c82b0f28da44e43d26ad62315e7
- 17:42: reports/fede_definitive_2026_primary_visual_evidence_2026-12-05/frames_4k/def2026_4k_001742.jpg - SHA-256 7fc024256eb6feb4624143c8b0b20a2917c8fce40eb6f13c899e6df635e8838e
- 19:45: reports/fede_definitive_2026_primary_visual_evidence_2026-12-05/frames_4k/def2026_4k_001945.jpg - SHA-256 f0ebe4cdcfe8c4f7564969f56c30b4cc05464ecd2bc473cc9349baf258d969aa

## Required next adjudication

Review continuous replay around 14:48-15:28, 17:18-18:11 and 19:30-19:49. Map chart date, timeframe, originating three-candle gap, near/far boundaries, first wick-only crossing, first completed close beyond, actual entry and speaker's narration to the same event. Record unavailable or ambiguous values rather than inferring exact prices from pixels. The 30s and 1m views on 20-Aug must remain linked to one underlying event. A rule-level source statement or discriminating sequence is needed; multiple close-compatible examples do not prove wick-only rejection.

## Decision

Historical Day 28 evidence remains historical. The 2026 gate is unchanged: IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick; B-2026 backtest remains blocked. No detector logic, candidate eligibility or risk rules changed. Availability is not adjudication.

## Follow-up: M3 sequence review

M3 20-Aug-2026: 21 samples inspected from four 12s contact sheets and five exact crops; narrow gap drawn retrospectively at 14:55 after rebound candles visible; wick-before-body geometry remains non-dispositive. Position tool at 15:15 (32.25/32.25, R:R 1), 15:16 (32.25/28.25, 1.14), 15:27 (35/34.50, 1.01, displayed -34.50). These are hypothetical adjustments of one chart, not realized trades; 15:27 near-1:1 setting supplements earlier 0.60/0.84 readings. See Fede_IFVG_2026_M3_Sequence_Review_v1_2026-12-08.md and reports/fede_definitive_2026_m3_ifvg_sequence_2026-12-08/manifest.json. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick; B-2026 backtest remains blocked.

## Follow-up: M2 sequence review

M2 19-Aug-2026: 27 inspected samples, 5m POI / 1m IFVG; short drawing at/below IFVG lower edge after apparent wick crossing; replay reveals subsequent decline. Intermediate low is marked apart from final target. At 18:20 stop tool is edited to 0.25 points (one tick), not an executed amendment or universal buffer; original risk is 37 points, not post-edit R:R 377. 17:00 poor M1 example does not override explicit 18:24-18:57 one-variable/TP/SL restriction. See Fede_IFVG_2026_M2_Sequence_Review_v1_2026-12-08.md and reports/fede_definitive_2026_m2_ifvg_sequence_2026-12-08/manifest.json. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick; B-2026 backtest remains blocked.

## Follow-up: M1 sequence review

M1 17-Aug-2026: 26 inspected samples, broad 30m POI mapped onto 1m opening manipulation example; narration specifies candle-close entry, but exact lower-timeframe gap bounds and first eligible candle unresolved. 19:42 tool TP/SL 48.50/25.25, R:R 1.92; 19:48 34.25/25.25, R:R 1.36 compatible with narrated approximate 1:1.3. Hypothetical drawings, not broker fills. All three models now have sampled example-level reviews, not complete validation. See Fede_IFVG_2026_M1_Sequence_Review_v1_2026-12-08.md and reports/fede_definitive_2026_m1_ifvg_sequence_2026-12-08/manifest.json. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick; B-2026 backtest remains blocked.
