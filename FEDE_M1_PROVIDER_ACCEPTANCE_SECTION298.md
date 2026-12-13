# M1 provider acceptance and independent archive quote — section 298 (2026-12-11)

## Existing work and updated decision
Databento was already investigated in section220 for a different model; reuse provider_audit.py and existing offline import tools, not a new provider stack. Section298 focuses only on M1. Actual local status: Databento SDK and API key absent, MetaTrader5 package absent. No account, credentials, SDK installation, quote call, download or credit use. NinjaTrader native installation remains unverified (not rechecked). No paid service or real trading.

Official sources checked:
- https://support.ninjatrader.com/s/article/How-Can-I-Get-a-Free-Trial-of-NinjaTrader?language=en_US — two-week trial; continuing funded access conditional.
- https://vendor-support.ninjatrader.com/s/article/How-do-I-register-for-data-feeds-for-my-account?language=en_US — Dec1 update, funding required to subscribe after trial. Simulator page also advertises delayed simulation; delayed data cannot satisfy our real-time acceptance.
- https://support.ninjatrader.com/s/article/Tradovate-API-Access?language=en_US — official indexed text describes CME ILA/sub-vendor requirement for historical/live websocket data via Tradovate API. Full article retrieval failed; obtain provider confirmation before any use.
- https://databento.com/docs/schemas/ohlcv — 1s OHLCV based on receive timestamps, interval start timestamp, no record for no-trade interval. Not native NinjaTrader 30s bars and not exchange-event-clock equivalence.
- https://databento.com/docs/api-historical/metadata/metadata-get-cost?lang=python — cost estimate before data request.
- https://databento.com/docs/faqs/usage-pricing-and-data-credits — credit may apply to historical data or initial subscription month; terms and eligibility must be checked. https://databento.com/blog/why-payment-information-required/ describes required payment information. No signup or automatic use even if promotional credit offered.
- https://www.cmegroup.com/market-data/real-time-futures-and-options-data-api.html — direct API exists, no established $0 continuing entitlement.

## Narrow independent quote plan (historical only, not live)
Dataset GLBX.MDP3, raw_symbol candidates NQU6 and MNQU6 (verify mapping/contract identity before acquisition), schema ohlcv-1s. NY EDT, UTC boundaries, end exclusive. Each request separate for traceability. First compare MNQU6, then NQU6 only if justified; two dates each.
| Date | Start UTC | End UTC | Expected minute bins |
|---|---|---|---|
| Aug17 | 2026-08-16T22:00:00Z | 2026-08-17T13:33:00Z | 933 |
| Aug20 | 2026-08-19T22:00:00Z | 2026-08-20T13:41:00Z | 941 |

Example metadata-only command, NOT executed:
```
python provider_audit.py estimate --symbol MNQU6 --schema ohlcv-1s --start 2026-08-16T22:00:00Z --end 2026-08-17T13:33:00Z
```
Do not run until account holder confirms access and terms. No actual cost estimate established. Existing CLI now accepts ohlcv-1s and ohlcv-1m. Mocked tests prove dispatch to get_cost only; mock dollar amount is not a quote. 9 focused tests passed (3 new). Existing trades adapter unchanged; no OHLCV ingestion implemented here.

After permission: retain exact symbol mapping, original data and query metadata privately, distinguish ts_recv aggregation from event-clock records, verify order, tick grid, OHLCV and interval coverage, aggregate genuine 1s records to 30s/1m only after reconciliation, do not fill missing intervals with invented trades, compare overlap with existing archive and quantify discrepancies; distinguish an empty second from an unverified data gap. No actual receipt timestamp or source selection inferred from historical data. This is independent data reconciliation, not independent source decisions.

## Provider support request (draft only; not sent)
Official contact: https://support.ninjatrader.com/s/contactsupport?language=en_US

Subject: Personal research / simulation-only MNQ closed-bar data export

I am evaluating a personal, non-commercial MNQ research application in El Salvador, without live trading, distribution or third-party access. Before starting the free trial, please confirm in writing whether my trial permits (1) dated MNQ historical and real-time 30-second OHLCV bars in Desktop, (2) a read-only NinjaScript indicator that exports completed bars to a private local folder, (3) programmatic processing of those files by a local Python research process, (4) retention after trial expiration, (5) simulation-only use with no funded account, and (6) any applicable CME non-display license, territorial eligibility, additional fees or limitations. Please specify whether delayed data is available after the trial and whether the same local export/processing permissions apply. I do not authorize a subscription, deposit or live trading. A general capability description is not a grant of permission; please identify the actual entitlement/terms for this usage.

## Disposition
Priority is written provider confirmation and an authorized native platform before starting the limited trial. Historical quote plan secondary and does not remove the methodological blocker in section297. No actual market-data access or demo connection, no new source evidence, matrix v94 unchanged. No full bridge rerun; existing M1 projection unchanged. No costs or orders.

Section 473: G2 provider documentation and local provenance audit. Public HFD documentation checked 2026-12-13: https://historicalfuturesdata.com/en/docs defines ts as feed reception, not CME exchange event; dated contract schema matches local. https://historicalfuturesdata.com/en/browse/MNQ describes free MNQZ6 Nov9 UTC sample of 3,254,762 records, consistent with local bytes/count/contract; no independent published checksum matched. https://historicalfuturesdata.com/en/samples describes private/internal research-only use of ES/NQ pack, not exact MNQ entitlement proof. Full historical archive is paid; no purchase, download, signup or API use. Revalidated all local records and original SHA; four Parquet groups, no custom metadata; zero equal adjacent timestamps, positive delta gcd and minimum 1000ns, 1,452,899 on millisecond grid and 1,801,863 off grid. Observed microsecond spacing is not independent clock accuracy. Earlier 8,280 10s bars reconciled per prior report, not rerun. Clarifies interpretation of472 as documented feed-receive basis, but file-specific clock/authentication, exact permission, exchange completeness, original Fede feed and holdout remain unverified. Ten focused tests (2 new,8 intake regressions)3.292s; digest d58d34526d6558eea6873e48ff247de8b2e60cb61a61b9a747bd645119dfe551. No raw data published, no new backtest or rule promotion. G1/G2 open, V1/V2 unchanged, Personal 3 used, Fabio paused.
