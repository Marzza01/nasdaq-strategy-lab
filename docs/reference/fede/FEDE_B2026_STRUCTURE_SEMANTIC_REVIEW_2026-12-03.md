# Fede B-2026 - structure semantics and timeframe-scope reconciliation

Date: 2026-12-03

## Purpose

Reconcile the Day 22 Daily Bias lesson, Day 32 internal/external structure lesson, and Day 47 top-down lesson before assigning external/internal labels to the six historical review events. This is a source interpretation and review aid, not a swing selection, trading rule implementation, or signal.

## Source-grounded definitions and scope

| Source | Stated frame / example | External liquidity / structure | Internal liquidity / structure | Evidence |
|---|---|---|---|---|
| Day 32 | Explicitly says the definitions in this lesson are being discussed on the Daily timeframe | A relevant Daily swing high or swing low | A three-candle Daily FVG | 00:00:30-01:11; 00:01:43-02:45; 00:06:40-07:10 |
| Day 22 | A worked 4H example within a Daily Bias / multi-timeframe read | The relevant 4H low at the outer edge of the illustrated last-high/last-low range | Price action inside that 4H high/low range | 00:30:36-00:31:36 |
| Day 47 | Top-down sequence | Relevant external swings are more meaningful for SMT than arbitrary internal swings | Lower-timeframe structures are read within the higher-timeframe context | 00:00:34-00:04:54; 00:20:19-00:21:45 |

**Interpretation:** external/internal is frame-scoped in the examples, not a universal label attached to a price pivot regardless of timeframe. Day 32 gives a clear Daily-specific taxonomy. Day 22 also uses the terms relative to a 4H range in one worked example. The correct review must record the timeframe and exact enclosing range before classifying a candidate.

## Additional source findings

### Day 22 - continuation versus countertrend change

- At 27:15-27:29, the presenter says not to trade against the current trend merely to predict a reversal; PDH/PDL are confluences, not a license to anticipate.
- At 28:00-29:05, he reviews the 4H structure, notes that lower lows have not been displaced/confirmed in the way he expects, and continues to treat the structure as bearish in that example.
- At 29:05-29:58, he identifies candidate swing highs for short continuation and says he would not seek countertrend trades without a 1H/4H structure break, or a 15m break coming from a very relevant zone.
- At 30:36-31:36, he says the 4H low is external liquidity in that example, the movement inside the last relevant high/low is internal, and a relevant structure break plus external-liquidity context is needed before considering a countertrend buy. He says his default is to join the trend already demonstrated by price.
- At 32:07-32:22, he summarizes marking relevant liquidity, structure, PDCC, PDH and PDL, then scaling timeframes for clarity.

These are descriptive statements from a Bootcamp lesson and its worked chart. They do not establish a numeric swing selector or override the definitive 2026 model hierarchy.

### Day 32 - Daily internal/external liquidity

- At 00:00:30-01:11, the presenter explicitly scopes the definitions to Daily: internal liquidity is a three-candle FVG; external liquidity is a relevant Daily swing high/low.
- At 00:01:43-02:45 and 00:06:40-07:10, he describes recurring movement from external liquidity to internal liquidity and then toward another external level, and explains that scaling down to 4H/1H reveals additional structures/liquidity areas inside the Daily framework.
- At 00:07:44-08:13, he walks through a weekly low sweep, a close above a swing high, a return to internal liquidity, and another external-liquidity move. This is an example, not a guaranteed sequence.
- At 00:09:36-10:04 and 00:10:21-11:56, he discusses a bearish Daily structure, a swing-high sweep, a close back below the relevant points, and the nearer downside objective when the broader move appears to be tiring. This illustrates contextual target selection, not a universal nearest-target formula.
- At 00:13:15-14:22 and 00:14:30-15:06, he describes a Daily close above a swing high as evidence that the bearish trend may be tiring, then looks toward the next external swing and internal FVG context. The example is not a mechanical reversal rule.
- At 00:18:55-19:20, he again describes moving between Daily swing highs/lows and uses SMT on an external-liquidity event as confluence.
- At 00:20:02-20:56, he gives a lower-timeframe example with a low sweep, OB reaction, bullish structure break and 1m IFVG; the chart's exact labels and prices remain unreadable in the recovered preview.
- At 00:22:06-22:10, he emphasizes waiting for lower timeframes to align with the established daily direction and provide an entry model.

### Day 32 - 1080p visual cross-check (2026-12-05)

The original public 1080p source was reopened around 06:40-08:25. Nineteen SHA-256-indexed frames are recorded in reports/fede_day32_structure_external_visual_evidence_2026-12-05/manifest.json.

