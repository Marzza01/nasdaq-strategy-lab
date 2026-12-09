# Definitive 2026 M2 ? POI and target identity review

Date: 2026-12-08. Source IzV6U0RjU7k. Six full-frame samples extracted from previously verified cached 2160p original (17:18, 17:24, 17:30, 17:33, 17:36, 18:01). Manual screen reading, not exact segmentation or continuous replay review. Local NQ/MNQ/ES 07:00-09:50 NY sample on 19 August 2026. Candle labels are start times; availability at close. Historical strict-close IFVG comparison is not definitive source certification.

## Target and management identities

17:24/17:30 5m horizontal line starts at 07:45 candle low (17:30 x approximately 855; 08:00 x886 and 09:30 x1075), already drawn before the 1m IFVG illustration. 17:33 and 18:01 retain the lower horizontal line. Nine manually read close coordinates per frame, separately fit affine price-to-y mappings. Normalized RMSE for 17:30/17:33/18:01: NQ 0.9139%, 0.4341%, 0.3979%; MNQ 0.6728%, 0.1946%, 0.2403%; ES 13.7028%, 21.7408%, 21.9529%. The line minus local 07:45 low is within 1.64 points NQ and 1.28 MNQ. Exact feed/contract unknown, no axis calibration. Strict width 1/2 confirmed low pivots available 07:55/08:00 in NQ/MNQ; no observed low reaches it after its candle through 09:47 decision; first later hit 09:49 (available 09:50). Not proof of nearest eligible target or mandatory width.

18:01 intermediate line begins at 09:42 1m low (x1019 versus 09:30 x893); fitted line minus local low -0.080/-0.203 points NQ/MNQ. Width 1/2 confirmed pivot availability 09:44/09:45. Unreached after its candle through 09:47; first later hit 09:48 (available 09:49). Supports separate intermediate management and final liquidity references. Later touches retrospective, not selection criteria or fills.

## POI and chronology

Reconstructed bearish 5m FVG formed on 09:40 candle (09:30/09:35/09:40), available 09:45. Rectangle in 17:30 5m view approximately matches (upper error +0.097/+0.369, lower +1.158/+1.192 points NQ/MNQ). 17:33/18:01 1m views lower edge differs by 2.93-3.34 points; upper edge compatible. Do not invent exact adjustment or explanation (drawing, replay or feed). Historical bullish 1m FVG formed on 09:44, also available 09:45; bearish strict-close inversion 09:46 available 09:47. First reconstructed 5m POI postformation contact in 09:45 bar, available 09:46. Upper edge not reached through decision; decision close below lower edge in both instruments. A strict requirement for POI contact before lower FVG creation would exclude this compatible example; no universal reaction or lifecycle rule inferred.

## Position drawing

18:01 entry projects within 0.084/0.013 points of local 09:46 close; stop near 09:45 high (-0.031/+0.232). Tool target about 3.10/3.12 points below horizontal liquidity line. Distinguish chart reference from tool endpoint; no fixed offset or stop buffer inferred. No broker evidence of order, fill, amendment or costs. Prior section 99 and source 17:51-18:24 management narration still apply.

## Reproduction and limits

Tool fede_2026_m2_poi_target_crosscheck.py; licensed CSV and ignored full frame cache data/derived/fede_full_session/source_path_review/full_OFFSET.jpg offsets 1038,1044,1050,1053,1056,1081; same ffmpeg command as section 123. Public relative-error and screen-coordinate report reports/fede_2026_m2_poi_target_crosscheck_2026-12-08.json with hashes. 8 targeted tests passed after normalizing JSON sample keys; initial reproduction test failed on integer versus string keys, corrected. Full suite not rerun. No raw prices/new frames versioned; no signals, backtests, authorization or universal rule promotion. Next: M1 source-selected liquidity and POI, compare intermediate/final target distinction; no NY clock transplant to Asia.
