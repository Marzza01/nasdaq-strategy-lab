# Definitive 2026 M2 ? annotation chronology correction

Date: 2026-12-09. Source IzV6U0RjU7k, previously verified cached 2160p original. Case 19 Aug 2026. Ten newly inspected exact frame offsets 1057,1058,1060,1063,1066,1069,1070,1071,1072,1073 seconds; 14 new frames extracted, only ten included in reviewed evidence. Samples, not continuous replay inspection or audio correction. Approximate displayed 2104x1184 coordinates; y increases down. No exact source price scale or broker record. The prior source report at section 127 and M2 sequence review remain immutable; this addendum supersedes the implication that the first observed short tool necessarily followed a body close.

## Discriminating observations

| Video time | Chart appearance | Drawing |
|---|---|---|
| 17:37?17:38 | Replay area through 09:44/09:45; narrow zone not yet drawn | None |
| 17:40 | Narrow rectangle selected: lower edge y685, bearish body end y619, low wick y706 | No short tool |
| 17:43 | IFVG text visible; after pan lower edge y628, body y563, wick y649 | No short tool |
| 17:46, 17:49 | Rescaled chart, lower edge y596, body y570, wick y604 | No short tool |
| 17:50, 17:51 | Same visible bearish body above lower edge, wick tip partly obscured | Short drawing, entry line near y604, anchored near 09:45; 17:51 target 92.25 points and stop 39 |
| 17:52 | New bearish body near y599, wick y622, lower edge y596 | Tool remains; subsequent small mark |
| 17:53 | Next candle visible; overlay partly obscures precise body | Tool remains |

17:43 is first inspected sample with IFVG label; 17:50 first with position drawing; 17:52 first with visible body beyond lower edge. These are sample observations, not exact first annotation time. Approximate two-pixel tolerance is screen-reading uncertainty, not a price buffer. The 17:52 body-end margin is small (about three pixels); independent local 1m historical strict-close comparator supports 09:46 candle, available 09:47, but no exact original feed certified. No inference from chart cursor position or tool anchor to order fill.

## Source interpretation

M2 ASR at 17:35 identifies one clear 1m IFVG and continuation, at 17:51 describes entry. Labeling and drawing occur before the later visible body crossing. This strengthens evidence against assuming that every drawn entry followed a strict body close. It does NOT establish wick-only entry as an accepted trigger; the drawing could be prospective or explanatory. No independently verified replay UI/order acceptance sequence, fill, or explicit wick-only acceptance/rejection. M1 19:46 explicitly describes entry at candle close, not exact gap threshold. M3 retrospective 30s marking and alternative tools remain nonadjudicated; original subminute OHLC unavailable. Day28 historical captions explicitly support body-close, with later ambiguous passage and visual/audio review pending. Keep historical source version separate.

Distinguish four events: observed edge penetration, annotation/label, position drawing, completed-candle confirmation/actual eligibility. The last two are not equivalent; no automatic trigger rule or model selection. The universal definitive IFVG flag remains false and status unresolved_body_vs_wick. No change to B-2026 or Asia authorization. Source example matrix section 132 remains historical snapshot; its M2 IFVG approximate-match field must be read with this chronology correction.

## Reproduction

fede_2026_m2_ifvg_annotation_sequence.py, public reports/fede_2026_m2_ifvg_annotation_sequence_2026-12-09.json, local ignored full_OFFSET.jpg files in data/derived/fede_full_session/source_path_review. Input document and frame hashes; only screen coordinates, observations and source offsets, no raw prices or new media published. 23 focused tests passed, including three new tests. Initial command used nonexistent test_fede_2026_ifvg module name; corrected to actual source-version and Day28 test modules. Full general regression not repeated; last 1801 tests refer to 54d6869 per section 137. Next: focused visual verification of historical Day28 13:09?13:24 ambiguity using original chart if available; avoid promoting an inherited rule to 2026. No purchase, trade, backtest or signals.
