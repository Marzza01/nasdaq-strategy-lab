# Fabio ? MBO data access and sample audit

Date: 2026-12-04

## Status
**Official MBO schema confirmed; NQ sample and parser remain blocked.** No data was downloaded, no parser was written, and no account/purchase action was taken.

## What the official CME specification confirms
- MBO FIX provides the messages needed to recreate the full order book, including every level and every order.
- FIX Tag 37 Order ID remains stable through modifications and changes only on cancel/fill, according to CME.
- Daily Security Definitions accompany the MBO file.
- MBO originates from CME Globex FIX/FAST; Top-of-Book and Time & Sales use a different internal post-trade source.
- CME electronic MBO coverage begins 2017-05-13; files can exceed 1 GB.
- The public sample table links an **ES** MBO FIX file, not an NQ file.
- CME?s page is inconsistent on timestamp precision: its overview says milliseconds while the FAQ says nanoseconds. Validate against the actual schema and sample.

Official source: https://cmegroupclientsite.atlassian.net/wiki/spaces/EPICSANDBOX/pages/457223111
Public ES sample link (not downloaded): https://www.cmegroup.com/market-data/datamine-historical-data/files/xcme_md_es_fut.gz

## NQ/MNQ sample lead
TicksStart advertises NQ/MNQ MBO/L3 weekly Parquet files, historical coverage from 2021 and one free sample week per market. Its site says sample downloads are paused during maintenance and expected to return on **2026-12-05**. This is a vendor claim, not independent data validation. Review the license and actual coverage before using a sample.
Source: https://ticksstart.com/

## Repository inspection
- No MBO decoder/parser implementation was found for Market By Order, FIX Tag 37 or MDP 3.0 order-book replay.
- No identifiable MBO data file was found in the repository.
- Existing footprint/order-flow features are not a substitute for replaying individual MBO order events.
- A public ES sample could validate a generic parser, but it cannot validate NQ-specific behavior.

## What remains blocked
1. NQ/MNQ MBO sample acquisition and license/coverage verification.
2. MDP 3.0/FIX decoder, order lifecycle and full-book reconstruction.
3. Sequence gaps, snapshots/recovery, security definitions and timestamp precision.
4. Only after the above: passive-side interaction, queue, iceberg and absorption hypotheses.

Do not infer MBO, iceberg or queue position from print-only or MBP-10 data. No data was purchased or downloaded.
