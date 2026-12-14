# Fede - tool and platform source inventory

Date: 2026-12-04
Status: expanded; 50/50 Bootcamp captions recovered and indexed (65,814 cues). Primary captions verify the 2025 platform/workflow tools; exact current 2026 personal stack remains to be confirmed.

## Tools and platforms identified

| Tool | Role in the available sources | Evidence level | Remaining check |
|---|---|---|---|
| ICT Killzones + Pivots [TFO] by tradeforopp | Fede explicitly names the public TradingView script in the 2025-06-22 primary video. On 30m it segments Asia, London, NY AM and NY PM; he retains Asia high and London high/low plus True Day Open, hides Killzone boxes/display text/day labels, and uses session highs/lows as liquidity references. The official listing describes fully configurable sessions and highs/lows extended until traded through. | Primary Spanish auto-caption plus official TradingView listing; timestamped 00:01:55-00:12:30 | Script identity/author are verified. Fede's saved timezone/session times, exact historical revision, pivot body/wick semantics and current 2026 usage remain unverified; later range-level/statistics features are not proven to be part of his 2025 setup. |
| TradingView | Day 4 captions identify TradingView as Fede's preferred futures charting platform; he performs analysis there, connects a futures broker and uses it for position sizing/risk calculation. | primary Spanish auto-caption of primary video | Verify against original audio and current setup; beginner lesson does not prove current personal usage. |
| FX Replay | Day 4 introduces FX Replay for historical replay; Day 41 uses it to backtest Fede's futures strategy. | primary Spanish auto-caption | No current personal workflow/template verified. |
| Tradovate | Day 4 calls it Fede's preferred broker connection for TradingView; Day 40 confirms he chose it over Rithmic in his Apex setup. | Primary Spanish auto-captions | Historical 2025 setup; current 2026 connection not verified. |
| Rithmic | Alternative Apex broker/data connection; Day 4 says it can connect through NinjaTrader or Tradovate. | Primary Spanish auto-captions | Fede says he chose Tradovate, not Rithmic, in Day 40. |
| NinjaTrader | Kept open alongside TradingView for replicating Apex account trades; described as more complex than TradingView. | Primary Spanish auto-caption, Day 4 | Account replication workflow, not his preferred charting platform. |
| Position Size | Named app/calculator for sizing risk and position size. | Primary Spanish auto-caption, Day 4 | Exact publisher, URL and contract settings not identified. |
| Notion | Day 4 presents Notion as a trade journal; Days 31 and 38 describe journaling every trade there. | primary Spanish auto-caption | No current journal template or current usage verified. |
| Forex Factory | Day 4 identifies Forex Factory as a news calendar; Day 24 discusses high-impact red-folder news and Data High/Data Low context. | primary Spanish auto-caption | No exact news buffer or current 2026 filter rule. |
| MetaTrader | Day 4 presents it as a forex alternative, not the preferred futures platform. | Primary Spanish auto-caption | No current NQ workflow evidence. |
| Apex Trade Copier | Day 40 demonstrates Apex's native copier for replicating TradingView-originated trades across Apex accounts. | Primary Spanish auto-caption | 2025 setup only; account rules/configuration not independently audited. |
| MyFundFutures / Topstep replicator | Day 40 mentions a cross-firm copier Fede intended to test across Apex, MyFundFutures and Topstep. | Primary Spanish auto-caption | He had not yet tested it in that lesson; not a confirmed production tool. |
| TradeSyncer | Only a secondary editorial profile links it; not confirmed in the recovered primary captions. | Secondary editorial review | No routing/configuration or latency/risk-control audit. |
| Apex / Lucid / Tradeify / Alpha Futures | Recent public descriptions include codes/referrals; Apex and Lucid appear in other public platform/funding content. | Secondary editorial review | Referral links are not proof of exclusive broker use; firm rules change. |

## Primary and secondary source references

- Fede's indicator video: https://www.youtube.com/watch?v=rYrrDLdnge4 (2025-06-22).
- Official open-source TradingView listing: https://www.tradingview.com/script/nW5oGfdO-ICT-Killzones-Pivots-TFO/ (author: tradeforopp).
- Fede's Day 4 Platforms & Broker video: https://www.youtube.com/watch?v=i4P9gfjQs6A (2025-02-20; 58:07).
- Day 40 funded accounts/copier (video intro says Day 41; dated 2025-03-28): https://www.youtube.com/watch?v=HUK6sYyIiPY.
- Day 41 futures strategy backtesting: https://www.youtube.com/watch?v=3k8A7c29MmE.
- Day 41 futures strategy backtesting: https://www.youtube.com/watch?v=3k8A7c29MmE.
- Official current bootcamp page: https://fedeesses.com/bootcamp (50 lessons / five modules).
- Secondary profile/source map: https://www.marketframework.com/traders/fede-esses.


## Tool-use distinction

The Day 4 lesson is a beginner platform survey and primary auto-caption source. It directly identifies TradingView as Fede's preferred futures chart platform and introduces Tradovate, Rithmic, NinjaTrader, Position Size, FX Replay, Notion, Forex Factory and MetaTrader. Day 40 confirms Apex Trade Copier and a separate MyFundFutures/Topstep replicator that he had not yet tested. These 2025 lessons do not prove that every tool remains in his 2026 personal stack. Fede's June 2025 video identifies the TFO/Trade Forop script and his display preferences; the current official listing documents later configurable session, pivot, range-level and hit-rate features, but those later features are not attributed to Fede without evidence. Keep `used_by_Fede`, `recommended_to_students` and `historical_alternative` as separate evidence labels.

**Data-use boundary:** TradingView's Terms restrict non-display use of its market data, charts, alerts and webhooks for algorithmic decision-making. The project must continue to use independently licensed exchange data for any automated analysis; TradingView remains a human-readable charting reference, not a machine input.


## Primary indicator video ? transcript recovery

The full Spanish auto-caption VTT was recovered for https://www.youtube.com/watch?v=rYrrDLdnge4 (SHA-256 `95d2690118fe0ac12c1124fb1c426339734ce37cfdeb04c113eff73e257e0c07`). See `FEDE_KILLZONE_PIVOTS_PRIMARY_REVIEW_2026-12-03.md` and `reports/fede_killzone_pivots_primary_caption_review_2026-12-03.json`. This upgrades the indicator identity from a secondary attribution to a direct primary-source statement. The speaker explicitly says that above New York Midnight Open may be a favorable sell area and below it a favorable buy area, but explicitly warns this does not determine the day's direction.
