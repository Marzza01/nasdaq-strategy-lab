# F01 / A01 evidence acquisition - 2026-12-03

## Verified local inventory

Rechecked the project data tree and the existing intake and coverage reports. Only two dated-contract raw print files exist: NQZ6 and ESZ6, 2026-11-09. Derived footprints and OHLCV archives are not independent tick sessions. The existing 132-date price archive does not extend executed-aggression coverage. No additional data discovered, acquired or purchased.

## Candidate sources and bounded verification

- Historical Futures Data: https://historicalfuturesdata.com/en/samples . Existing November 9 sample already present; private research/evaluation license, no MBO/BBO. No duplicate download.
- Databento: https://databento.com/tick-data and https://databento.com/historical . Official CME Globex samples expose MBP-1, MBP-10 and MBO. Public page advertises $125 initial historical-data credit; eligibility and actual costs not checked. Extracted the official sample URLs from the vendor page. HEAD requests returned 405; bounded GET read at most 65536 bytes per schema, HTTP 200, Range ignored. First records of both MBP-1 and MBO identify ESZ5 and receipt date 2025-09-22. Both include event/receipt timestamps, sequence, instrument ID, action, side, price and size. MBP-1 includes best bid/ask and their sizes; MBO includes order ID and channel. Only prefixes inspected; full coverage, symbols, quality and license suitability not confirmed. Do not mistake these ES prefixes for NQ history. No full file retained.
- Ticksstart: https://ticksstart.com/data/nq-mnq/ and https://ticksstart.com/legal/license/ . Advertises one-week NQ/MNQ MBO evaluation sample, requires name/email and verification. Homepage states downloads, accounts and purchases paused until 2026-12-05. Vendor claims not independently validated. Sample license permits evaluation and forbids redistribution, subject to exchange terms. No account, email, checkout or download performed.
- Other public OHLCV samples (MarketParquet and Hugging Face historical-futures-data-sample) do not solve missing aggressor-side trades. Structure.fi synthetic sample is not independent market evidence.

## Proposed first targeted request (dependency for A01; A09 remains pending)

Use dated NQZ6 and ESZ6, no continuous adjustment, CME Globex MDP 3.0; initial development-only sample of two observed weeks, 2026-11-09 to 2026-11-13 and 2026-11-16 to 2026-11-20 inclusive, subject to contract/session and provider verification. These dates overlap the already inspected OHLCV archive; never call them untouched holdout. Request trades with exchange event time, receipt time, instrument mapping, sequence/order provenance, aggressor side, price and integer contracts. Separate bid/ask quote or MBP-1 data for a short matched interval if investigating displayed liquidity. Request MBO for a limited interval only after source/size/cost review; preserve snapshots, flags and sequencing; avoid double-counting trades and fills. Store raw files outside Git, preserve license, hashes and raw metadata. Do not use quote side or missing aggressor side as known executed aggression. Compare existing November 9 sample with independent data by explicit matching timestamps and contract; do not assume identical event granularity.

For Databento, request a cost estimate in the historical interface or metadata.get_cost before any charged request. No credentials, payment, registration or data request submitted. The exact date selection is an engineering development proposal, not a source strategy rule or adequate statistical sample. User approval and provider terms needed for any paid access. Current intake gate remains closed.

## F01 and A01 source access

Additional public transcript route transcript-yt.com/watch?v= tested for pF3-VLd0Tgg, f6s15gIdifA, nc1xNRpbQqk, 75UptlDYjJQ; retrieval failed. Search returned third-party notes and summaries, not authoritative complete spoken explanations. No new rule extracted. Preserve the 14 partial answers and 207 original preview frames from previous commits, not final adjudications.

Minimum useful input: Fede Day 22 19:00-25:00 and 28:00-32:00, Day 32 06:00-07:20, Day 37 04:00-16:00; readable original charts plus spoken rationale/transcript, especially relevant swings and invalidation. Fabio failed auction lesson 14:45-17:28 and live session 1:04:09-1:05:53; original readable chart plus the corresponding instrument/session/clock, if available. Use authorized material supplied by user or publicly accessible author sources. Do not seek restricted course access or assume a user account.

## Status

F01 and A01 remain in progress. New evidence is source/data feasibility, not new author-validated examples. No completed task, strategy code changes, economic backtest, optimization, mixed integration, or live execution. Other task statuses unchanged.
