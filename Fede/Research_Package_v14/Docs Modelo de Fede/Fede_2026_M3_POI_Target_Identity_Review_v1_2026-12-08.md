# Definitive 2026 M3 ? POI and target identity review

Date: 2026-12-08. Source IzV6U0RjU7k, 8 full-frame samples from previously verified cached original, offsets 835/850/865/880/888/895/915/928 seconds. Bounded local NQ/MNQ/ES 08:00-10:05 NY prefix, 20 August 2026. Context comparison cutoff 09:55; not a selected or verified subminute decision. Candle times label starts, availability at close. This is a retrospective chart correspondence audit, not source execution or a prospective scanner.

## Chart correspondence

Fit separate affine price-to-screen transformations from manually read completed candle closes at 14:40 (5m) and 14:55/15:15 (30s charts, only second half-minute close of each minute). The 30s frame calibration includes the 09:55 minute for descriptive alignment only; no future data used for local pivot availability through cutoff. NQ normalized RMSE 0.8331%/0.4854%/0.3927%, MNQ 0.6715%/0.5650%/0.2299%, ES 4.1573%/10.8341%/10.7716%. Exact feed/contract unverified. No synthetic 30s bars from 1m OHLC. No dedicated 30s file found by filename search under data; this does not rule out reconstructible trade-level data elsewhere.

## Context identities and chronology

Broad bullish 5m POI compatible with triplet 08:40/08:45/08:50, available 08:55. Upper drawn boundary differs +2.823 to +4.112 points, lower -0.015 to +1.240 in NQ/MNQ across sampled frames. Exact geometry unresolved. First observed postformation contact 09:53 candle, lower edge not reached through 09:55.

Lower horizontal line corresponds approximately to 09:20 low (also low of the 09:20 5m bar), within 0.652 points in NQ/MNQ. 1m strict pivot widths 1/2 available 09:22/09:23; 5m widths 1/2 available 09:30/09:35. First strict breach 09:52 bar, 1m close below; first close back above 09:53. Completed 5m 09:50 candle closes above the low, and no completed 5m close below it observed after origin through cutoff. This is consistent with source describing a sweep without a close below on the higher timeframe, but contradicts applying that statement to every 1m candle. No universal reclaim TF adjudicated.

Upper horizontal reference at 15:15 is compatible with 09:48 1m high (fitted errors +0.515 NQ/+0.205 MNQ points). Width 1 pivot available 09:50; width 2 does not confirm by cutoff. Unreached after origin through 09:55; first later observed touch 09:55 candle (available 09:56). In the 15:15 position drawing, endpoint is about 31.57/32.05 points BELOW upper horizontal reference; subsequent 15:28 drawing extends near the line. Preserve both drawing versions; no fixed objective, stop, R multiple or fill inferred.

## Subminute source boundary

14:55 30s screenshot: narrow rectangle begins at chart 09:52 label, drawn retrospectively; a small rebound candle appears to wick beyond upper edge before a larger bullish body closes beyond. No exact half-minute OHLC or first eligible signal accepted by source; one-minute bars cannot recover those data. Source 15:15/15:28 tool changes are alternative drawings of the same event. Do not silently substitute a 1m IFVG, synthesize 30s bars, or promote strict-close to a universally verified 2026 rule.

## Cross-model boundary

M1 30m pre-opening bearish POI and 1m target, M2 5m bearish POI formed during session and 5m target with separate 1m management reference, M3 compatible 5m bullish POI and local upper reference with 30s trigger illustration. These examples support flexible context and execution timeframes, not identical fixed selections. M3 is a fallback in source narrative, not an automatic countertrend entry, and no prior session opportunity adjudication has been completed from these charts. No NY example clock transplanted into Asia.

## Reproduction and next

fede_2026_m3_poi_target_crosscheck.py, aggregate report reports/fede_2026_m3_poi_target_crosscheck_2026-12-08.json, ignored frames data/derived/fede_full_session/source_path_review/full_OFFSET.jpg; restore licensed CSV and extract listed offsets with section 123 ffmpeg command. Eight focused tests passed; full suite not rerun. No raw market prices or newly extracted frames published, no signal, fill, backtest or rule promotion. Next: consolidate source example constraints and verify actual subminute data coverage/provenance before considering a 30s detector. Explicitly distinguish methodological conclusions from incomplete tools and do not require more parameter variants without a source question.
