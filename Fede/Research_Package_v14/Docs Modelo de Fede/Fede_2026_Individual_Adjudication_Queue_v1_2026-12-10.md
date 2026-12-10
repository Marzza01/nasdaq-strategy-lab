# Individual adjudication queue - section 188

Date: 2026-12-10. Source IzV6U0RjU7k. Parent section 187 and cutoff report hashes retained. Each record is a local historical strict-close IFVG comparator, not an actual Fede opportunity. Unique identifiers bind instrument, input hash, formation, observation clock and direction. Recompute descriptors on an exact completed prefix ending at each event, not the later example cutoff.

## Results

32 records (16 NQ, 16 MNQ), of which 26 strictly precede the final context cutoffs. Grouped by illustrated case, not model assignment: M1 6, M2 13, M3 13. Correlated instruments and same-clock gaps are not independent trades.

Wick observation precedes strict close in 20 records; 12 share the same completed-bar clock. Lead ranges from 0 to 5400 seconds (90 minutes); no tick-level timing inferred. 22 records have at least one reclaim proxy on the comparator bar; same-bar ordering remains unknown. Each has at least one post-opening/post-confirmation first reclaim proxy and at least one unreached ahead width-1 minute pivot price. All 32 have insufficient 4h pivot history within these bounded prefixes. None of these descriptors certifies a source condition or valid entry.

## Review fields

Per record and per model: liquidity selection, POI reaction, IFVG invalidation, target selection, path clarity and HTF context, plus model-specific conditions from the existing contract. Source model, opportunity state, rejection reason, evidence, decision clock and contextual DOL remain null. No coverage assertion inferred from queue completeness. Local POI counts describe session overlap and far-threshold observations of same-direction zones on 5/15/30m; they do not identify the selected zone or prove a reaction. HTF structure descriptors use width-1 pivots and bounded prefixes, not source bias. Reclaims start at the later of session opening or pivot availability and are engineering proxies, not lifetime first sweeps.

31 focused tests passed (6 new) with warnings as errors. No new audiovisual review or native M3 data; no source decision assertions, raw prices, orders or backtests. Latest full regression remains 2050 at 56ebab2. B-2026 blocked; Fabio paused. Next: reconcile wider HTF history and source evidence requirements before asserting opportunity coverage.
