# Asia PM liquidity and historical IFVG geometry inventory

Date: 2026-12-08. Source-corrected window 20:00-21:30 New York. Independent research only. Reads actual MNQ 1m data, never relabels legacy AM cases.

## Engineering scope

Use exact contiguous 18:00-21:30 local prefixes and complete 1380-minute previous observed sessions only. Missing prior history is not filled from an older session. Current 18:00-20:00 high/low become known at 20:00; prior observed full session high/low are known before the current session open. This range and these prior-day references are engineering proxies, not source-adjudicated swings or universal objectives. No weekly, internal swing or SMT inventory yet. Research date rollover inherited from the prior coverage audit; exchange calendar remains unverified.

First strict intersecting penetration from inside, then first strict close back inside. A previous reclaim before the window is not reused. Gap opens outside are not treated as proven crossings. A penetration before 20:00 can reclaim during the window; count separately. Candle availability is bar close, half-open window excludes the close at 21:30. This is an engineering boundary. Complete 1m, 5m and 15m buckets anchored at 18:00. Existing historical Day28 strict-close IFVG detector applied to each prefix; pair every opposite-direction inversion available at or after the first reclaim and before the end. Same-availability pairs are ambiguous, not proven event order. No age/expiry, target, POI, SMT, model priority or source-confirmation gate. Full window coverage is offline data quality, not a predictive feature.

## Results

132 observed dates, all contiguous opening prefixes; 128 have complete previous observed full-session reference. 520 named level references; 152 first reclaims in-window (113 dates); 151 distinct side/penetration/reclaim clock tuples, not unique source swings. 26 first reclaims before the window; 3 in-window reclaims with prewindow penetration. 151 named in-window reclaims have at least one associated inversion. 1,174 pairs (949 1m, 181 5m, 44 15m), of which 35 have same availability as reclaim; 1,065 distinct paired inversion identities across 112 dates. One inversion can pair with several levels, so pairs are not independent trades.

## Publication

fede_2026_asia_pm_candidates.py writes detailed local-only data/derived/fede_full_session/asia_pm_candidate_inventory.json, which is Git-ignored; only aggregate counts, code, source hash and tests are published. No price/volume rows in the new public report. No signals, simulated fills, P&L or replay; no change to legacy cohorts or authorization gate. Definitive 2026 body/wick rule, SMT, POI/HTF structure and targets still require adjudication. Report: reports/fede_2026_asia_pm_candidate_summary_2026-12-08.json.
