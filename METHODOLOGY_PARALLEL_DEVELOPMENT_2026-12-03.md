# Parallel methodology development - 2026-12-03

User approved parallel investigation after the earlier strictly sequential workflow caused delays. Keep the original numbered list and final validation order; allow independent technical work without claiming any original-author task complete. No economic backtest, optimization, mixed strategy or live execution.

## F02/F03: explicit structural candidate ranges

fede_structure_range_review.py uses the existing confirmed-pivot archive (42 event/timeframe/width rows, seven event variants, six sweeps) and every available low/high pair at the pre-penetration cutoff. Both pivots must have become available before that cutoff. Reject inverted or equal bounds; preserve observed missing intervals rather than fabricate prices. Evaluate closed one-minute candles from the later confirmation to the freeze and from the freeze to IFVG decision, recording first strict excursions/close beyond and latest observed close. Excursions are known only at the minute close; these are not intraminute event timestamps. No new swing selection, external-range adjudication, protection label, structure bias or trade.

134 valid pair observations, 13 invalid bounds excluded. Of the valid pairs, 113 had at least one observed close beyond a bound before the freeze (not necessarily a permanent structural invalidation); 114 had at least one after freeze through decision. These overlap and share events, not independent trades or examples. The pair history is limited to the existing pivot archive. F02/F03 now in progress, source interpretation remains open.

## A03/A04: opening range and volume profile

Reopened vendor documentation https://www.deepcharts.com/helpcenter/article/deep-m-ivb on 2026-12-03. It describes opening-range lengths 15/30/60 minutes (30 recommended by vendor) and high/low/mid, with proprietary statistical protection, projection and reaction levels. Implemented only observable opening-range geometry, executed volume profile, delta, VWAP and the first observed strict print and 1m close outside each bound. Start 09:30 ET, half-open intervals, available only on range completion, cutoff enforced. Ordinary RTH and every observed minute present required by this exercise; absence of prints is not automatically a feed outage. Midpoint is a mathematical level, not necessarily a tick-aligned order price. No rule for entry, acceptance, bias, protection, projections or vendor indicator replication.

NQZ6 2026-11-09: 15m H/L 27676.25/27316.25, POC 27540, volume 60202, delta 2220, first close above known 09:47 ET. 30m H/L 27797.50/27316.25, POC 27540, volume 104312, delta 2408, first close above 10:11 ET. 60m H/L 27854.75/27316.25, POC 27761.50, volume 167733, delta 1533, first close above 10:32 ET. No subsequent strict close below these bounds during this sample. One observed session; the 1m closing check is a descriptive engineering choice, not Fabio's original trigger. A03/A04 in progress. IVB remains only partial geometry, not an operational IVB signal.

## A02: explicit prior-session framing

fabio_framing_reference_review.py wraps existing volume-profile calculations. Only explicit, ordered prior session dates, one dated contract, observed coverage of 390 NY cash minutes per selected ordinary session. No future date. Pairwise POC/VAL/VAH shifts and overlap descriptors only; composite computed only when explicitly requested across at least two complete observed sessions. No automatic regime or merge decision. Early-close sessions require separate calendar-aware handling rather than acceptance as complete. On existing raw NQZ6 sample, pre-session 2026-11-10 context contains exactly one profile (526348 contracts), zero comparisons, no composite. Multi-session functionality tested on synthetic fixtures, not evidence of real multi-session validation. A02 in progress.

## Reproduction and gates

Run fabio_opening_range_review.py, fede_structure_range_review.py and fabio_framing_reference_review.py with the project venv. The five new tests cover causal truncation, explicit selection, coverage, half-open boundaries and real archive reconciliation. The 28 task IDs and original ordering remain; F01-F03 and A01-A04 in progress, 13 pending, eight final blocked, zero complete. F01/A01 source blockers unchanged. No purchase or account creation. Subsequent work can address Order Blocks/Breakers and explicit candidate CISD anchors without claiming fidelity; proprietary Effort remains unavailable.


## A03/A04: completed-close and post-acceptance path audit

fabio_orb_path_audit.py now separates the first strict range breakout print, first later range-edge return, first completed 1m close outside the frozen range (known only at bar end), and the first subsequent edge return after close availability. Exact profile-level crossings remain separate. This is an engineering acceptance proxy, not a source-confirmed Fabio candle or acceptance rule.

On NQZ6 2026-11-09 through 11:00 ET, all immediate returns occurred in the breakout minute before close availability. After the completed-close proxy, 15m had no edge return by cutoff; 30m returned 7.4s later; 60m returned 93.136s later. No post-acceptance POC/VAL crossings occurred; 60m later crossed VAH. Sixteen focused ORB/SYNCSTER tests and six source-reconciliation tests pass; the combined 40-test ORB/IVB, vendor-source and completion-gate run is green. The sample remains one-session descriptive evidence only; source-qualified retest, Model 1 reload tolerance, Model 2 trigger and proprietary IVB outputs remain open. A03/A04 remain in progress.


## A03/A04: primary-video Model 1 / Model 2 rule separation

The 2026-02-17 Fabervaale ENG English auto-caption transcript (24:45; 4,377 words) has been cross-checked against the official Deep-M IVB Help Center. Model 1 uses the fixed opening-range profile; the bullish example identifies the VAL-to-POC region as a reload location and acceptance/candle close below VAL as invalidation. Model 2 uses orderflow after breakout/pullback: aggressive sellers with zero result at POC or seller exhaustion with aggressive buyer momentum. The separate in-range mean-reversion mode is not a third breakout model. The author quotes roughly 65-70% for the Protection target and lower probability for TP2; this is not independent validation. Official settings are 15/30/60m, 30m recommended, Protection/Ext.Avg/Ext.Std-1, Zones and daily bias. Proprietary formulas, thresholds and candle duration remain unknown. See reports/fabio_orb_ivb_source_reconciliation_2026-12-04.json.


## A03/A04: Model 1 bullish VAL-to-POC location audit

The primary-video source describes the bullish Model 1 reload region between VAL and POC. The audit now records the first post-breakout print inside that interval and the first completed 1m close below VAL as a timeframe-unspecified engineering proxy. On NQZ6 2026-11-09, the 15m interval is 27457.00-27540.00, 30m 27481.25-27540.00, and 60m 27602.25-27761.50; no post-breakout print entered any interval and no completed 1m close below VAL was observed by 11:00 ET. The local 68% value-area fraction is not Fabio-confirmed; no tolerance or short-side symmetry is inferred.


## Superseded operating policy ? 2026-12-04

This document remains historical evidence of earlier parallel technical work. Its instruction to keep Fede and Fabio tracks active in parallel is superseded by the user-approved phased protocol in METHODOLOGY_EXECUTION_ACCELERATION_2026-12-04.md: Fede -> Fabio -> Mixto, maximum two active task IDs, with all queued research preserved.
