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
