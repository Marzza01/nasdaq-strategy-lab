# Definitive 2026 M1 ? POI and target identity review

Date: 2026-12-08. Source IzV6U0RjU7k, sampled full frames 19:24/19:27/19:30/19:33/19:36/19:39/19:42/19:48, eight inspected (six newly extracted and inspected, two reused). Prior verified 2160p cache. Approximate screen measurements, not continuous replay or exact feed identification. Source example 17 August 2026; bounded complete observed local prefix 16 August 18:00 through 17 August 10:00 NY. Candle labels mean starts; availability is at close. Strict historical inversion decision 09:33.

## POI and target

30m view before return to 1m and retained broad zone in 19:36/19:42 frames. Reconstructed bearish 30m gap triplet 07:30/08:00/08:30, available 09:00. Only completed 30m buckets included by decision. Nine manually read closes in each 1m frame used for affine price-to-y fit. Normalized RMSE NQ 0.4715%/0.5419%, MNQ 0.1319%/0.2278%; approximate upper boundary error <=0.205 points, lower boundary -1.458 to -1.112 points. No exact zone certification. First observed postformation contact 09:30 candle, available 09:31; upper edge not reached through decision; first subsequent close below lower edge 09:31 candle, available 09:32.

Horizontal target line begins at 08:49 1m low (19:42 x625, 09:00 x735). Fitted price minus low -0.038/+0.043 NQ and -0.084/-0.002 MNQ; within 0.1 points in both frames. Width 1/2 strict pivot available 08:51/08:52. Not observed touched after origin through decision, later first touch 09:38 candle (available 09:39). Retrospective touch is not a selection criterion or fill.

## Liquidity and trigger ambiguity

Narration 19:30-19:46 mentions two highs and a unique invalidated FVG. Two illustrative local confirmed highs are 09:10 and 09:27, available 09:12/09:13 and 09:29/09:30 under widths 1/2. First strict breaches 09:25 and 09:30 respectively, first strict close back inside 09:27 and 09:32. Thus the earlier high was already breached before NY open. These are plausible contextual references, not individually source-marked selections. Do not claim both first sweeps at opening, or that exactly these highs were selected. No intrabar ordering or source-confirmed sweep eligibility. Two historical strict bearish inversions at 09:32 in the full prefix (formation candles 09:26 and 09:31), exact selected FVG unresolved.

## Comparison with M2

M1 POI geometry compatible with 30m pre-open FVG; M2 5m gap available simultaneously with 1m FVG. M1 target compatible with 1m swing; M2 with 5m low and separate 1m intermediate management reference. Do not require identical POI/target TF or impose universal preformation POI contact (M2 counterexample). M1 no separately adjudicated intermediate management level. At 19:42 drawing entry about 19.28 points above local strict inversion close, target endpoint about 3.78 points below horizontal line; neither equals the reconstructed trigger or liquidity reference. M2 drawing also differs from horizontal target. No fixed offset, fill, risk or break-even rule inferred. Source example support only; no mechanical selection of highs, POI, target or IFVG. No change to definitive gates.

## Reproduction

fede_2026_m1_poi_target_crosscheck.py; ignored local frame cache full_OFFSET.jpg at data/derived/fede_full_session/source_path_review, offsets 1164,1167,1170,1173,1176,1179,1182,1188; same extraction command as section 123. Public report reports/fede_2026_m1_poi_target_crosscheck_2026-12-08.json with relative errors, clocks and hashes. Initial run rejected partial 30m bucket at decision; fixed by trimming to completed buckets. Six focused tests passed; full suite not rerun. No new raw data/media published, no signals, backtests or authorization. Next: M3 source POI and target identity and cross-model source constraints; preserve unresolved selections rather than tuning variants to these examples.
