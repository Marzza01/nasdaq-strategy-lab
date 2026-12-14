# MNQ tick intake and provider decision

Date: 2026-12-05

## Purpose

Prepare a reproducible, non-purchasing intake path for the three unresolved Fede B-2026 chronology events. This work validates the published MNQ tick schema and its internal consistency. It does not adjudicate any trading setup.

## Correct contract mapping

| Candidate event | Dated contract | Required price basis |
|---|---|---|
| 2026-06-03 | MNQM6 | Raw MNQM6 prices; reconstruct the relevant prior-day/prior-week levels on this contract |
| 2026-10-07 | MNQZ6 | Raw MNQZ6 prices |
| 2026-10-14 | MNQZ6 | Raw MNQZ6 prices |

Do not compare June MNQM6 raw ticks directly with a later continuous adjusted level. The existing roll ledger records +303.0 from MNQM6 to MNQU6 and +289.5 from MNQU6 to MNQZ6. Reconstruct the June event and its levels on MNQM6 before making any comparison.

## Historical Futures Data: verified current terms

The current official pricing page lists Standard at USD 59, one-time, covering the full CME archive. The MNQ catalog also lists Standard at USD 59. An earlier search result surfaced USD 29, but that amount is not confirmed by the current pricing page and is not used in this decision.

The MNQ catalog lists:
- MNQM6: 123,406,112 rows, 603.4 MB, coverage 2025-04 through 2026-06.
- MNQZ6: 147,000,124 rows, 726.6 MB, coverage 2025-10 through 2026-11.
- Combined published file size: approximately 1.33 GB.

The full contract tick files are per-contract raw-price datasets. The vendor documents ts as nanosecond UTC feed-receive time, plus price, volume, bid_sz, ask_sz, trade_count, symbol, and exchange. A row can represent multiple trades; use trade_count, not row count, when counting represented trades. Preserve source order, including equal timestamps. The vendor notes that a level touch does not guarantee a fill.

The current license description permits internal research and backtesting, but not redistribution or resale.

## Free sample validation

Downloaded the vendor's public MNQZ6 2026-11-09 sample only. It is not one of the six candidate events and was not used to fill any manual decision field.

File: data/sample/hfd/cme.mnq.tick.MNQZ6.2026-11-09.parquet

- Size: 16,664,592 bytes.
- SHA-256: 0d2c7066dcd0b174b1ca93f866e820c1ea8df6b9b3f37f399e0f5b58197986c9.
- Rows: 3,254,762.
- Symbol/exchange: MNQZ6 / CME only.
- UTC coverage: 2026-11-09 00:00:00.002 through 23:59:59.858.
- Price range: 26,737.25 to 28,129.25; all prices lie on the 0.25 MNQ tick grid.
- Timestamps are nondecreasing; no duplicate timestamps in this sample.
- Volume sum: 3,518,110; trade_count sum: 3,254,762.
- bid_sz + ask_sz equals volume for all sample rows; unclassified volume is zero.

### Exact 10-second reconciliation

Rebuilt UTC 10-second OHLCV and trade_count from the sample ticks and compared them with the local published November 2026 MNQ 10-second bars, filtered to 2026-11-09.

- Rebuilt bars: 8,280.
- Supplied bars: 8,280.
- Matched bars: 8,280.
- Missing/extra bars: 0 / 0.
- Mismatches across open, high, low, close, volume, and trade_count: 0.

Machine-readable result: reports/hfd_mnq_tick_sample_validation_2026-12-05.json.

This proves schema compatibility and exact internal reconciliation for the public sample day. It does not prove exchange completeness, independently authenticate the vendor feed, or resolve any June/October candidate.

## Intake code added

hfd_mnq_tick_intake.py is validation-only:
- Streams through full Parquet files in bounded batches.
- Checks the documented schema, expected dated contract, CME exchange, UTC timestamps, nondecreasing source order, positive volume/trade_count, and the 0.25 tick grid.
- Allows equal timestamps and never sorts or deduplicates source rows.
- Reports unclassified volume rather than silently assigning it to bid/ask.
- Can extract a UTC window from a full contract file while preserving row order.
- Can reconcile a sample day to published 10-second bars.

No network calls, credentials, purchases, or paid downloads are performed by this module.

Example free-sample audit:

python hfd_mnq_tick_intake.py sample-audit --ticks data/sample/hfd/cme.mnq.tick.MNQZ6.2026-11-09.parquet --symbol MNQZ6 --bars-10s data/mnq/cme.mnq.bars.10s.2026-11.parquet --date 2026-11-09 --output reports/hfd_mnq_tick_sample_validation_2026-12-05.json

Example future extraction after lawful access to the full contract file:

python hfd_mnq_tick_intake.py extract --ticks PATH_TO_FULL_CONTRACT.parquet --symbol MNQZ6 --start 2026-10-07T14:20:00Z --end 2026-10-07T14:40:00Z --destination data/mnq/tick_windows/2026-10-07_MNQZ6.parquet

## Databento cost-estimate alternative

Databento's current pricing page offers usage-based historical data without a subscription and advertises USD 125 in new-account credits. Its Historical metadata API provides get_cost and get_billable_size estimates before any data request; these are metadata calls, not downloads. The documented cost estimate can be overstated unless request boundaries align to 10-minute boundaries.

A local environment check found no DATABENTO_API_KEY and no installed databento Python package. Therefore no personalized cost estimate has been requested and no account or key has been created.

Before selecting a paid source, compare:
1. HFD Standard at USD 59 one-time for the two full dated-contract files (about 1.33 GB combined).
2. Databento's estimated cost for only the required 1-minute context bars and short trade windows for MNQM6 and MNQZ6.

Do not download or purchase either source without explicit authorization.

## Validation and limits

- New HFD intake tests: 8.
- Combined focused regression run: 23 tests passed.
- Public sample validation: pass.
- Manual adjudications: 0/6.
- Manual decision fields populated: 0/210.
- Trade signals: 0.
- Backtest trades: 0.
- Live orders: 0.

The free sample validates the intake path only. The three candidate event reviews remain open until correctly dated per-contract evidence and source-methodology adjudication are available.
