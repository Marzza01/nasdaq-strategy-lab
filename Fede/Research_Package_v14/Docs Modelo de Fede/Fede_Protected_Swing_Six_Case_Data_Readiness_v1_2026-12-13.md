# Fede — Six-case synchronized data readiness (section 477)

Date: 2026-12-13. This is a data-provenance and timestamp-availability audit for the six pending 2026 Protected Swing review cases. It does not select swings, adjudicate SMT or generate trades.

## 1. Source and coverage

The existing full-session archive is derived from public MultiAlphas ES/NQ/MNQ 1-minute CSV samples. The timestamps are UTC **bar starts**, converted to America/New_York. The expected full session is 1,380 minutes.

All six target dates have 1,380 common NQ/ES/MNQ minute timestamps, with no duplicate or missing minute in those sessions. The raw symbol samples contain all 1,380 corresponding timestamps on every target date. The NQ and ES raw OHLCV values match the derived common file exactly on these dates; MNQ has the same timestamp set.

| Case date | Window | Direction | Common 1m rows | Freeze / reclaim / decision bars |
|---|---|---|---:|---:|
| 2026-06-03 | NY AM | Short | 1,380 | 3/3 |
| 2026-07-31 | NY AM | Long | 1,380 | 3/3 |
| 2026-08-07 | NY AM | Short | 1,380 | 3/3 |
| 2026-09-25 | NY AM | Short | 1,380 | 3/3 |
| 2026-10-07 | NY AM | Short | 1,380 | 3/3 |
| 2026-10-14 | Asia | Long | 1,380 | 3/3 |

The full archive has 181,432 timestamps common across all three instruments. Its eight documented cross-symbol timestamp mismatches occur outside these six target sessions. The archive also flags three short sessions and isolated missing minutes elsewhere; no prices are interpolated. Those archive-wide exceptions are not silently treated as complete.

## 2. No-lookahead timestamp convention

A 1-minute timestamp marks the **start** of the bar. Its OHLCV is not complete until one minute later. For a cutoff at T, this audit therefore uses the bar starting at T−1 minute, whose close becomes available at T. It does not use the bar starting at T as if its final OHLC were already known.

The 18-row snapshot CSV identifies the last completed NQ, ES and MNQ 1-minute bar at each case's freeze, reclaim-availability and decision cutoff. NQ/ES values are checked against both raw samples and the common derived dataset; MNQ timestamps are checked against the same common minute set.

The 54-row HTF CSV identifies the last completed 15m, 60m and 240m bar for MNQ, NQ and ES at each case decision. Only complete bars with bucket_end less than or equal to the decision cutoff are admitted. For every case, the last completed bucket boundary matches across all three instruments at each timeframe.

## 3. Higher-timeframe availability

All six cases have 92 complete 15m, 23 complete 60m and 6 complete 240m bars per symbol for their trading date. The most recent completed bar ends available by the decision cutoff are:

| Date | Decision ET | 15m end | 60m end | 240m end |
|---|---|---|---|---|
| 2026-06-03 | 09:55 | 09:45 | 09:00 | 06:00 |
| 2026-07-31 | 10:30 | 10:30 | 10:00 | 10:00 |
| 2026-08-07 | 10:00 | 10:00 | 10:00 | 10:00 |
| 2026-09-25 | 10:05 | 10:00 | 10:00 | 10:00 |
| 2026-10-07 | 10:28 | 10:15 | 10:00 | 10:00 |
| 2026-10-14 | 08:47 | 08:45 | 08:00 | 06:00 |

The prewindow context manifest has one matching row per case, marked complete with no missing prewindow fields. However, Daily Bias, trade direction, higher-timeframe clarity, liquidity confirmation and other methodology decision flags remain NA. Complete price context is not the same as a completed Fede adjudication.

## 4. Limitations

- MultiAlphas is a public sample source, not a certified original Fede data/execution feed.
- Minute bars establish timestamp alignment, not tick-level ordering within a minute.
- OHLCV does not include true aggressor-side volume, BBO or market depth.
- Derived 15m/60m/240m bars are anchored at 18:00 ET. This engineering convention must be compared with Fede's chart-platform boundaries before structural labels are assigned.
- The audit proves data readiness and as-of bar availability only. It does not prove an NQ/ES SMT divergence, select an external swing or identify a Protected High/Low.

## 5. Outputs and disposition

- reports/fede_protected_swing_case_bar_snapshots_section477_2026-12-13.csv — 18 as-of 1m snapshots.
- reports/fede_protected_swing_case_htf_availability_section477_2026-12-13.csv — 54 completed HTF availability rows.
- reports/fede_protected_swing_data_readiness_section477_2026-12-13.json — source hashes, coverage, timing checks and limitations.

The six manual cases remain pending. Their decision fields are unchanged. Section 475's 127 candidates remain unselected. No SMT adjudications, structure labels, trade signals, backtest trades or live orders were produced. G1 remains open.

**Disposition:** all six cases are now technically ready for synchronized NQ/ES/MNQ manual chart review, subject to the public-sample and 18:00 ET bar-anchor limitations. The next step is case-by-case external/internal swing and SMT candidate review, not automatic entry generation.

## 6. Publication validation

The generated CSVs contain timestamp/coverage metadata and pre-existing case reference levels, not raw OHLCV bars. The obsolete CSVs and report were regenerated after the implementation was updated to omit raw OHLCV. Both output SHA-256 digests were reproduced. The focused regression passed 21/21 tests (8 section 477, 8 section 476, 5 section 475). G1 and G2 remain open; no changes to V1/V2 or source adjudication.
