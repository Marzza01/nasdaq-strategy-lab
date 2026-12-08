# Fede Esses ? 100% Effective IFVG Backtesting: primary-source review

Date: 2026-12-08

**Status: ASR_CONTENT_REVIEWED; historical May backtesting demonstration. Captions only; no independent audio/chart adjudication or full machine-readable trade ledger. The 100% figure is a small-sample, self-reported streak, not validated performance.**

## Source identity

- Title: 100% Effective IFVG Backtesting (Best Trading Strategy)
- Video ID: yjWubRmC1wo
- URL: https://www.youtube.com/watch?v=yjWubRmC1wo
- Playlist position: 14/27
- Duration: 37:03
- Track: Spanish original automatic captions (es-orig)
- Caption cues: 1803
- VTT size: 320769 bytes
- VTT SHA-256: ab2fddf7d99855bef88c2bf822e72fa5c0e5f4d1f2808c43558dfced93364176

## Entry model and risk framework described

The speaker lists a multi-confluence model:

1. Daily Bias.
2. Higher-timeframe point of interest.
3. Market Structure Shift / BOS / liquidity shift.
4. Discount or premium location.
5. SMT between NQ and ES, combined with an IFVG.

The speaker demonstrates cross-index confirmation: for example, ES sweeps a relevant low while NQ does not, or the indices align around a higher-timeframe POI. A lower-timeframe IFVG is not sufficient by itself.

Risk sizing is discretionary by setup quality in this video:
- Approximately 1% risk for a setup with the full confluence stack.
- Approximately 0.5% for a weaker / incomplete setup.
- The speaker refers to a 50,000 account and describes taking six trades in the demonstrated sample. This is not a complete formal risk contract.

## Timestamped findings

| Topic | What the source says | Time |
|---|---|---|
| Sample scope | The speaker introduces a backtest of May on Nasdaq and S&P 500, intending to review roughly May 1?20. The video ends before completing that planned period. | 00:00:11?00:04:05; 00:35:16?00:36:00 |
| Separate live-trade result | At the start, he separately describes a live trade / daily PnL of roughly $1,800 and a 0.75% position. This is not part of the six-trade backtest sample and must not be combined with it. | 00:00:25?00:02:30 |
| Cross-index context | The example uses ES and NQ together; a Breaker Block / POI and liquidity behavior on one index are compared with NQ. | 00:01:31?00:02:30 |
| Entry model checklist | He lists Daily Bias, HTF POI, MSS/BOS/liquidity shift, discount and SMT with IFVG as the confluence stack. | 00:03:09?00:03:33 |
| Daily structure | He reviews hourly/daily structure, prior-day lows and 15m breaks before deciding whether a long or short is appropriate. | 00:04:42?00:05:40 |
| Gap context | A gap may produce either a sell toward the gap or a buy in alignment with the bias; the direction is selected from the broader context, not from the gap alone. | 00:05:43?00:06:40 |
| Risk per trade | He says the backtest examples will use 1% risk per trade. | 00:07:12?00:07:20 |
| Confirmation quality | He seeks the IFVG with the strongest confirmations and says he is not trying to take the best possible price; he is prioritizing confluence. | 00:08:20?00:09:20 |
| No-trade decisions | He explicitly says there are days when he does not trade if the setup does not appear or the bias is unclear. | 00:11:15?00:12:30; 00:27:50?00:30:10 |
| Reduced risk | One weaker setup is marked as valid but taken at 0.5% because it lacks some of the full confluences. | 00:13:00?00:14:00 |
| SMT as confirmation | An ES/NQ divergence is used to add confirmation; the speaker says it upgrades the quality of the trade when the rest of the setup is present. | 00:13:30?00:14:50 |
| Early exit | He says the only reason he would close a trade early is a contrary SMT developing between ES and NQ. | 00:23:24?00:23:42 |
| Six-trade result | The speaker counts six trades and six wins in the displayed sequence, describing a 100% win rate for that stage. | 00:30:56?00:31:05; 00:34:47?00:35:00; 00:36:19?00:36:36 |
| 1% vs 0.5% distinction | He reiterates that very strong setups receive 1% risk, while weaker setups may receive 0.5%. | 00:34:16?00:34:55 |

## Performance-claim audit

The title's 100% claim is limited by the source's own scope:

- The video says it is reviewing May 1?20 but explicitly stops before completing the planned 20-day period.
- The speaker counts six trades and six consecutive wins in the segment. The 100% figure therefore describes that short displayed streak, not a completed monthly sample.
- The source does not provide a full timestamped trade ledger, complete set of qualifying and rejected opportunities, or independently reproducible entry/exit records.
- No commissions, exchange fees, slippage, spread, data-source details, or out-of-sample holdout are documented in the captions.
- The opening live PnL example is separate from the backtest and must not be included in the six-trade statistic.

The correct classification is **self-reported six-win streak in an incomplete historical sample**, not verified 100% strategy performance.

## Historical interpretation and implementation boundary

1. This source is a higher-confluence NQ/ES variant; SMT is an additional cross-index filter, not a standalone entry.
2. The source describes discretionary sizing at 1% for full confluence and 0.5% for weaker setups. This is a 2024 source-specific risk variant, not a complete portfolio risk contract.
3. The model allows no-trade sessions; it does not require a trade every day.
4. The speaker's early-exit rule is linked to contrary SMT. No universal stop-to-BE rule is established in this clip.
5. The six-win streak cannot validate the strategy's win rate, expectancy, or profitability.
6. The live $1,800 example is kept separate from the historical backtest.

No definitive-2026 rule is promoted. IFVG body-vs-wick and Asia remain unresolved; the B-2026 backtest gate remains closed. No signals, backtest trades, live orders or production-code changes were created.
