# IVB original variants: caption and diagram cross-check - 2026-12-03

A03/A04 tracker (matrix A04/A03). Primary video Fabervaale ENG, The Simplest Orderflow Trading Model, published 2026-02-17, https://www.youtube.com/watch?v=cUTsoU-15Tc . Public auto-caption mirror https://aivideotranscript.com/video/the-simplest-orderflow-trading-model-cUTsoU-15Tc , section timestamps 04:08-06:53, 06:53-08:16, 08:16-10:43, 10:43-13:38, 16:02-17:54, 20:28-23:59. Do not adopt the third-party generated summary as a rule. Reviewed actual public video previews to cross-check diagrams, not full audio. Secondary confirmation from vendor's public video https://www.youtube.com/watch?v=M5ipTvMi0tM (DeepCharts, 2026-09-09), chapters 03:13 range, 03:53 confirmation, 04:47 entries, 05:31 platform, 06:49 volume and big trades, 07:36 bias/levels. Eight sheets, 72 sampled frames; index below.

## Evidence and unresolved boundaries

1. Model 1: initial range and fixed opening volume profile; in bullish diagram retest near the marked value/POC zone, loss of VAL and candle close beneath the relevant area invalidate example. Direction/location rather than mandatory footprint trigger. Exact bounds of reload band and candle duration not specified in usable source; no mechanical entry, mirrored short rule or fixed stop assumed.
2. Model 2: same range/profile, breakout then pullback; use executed aggression and result to judge retest, or momentum following exhaustion. No universal requirement to reach POC, no quantified trigger. Separate from model 1; do not combine both as mandatory gates.
3. ORB example durations 15/30/60; 30-minute replay shown. Range evolves before it freezes. Protection plotted after first candle breakout in a replay; secondary projection has lower claimed probability. Protection is statistical destination/first target in the cited examples, not necessarily a stop-loss boundary. No proprietary calculation, measured probability or universal close timeframe obtained.
4. Inside initial range, source discusses optional mean reversion with order-flow confirmation before clear direction. Distinct from breakout model; no execution spec inferred.

Visual review: original sheets 3 (270-350s) and 4 (360-440s) show A/B range, schematic distribution and retest band, red failure illustration, then transition to second model; sheet 8 (720-800s) shows actual replay with colored trade markers and horizontal breakout/retest; sheet 11 (990-1070s) shows expansion and changing horizontal outputs. Vendor sheets 5 (225-265s), 7 (315-355s), 8 (360-400s), 10 (450-490s) show range schematic, breakout candle and markers, retest alternatives, platform settings and horizontal levels, colored table. Settings and numeric prices unreadable at 320x180; not proof of calculation or author-selected exact entry. Public preview not complete replay.

## Existing signed dataset: a discriminating observation

Reused fabio_opening_range_review.opening_review and raw admitted NQZ6 Nov 9 2026 ticks with 09:30-11:00 ET cutoff. Frozen 30m range H 27797.50 L 27316.25, POC 27540.00 VAL 27481.25 VAH 27763.00, volume 104312 delta +2408. First print above observed 10:10:44.447007 ET; first strict 1m close above available 10:11 (engineering convention, not source candle definition). From 10:11 through 11:00 exclusive: 73952 records, 79685 contracts, min 27781.50 max 27996.50. 1216 records and 1278 contracts at/below range high; earliest 10:11:07.400 ET. No print at/below VAH, POC or VAL in that interval. Minute beginning 10:12 closes 27797 at 10:13, 1912 volume, -100 delta; minute beginning 10:13 closes 27806.25 at 10:14, 1279 volume, -29 delta. The range retest and opening-profile retest are distinct locations. No validated model 1/2 trade; no assertion that Fabio would reject, no source-specific protection, no P&L. Stop target management and exact DeepCharts semantics remain unresolved.

## Closure
Update matrix A03 wording and source rulebook with this partial extraction. Tracker 20 active, 8 blocked, zero complete; no new admitted signed days, source labels, Fede examples, purchases, optimization or live action. Portara advertises Level 1 samples at https://portaracqg.com/futures/tto/enq/ but no files inspected here; no acquisition claim. Latest full regression 838/838 prior to last two tests; run existing tracker/fidelity/parallel checks for this documentation update.


## Causal opening-path audit - 2026-12-04

See FABIO_ORB_IVB_PATH_AUDIT_2026-12-04.md, fabio_orb_path_audit.py and reports/fabio_orb_path_audit_2026-12-04.json.

A causally bounded 11:00 ET replay of the same NQZ6 2026-11-09 sample now separates the first print beyond the frozen range, the first later return to/through the range edge, and exact post-breakout POC/VAL/VAH crossings. The range-edge event is intentionally called a **boundary return**, not a qualified retest:

| Opening range | First strict breakout | First boundary return | Lag | Exact profile crossings by 11:00 ET |
|---|---|---|---:|---|
| 15m | 09:45:15.166001 | 09:45:15.170000 | 0.003999 s | VAH only |
| 30m | 10:10:44.447007 | 10:10:45.095000 | 0.647993 s | None |
| 60m | 10:30:11.469011 | 10:30:11.474000 | 0.004989 s | VAH only |

All three first boundary returns occur in the same one-minute bucket as their breakout. The completed one-minute bar therefore contains prints both before and after the event; its volume/delta/open-close response is not event-local and is not a source-confirmed confirmation candle. No POC or VAL crossing occurs after the first bullish breakout by the 11:00 cutoff. VAH is crossed in the 15m and 60m examples, but that isolated crossing is not proof of a Model 1 setup.

This audit adds chronology and location separation, not a validated Model 1/2 trade. It does not establish a minimum delay, acceptance, retest depth, a "near POC" band, a candle duration, or a stop/target. One session remains descriptive only.
