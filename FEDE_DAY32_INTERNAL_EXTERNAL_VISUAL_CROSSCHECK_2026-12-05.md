# Fede Day 32 ? internal/external liquidity visual cross-check

Date: 2026-12-05
Task: F01-06
Source: Estructura Interna y Externa | Bootcamp D?a 32
Video: https://www.youtube.com/watch?v=f6s15gIdifA

## Scope and evidence quality

This is a source-level cross-check for the unresolved F01-06 question, not a final adjudication of the six event charts. The source captions are automatic and have not been human-transcribed. Two short excerpts were recovered from the original public 1080p video and used to extract 20 timestamped frames. The source video/audio is not copied into Git; the evidence manifest records the excerpt hashes and each committed frame hash.

Manifest: reports/fede_day32_structure_external_visual_evidence_2026-12-05/manifest.json

## What Day 32 explicitly defines

At 00:00:30-00:01:11, Fede explicitly says to keep these terms on the Daily timeframe for now:

- **Daily internal liquidity:** a Fair Value Gap (FVG), described as the void between three candles. At 00:01:03-00:01:11 he labels the illustrated FVG as internal range liquidity.
- **Daily external liquidity:** a relevant Daily high or low, such as a swing high or swing low. At 00:01:03-00:01:11 he labels the illustrated swing area as external range liquidity.

This defines the type of Daily internal/external area. It does not define a pivot width, a universal swing selector, a numeric range for every chart, or an automatic FVG lifecycle.

## What the 06:40-07:35 visuals establish

- **06:40:** the left panel is MNQ Daily and the right panel is MES Daily. The screen also shows an A+ setup checklist and an SMT annotation on the MNQ chart. The MES panel is visible as a comparison chart; the frame does not show a matching, explicitly labelled FVG boundary on both panels.
- **06:50 and 07:00:** the MNQ panel is changed to 4H and displays a drawn high/low structure range with an SMT annotation. This is lower-timeframe structure and must not be silently relabelled as the Daily external range.
- **07:10-07:15:** the presenter transitions to FX Replay and the two-instrument layout.
- **07:20-07:35:** MNQ/Nasdaq and MES/S&P 500 are shown side by side, both on Daily. These frames establish the two instruments and timeframe, but do not yet expose a fully labelled, numeric internal range for each instrument.

## What the 07:44-08:25 walkthrough adds

The automatic captions at 07:44-08:13 describe a source-specific sequence: a relevant Weekly low is swept; price closes above a swing high; price then takes external liquidity, returns toward internal liquidity while respecting the illustrated zones, takes external liquidity again, returns to internal liquidity, and is described at 08:13 as being inside an internal-liquidity range.

The 07:45 visual shows MNQ temporarily on Weekly as the presenter references the relevant Weekly low. From 07:50 onward the left MNQ panel returns to Daily. Frames 07:55-08:25 show hand-drawn swing/reference levels and a later boxed zone on the MNQ Daily panel. The MES panel remains visible as a Daily comparison chart, but the excerpt does not provide an equally explicit, labelled pair of upper/lower FVG boundaries for MES.

A new frame at 08:13 was extracted from the original 1080p clip at the caption-aligned moment when the automatic Spanish captions say that price is "dentro de un rango de liquidez interna." The frame shows the left/active MNQ panel on Daily with its drawn horizontal reference levels; the right MES Daily panel remains visible without a matching labelled FVG box or boundary pair. This supports reading the 08:13 statement as commentary on the active MNQ chart, not as proof that both instruments share the same internal range. The wording is still automatic ASR and is not human-verbatim verified.

The sequence is an illustration, not a guaranteed external-to-internal-to-external rule. The 08:13 auto-caption phrase and the exact relationship between the boxed MNQ zone and the previously defined three-candle FVG still require original-audio/chart adjudication.

## Provisional answer to F01-06

Day 32's source definition is clear at the Daily level: internal range liquidity is a three-candle Daily FVG; external range liquidity is a relevant Daily swing high or swing low. The 06:40-07:35 visual sequence shows MNQ and MES side by side on Daily, while 4H/1H scaling reveals additional lower-timeframe structures and liquidity areas inside the Daily context. The later MNQ walkthrough illustrates returns from external liquidity toward internal FVG/zone areas.

**The exact numeric upper/lower boundaries of the internal range in each of the two chart panels are not confirmed.** The source excerpt does not show an explicitly labelled matching FVG boundary on both panels, and the exact Daily swing/FVG selected in each event remains manual.


## Independent 2025 corroboration - Day 22 Daily Bias

Day 22 independently states that, specifically on Daily, internal liquidity is the FVG of that timeframe and external liquidity is the Daily highs/lows (16:36-17:08). This corroborates the Day32 definition. Day22 also gives a separate multi-timeframe example with 1H/4H structure breaks and reactions to 4H and Daily FVGs (17:18-17:53). It does not add a matching MES FVG boundary to the Day32 two-panel excerpt and does not supply numeric boundaries for that chart.

## Remaining evidence required

1. Human-verbatim audio review of the relevant Day 32 passages.
2. Exact FVG boundaries and the corresponding relevant Daily swing high/low in each of the two chart panels.
3. Full pre-2026-05-26 Daily history; the current 88-candidate inventory is truncated and cannot rule out older FVGs.
4. Source-matched replay of the six event charts and manual F02 structure adjudication. F02 remains pending and has not been activated by this review.
5. Explicit evidence for FVG relevance, fill/mitigation, invalidation and target status; geometry alone does not supply those labels.

## Engineering decision

- Keep F01-06 partial.
- Keep the 88 Daily FVG candidates and 242 event-context rows as geometric inventory only.
- Do not select an external swing, active FVG, target, model or signal from these visuals.
- No strategy code, trade signal, backtest trade or live order is enabled.
