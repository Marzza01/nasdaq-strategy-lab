# Fede B-2026 - POI contact evidence (2026-12-03)

## VERIFIED - geometry and causal chronology

Raw MNQ minutes were truncated strictly before each IFVG availability. Scope: the current session plus five earlier observed sessions, not all possible market history. The six sessions per variant have continuous observed minute sequences within each session; earlier observed sessions have 1140 or 1380 minutes. Full 5/15/60/240m bars are reconstructed from session open; partial buckets and shortened final 4H buckets are not used as full bars. The existing three-candle detector requires contiguous elapsed time; no FVG is created across a maintenance break or missing session. Contact is measured from the penetration minute through IFVG availability, never before zone formation.

478 variant/zone contact records across 28 combinations (7 variants, 6 unique sweeps). Of these, 30 are direction-aligned, formed before the penetration minute, with neither a previously observed far-edge fill nor a completed timeframe body close beyond the far edge before penetration. 26 of the 30 exhibit a later minute close beyond the directional exit edge. Four variant records (three distinct sweeps) also lack a minute close beyond the opposite edge from the contact candle through decision. These are descriptive research filters, not Fede acceptance rules.

| Date | IFVG ET | 5m | 15m | 1H | 4H |
|---|---|---:|---:|---:|---:|
| June 3 | 09:55 | 0 | 0 | 0 | 0 |
| July 31 | 10:30 | 1 | 0 | 0 | 0 |
| August 7 | 10:00 | 0 | 0 | 0 | 0 |
| September 25 | 10:05 | 0 | 0 | 0 | 1 |
| September 25 | 10:15 | 0 | 0 | 0 | 1 |
| October 7 | 10:28 | 1 | 0 | 0 | 0 |
| October 14 | 08:47 | 0 | 0 | 0 | 0 |

Table counts only the last descriptive filter, not trades or validated POIs. The September 25 4H zone is the same in both variants.

## PROVISIONAL - evidence for manual review

- October 7: bearish 5m gap 31269.00-31298.50, formed 07:10 ET, touched in the penetration minute (available 10:26), later close below lower edge 10:27, IFVG 10:28. It had 38 prior observed touch minutes but no prior observed far-edge fill. Verify whether this repeated contact is relevant, given the previously crossed weekly high; do not infer bias or model.
- July 31: bullish 5m gap 28108.00-28109.00 formed July 30 13:00 ET, no prior observed touches, contact 10:11, exit close 10:12, reclaim 10:21, IFVG 10:30. Four additional preexisting aligned unfilled zones show later favorable exits but also opposite-edge closes. Validate swing importance, delayed reclaim and the previously reached original target.
- September 25: bearish 4H gap 30870.75-30997.50 formed September 23 14:00 ET, contact 02:07, exit close 02:08, no prior observed touches. This is hours before reclaim at 09:30 and IFVG at 10:05/10:15. It cannot establish NY AM opening manipulation or continuation on its own.
- June 3, August 7 and October 14: no zones satisfy the final descriptive filter in the specified horizon and timeframes. Do not infer no-trade: other POI types, older history, mitigation definitions or source interpretation may matter.

## PENDING - source fidelity and execution

The archived primary-video audit (10:19-13:08, 14:02-14:58, 17:21-17:45) requires POI reaction and model sequence review. No direct visual verification of original video examples was performed. Minute range contacts are not exact intrabar timestamps, and later exits do not prove causation, trend, Daily Bias or valid rejection. The five-session horizon is an engineering choice, not an official lookback. Prior far-edge fill is an observed-price descriptor, not proof of untouched liquidity outside the sample. Order blocks, breakers, daily/weekly FVG and source-specific swing selection are not evaluated here.

Six manual cases remain pending; 210 decision fields remain blank. No signals, backtest, P&L or live trading. Fabio and Mixta unchanged.

Reproduce: .venv/Scripts/python.exe fede_b2026_poi_evidence.py
Details: reports/fede_b2026_poi_contact_evidence_2026-12-03.csv
Summary: reports/fede_b2026_poi_contact_summary_2026-12-03.csv
