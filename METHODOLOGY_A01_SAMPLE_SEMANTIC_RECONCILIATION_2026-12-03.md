# A01 - full sample semantic reconciliation and data access decision (2026-12-03)

## VERIFIED

Reopened the original sample README, vendor verification script and six source market-data files. Prior pack hash audit on December 1 did not finish semantic reconciliation. This increment independently reconstructed every observed UTC minute from the original dated-contract prints using vectorized pandas grouping (floor UTC timestamp to minute, preserve raw chronological order; OHLC from first/max/min/last price; sum volume and trade_count; count records).

| Contract | Print records | Contracts | OHLCV + trade_count rows | Per-minute CSV rows | RTH minutes | RTH delta |
|---|---:|---:|---:|---:|---:|---:|
| NQZ6 | 710815 | 766017 | 1380/1380 | 1380/1380 | 390 | -1302 |
| ESZ6 | 1481669 | 1861062 | 1380/1380 | 1380/1380 | 390 | -15579 |

All 2760 minute timestamps and six numeric OHLCV/trade_count fields per minute match the vendor's published bar files exactly (16560 numeric comparisons). The minute-volume CSVs also match all timestamps and three numeric fields (8280 comparisons). Both raw files have strictly increasing unique timestamps, positive volume and trade_count >= 1; bid_sz+ask_sz equals volume for every record. No record has trade_count > 1 or positive volume on both sides in this sample. Receipt timestamp precision is not exchange-event latency evidence. Internal consistency is not independent proof of exchange feed completeness, correct aggressor classification or individual order identity. Published bars are continuous but reconcile in this particular window; do not generalize across rolls. This covers the existing one UTC date, not two independent sessions or a new multiday sample.

Reproduction from repository root with existing venv:
```python
import pandas as pd
from pathlib import Path
d = Path("data/sample/es-nq-tick-sample-2026-11-09")
for sym in ("NQ", "ES"):
    t = pd.read_parquet(d / f"{sym}Z6_2026-11-09_ticks.parquet")
    b = pd.read_parquet(d / f"{sym}_2026-11-09_1m.parquet")
    c = pd.read_csv(d / f"{sym}Z6_2026-11-09_minute_volume.csv")
    assert t.ts.is_monotonic_increasing and t.ts.is_unique
    assert (t.volume > 0).all() and (t.trade_count >= 1).all()
    assert (t.bid_sz.astype("int64") + t.ask_sz.astype("int64") == t.volume).all()
    g = t.groupby(t.ts.dt.floor("min"), sort=True).agg(
        open=("price","first"), high=("price","max"), low=("price","min"),
        close=("price","last"), volume=("volume","sum"),
        trade_count=("trade_count","sum"), records=("price","size")).reset_index()
    pd.testing.assert_frame_equal(g[b.columns], b, check_dtype=False)
    c["ts"] = pd.to_datetime(c.pop("minute_utc"), utc=True)
    pd.testing.assert_frame_equal(g[c.columns], c, check_dtype=False)
```

## Additional public dataset search

- https://github.com/TamaraKGreen/nq-futures-stats-research/blob/main/DATA.md explicitly documents one-minute NQ buy/sell volume and delta from 2020-2026, but no tick data; vendor rights require review. Not downloaded or ingested. Could support a separate aggregate-only study after provenance/licensing checks; cannot reconstruct volume-at-price or footprint from minute aggregates.
- https://github.com/Prat617/nq-futures-stats describes daily bars/session summaries and profiles, not verified raw NQ trade prints.
- https://huggingface.co/datasets/lynx1231/historical-equity-index-futures-data-sample is daily/minute data, not the required executed-print schema.
- https://historicalfuturesdata.com/en/browse/NQ advertises paid historical ticks; the free 10-second bar sample is not a new tick session. Existing free tick pack confirmed identical source. No purchase or account creation.

No additional appropriate free, authorized multiday raw NQ print sample confirmed in this search. Do not substitute minute delta or synthetic volume for executed price-level flow. Previous acquisition plan remains unchanged.

## F01 / A01 status

The source transcript directory contains metadata only for the definitive Fede video, not a full transcript. New public searches located the same Day 22/32 official videos, not readable primary explanations. No new Fede rule or source example adjudicated. F01 and A01 remain in_progress; 0/28 complete, 18 pending, 8 blocked. The useful next dependency is authorized readable original clips/transcripts and multiday dated NQ/ES prints. No operational code changes, signals, backtest, optimization, P&L, Mixta or live execution.