- At 06:40, the two panels are MNQ Daily and MES Daily; an A+ setup checklist and an SMT annotation are visible on the MNQ panel.
- At 06:50-07:00, MNQ is changed to 4H and a high/low structure range plus SMT annotation are visible. This is a 4H example, not the Daily external range.
- At 07:20-07:35, MNQ/Nasdaq and MES/S&P 500 are shown side by side on Daily.
- At 07:45, MNQ is temporarily shown on Weekly while the presenter refers to a relevant Weekly low. From 07:50 onward the MNQ panel returns to Daily.
- At 07:55-08:25, the MNQ Daily chart receives hand-drawn swing/reference lines and a later boxed zone. The MES panel remains visible as context; the excerpt does not show a matching, explicitly labelled FVG boundary pair for MES.
- Automatic captions at 07:44-08:13 describe a Weekly low sweep, a close above a swing high, and repeated movement from external liquidity toward internal liquidity. At 08:13 the presenter is captioned as saying price is inside an internal-liquidity range. This is one example, not a guaranteed sequence.

The visuals establish the two instruments and timeframe transitions, but do not expose exact numeric upper/lower boundaries for the internal FVG on both panels. The 08:13 caption and the exact relationship between the boxed MNQ zone and the previously defined three-candle Daily FVG remain provisional pending human audio/chart adjudication.

## Engineering consequences

1. Do not infer source-defined external/internal labels from geometric range containment alone.
2. Store the analysis timeframe with every manual range label. A 4H external range in a Day 22 example is not automatically a Daily external swing.
3. On Daily, treat relevant swing highs/lows as external-liquidity candidates and three-candle FVGs as internal-liquidity candidates, as described in Day 32.
4. Lower-timeframe pivots and ranges are supporting structure candidates; do not promote them to Daily external liquidity without source/chart adjudication.
5. A lower-timeframe break or FVG reaction is not by itself proof of a higher-timeframe trend reversal. The Day 22 example requires a relevant structure break from a significant zone before considering countertrend buys.
6. Do not impose a pivot width, minimum swing size, close threshold, or deterministic selector that the source does not specify.
7. The current range-nesting CSV remains a geometric inspection aid. Its 137 candidate ranges and 78 containment observations are not 137/78 source-adjudicated structures.
8. A separate Daily FVG inventory now contains 88 three-candle candidates (MNQ 32, NQ 31, ES 25) from nominal 1380-minute futures-session bars (complete early closes may be 1140 minutes) and 242 event-context rows formed before the six event decisions. The intraday FVG/POI extract still covers 5m, 15m, 1h and 4h only. Daily history begins 2026-05-26 and is truncated before that date; the June 3 sample has zero MNQ/NQ candidates inside the available history and one ES candidate, which does not prove older MNQ/NQ Daily FVGs did not exist. No fill, mitigation, invalidation or relevance rule is inferred.
9. Exact levels, chart boundaries and event-specific external/internal selections remain pending original visual/audio review. Day 32's 1080p cross-check now confirms the MNQ/MES Daily layout and the later MNQ Weekly-to-Daily example, but not matching numeric FVG boundaries on both panels.

## Event review status

Six primary events remain unadjudicated. No Daily Bias, external range, internal FVG, Protected High/Low, model, signal, backtest trade or live order is selected by this report.

## Sources

- Day 22 Daily Bias: https://www.youtube.com/watch?v=pF3-VLd0Tgg
- Day 32 Internal/External Structure: https://www.youtube.com/watch?v=f6s15gIdifA
- Day 47 Top-down analysis: https://www.youtube.com/watch?v=IBQs-wdBQ6g
- Definitive 2026 strategy remains the authority for current models, windows and risk.


## Daily FVG candidate inventory (2026-12-03)

Day 32 defines Daily internal liquidity as a three-candle FVG. A separate geometry inventory was generated from nominal 1380-minute MNQ/NQ/ES futures-session bars, retaining complete early closes and excluding incomplete sessions: 88 candidates total (32 MNQ, 31 NQ, 25 ES) and 242 event-context rows formed before each decision. Source coverage is MNQ 132/132 complete sessions, NQ 131/132, and ES 125/132; incomplete sessions are excluded from three-bar windows, while complete early closes are retained using their expected session length. The sample starts 2026-05-26 and is not full history. June 3 has zero MNQ/NQ candidates within the sample and one ES candidate; this cannot rule out older pre-sample gaps. Candidates are not declared relevant, active, unfilled, mitigated, invalidated, target, or selected. See `reports/fede_b2026_daily_fvg_candidates_2026-12-03.csv`, `reports/fede_b2026_daily_fvg_event_context_2026-12-03.csv`, and `FEDE_B2026_DAILY_FVG_INVENTORY_2026-12-03.md`.
