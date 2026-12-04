# Fede - additional historical Bootcamp methodology findings

Date: 2026-12-03
Sources: 50 Spanish YouTube auto-caption transcripts from the 50-lesson Esses Bootcamp (65,814 timestamped cues). This note separates the 2025 educational course from the definitive 2026 strategy; older rules must not silently override the later source.

## 1. Market structure: BOS and CHoCH / MSS (Day 9)

- A bullish BOS is described as continuation when a higher high breaks the prior high; a bearish BOS is continuation when a lower low breaks the prior low.
- Fede explicitly says it is **not** a BOS if the candle does not close completely beyond the relevant high/low. A wick that reaches beyond the swing but fails to close is not accepted as a structure break in this lesson.
- He distinguishes BOS (continuation break) from CHoCH / MSS (change of character / market structure shift). The transcript describes the terminology but the exact protected swing selection and timeframe hierarchy are not fully specified here.
- This is a historical Bootcamp definition; the definitive 2026 structure selection still requires Day 32/47 chart adjudication.

Source: https://www.youtube.com/watch?v=SuJNZM2pzmI (Day 9, approx. 01:58-05:00; close requirement approx. 03:47-04:25).

## 2. High-impact news: Data High / Data Low (Day 24)

- Fede distinguishes high-impact red-folder releases (examples: CPI, PPI, FOMC, NFP) from lower-impact events. The lesson says to wait for the red-folder release rather than enter immediately beforehand; it does not provide a universal minute buffer.
- The release candle can leave an extreme upper wick (Data High) and lower wick (Data Low). These extremes become reference liquidity areas / potential magnets for subsequent price movement.
- He says to align Data High/Low with the prevailing trend and broader context. The illustrated sequence uses a liquidity sweep and then an FVG/IFVG-style entry; the untouched opposite Data High/Low may serve as a target.
- This is a news-day contextual setup, not a guaranteed target or a universal rule that price must revisit both extremes. The source explicitly says not every day produces a clean entry.

Source: https://www.youtube.com/watch?v=LjgljoWDcWc (Day 24, approx. 00:00-15:44; red-folder examples, liquidity sweep and FVG entry around 04:00-09:45).

## 3. Quarter Theory (Day 30)

- The lesson divides larger cycles into four quarters: year into three-month blocks, month into weeks, week into days, day into sessions, and intraday sessions into 90-minute quarters.
- In the New York example, he uses a 90-minute sequence beginning around 06:00 ET: Q1 06:00-07:30, Q2 07:30-09:00, Q3 09:00-10:30, Q4 10:30-12:00. The lesson refers to the Q2 open as a "true open" and describes Q1/Q2/Q3/Q4 roles using continuation, accumulation, manipulation and distribution patterns.
- Two alternative quarter sequences are discussed, so the framework is probabilistic/contextual rather than a deterministic four-step sequence. He says he generally does not trade Q4 in the illustrated New York schedule.
- Do not hard-code these 2025 clock boundaries into the definitive 2026 strategy without confirming timezone, daylight-saving handling and current use.

Source: https://www.youtube.com/watch?v=LKD0vQlI1yQ (Day 30, approx. 00:00-17:00).

## 4. Historical Trading Plan / risk and time filters (Day 31 and Day 38)

The 2025 Bootcamp plan describes a concrete operating template:

- Top-down analysis from Daily / 4H / 1H into 15m, 30m and 5m; POIs can be Daily, 4H or 1H zones, with entry refinement on lower timeframes.
- The Day 31 plan states 0.5% risk per trade, maximum two trades per day, maximum 1% total daily risk and stopping after two full losses. It describes a New York window around 09:30-11:00 ET and avoiding the PM session in that template.
- It says not to enter before red-folder CPI, PPI, FOMC or NFP releases; no fixed number of minutes is specified.
- POIs named include FVG, Order Block and Breaker Block; Day 31 calls out 4H/1H/Daily areas but does not define Breaker formation or lifecycle.
- Day 38 shows an IFVG entry with stop beyond the candle that creates the IFVG or beyond the last relevant swing; it describes 0.5% risk per trade, two trades/day and 1% daily maximum.

**Version conflict:** the definitive 2026 source describes 0.5%-0.7% risk and one trade per session, with two distinct 90-minute windows. Treat that later rule set as a separate version; do not merge the 2025 two-trade/1% plan into the 2026 model.

Sources: https://www.youtube.com/watch?v=8-gG13AyuSA (Day 31, approx. 05:00-18:00) and https://www.youtube.com/watch?v=VYPi2B-B7aw (Day 38, approx. 04:40-07:50).

## 5. Tooling and workflow from primary captions (Days 4, 31, 33, 36, 40, 41)

- **TradingView:** Day 4 identifies it as Fede's preferred charting platform for futures and says he uses it for analysis and position sizing; broker connection is part of the described workflow.
- **FX Replay:** introduced in Day 4 and used explicitly in Day 41 to backtest his futures strategy.
- **Notion:** described in Day 4 as a journal; Days 31/38 refer to journaling trades there.
- **Forex Factory:** Day 4 identifies it as an economic calendar; Day 24 uses high-impact news categories as context.
- **MetaTrader:** Day 4 presents it as a forex alternative, not the preferred futures platform.
- **Apex Trade Copier:** Day 40 demonstrates the Apex copier for replicating trades across Apex accounts. A separate MyFundFutures replicator is mentioned as a new tool Fede intended to test, not yet a confirmed production tool in that lesson.
- **Journal/backtest workflow:** Days 33 and 36 cover journal and backtesting; Day 41 applies FX Replay to his futures strategy. Exact journal template and backtest sampling protocol still need chart/audio review.

Sources: Day 4 https://www.youtube.com/watch?v=i4P9gfjQs6A; Day 31 https://www.youtube.com/watch?v=8-gG13AyuSA; Day 33 https://www.youtube.com/watch?v=4lS0aS8TIG0; Day 36 https://www.youtube.com/watch?v=yDxNtEFI-jY; Day 40 https://www.youtube.com/watch?v=HUK6sYyIiPY; Day 41 https://www.youtube.com/watch?v=3k8A7c29MmE.

## 6. Breaker evidence after all 50 captions

- Days 31 and 38 list Breaker Block as a possible POI, often alongside FVG and OB. Day 31 mentions 4H/1H/Daily zones. Day 44 shows a reaction to a Breaker Block in a Forex backtest example.
- Across all 50 captions, no primary lesson defines the formation, close-vs-wick break, zone boundary, opposite-side retest, invalidation or expiry rule. The 2024 secondary course-text lead remains unverified.
- Therefore the Breaker detector remains disabled and the prior geometric candidates remain unlabeled.

## 7. Coverage and limits

- **50/50 Bootcamp videos now have timestamped Spanish auto-captions (100%); 65,814 cues indexed.** The 19 previously missing lessons added 24,338 cues. Verified archive: `../fede_caption_sources_2026-12-03_50videos.zip`, SHA-256 `2ce712fd7cfa721d8bb26782b0bbe7132b0d8821708ddcde93b46c1423c488cb`. The older 32-file archive remains as a historical snapshot.
- All 50 captions are recovered and indexed; targeted review of the newly recovered lessons is complete for the trading-relevant topics below. This is not a claim that every line of every lesson has been manually adjudicated against chart frames.
- Captions establish what Fede said, not chart correctness or event-level adjudication. Full-resolution chart frames and source audio are still needed for the six B-2026 events.


## 8. Trend recognition and multi-timeframe structure (Day 8)

- Bullish trend: higher highs (HH) and higher lows (HL); bearish trend: lower lows (LL) and lower highs (LH).
- The lesson distinguishes a false break/liquidity take from a genuine structural break; a wick alone is not enough to reverse the displayed trend. Read this alongside Day 9's explicit full-candle-close BOS rule.
- The market is fractal: a lower-timeframe move against the higher-timeframe direction can be a retracement rather than a higher-timeframe reversal. Fede says to give greater weight to the higher timeframe when reconciling direction.
- A sideways range without clear displacement is described as a poor trading environment; the lesson recommends joining the impulse rather than trading the pullback.
- This is historical Bootcamp instruction; the exact swing-selection hierarchy in the definitive 2026 model still needs visual adjudication.

Source: https://www.youtube.com/watch?v=gDNUxyVEpdY (Day 8, approx. 01:14-04:45 and 09:14-12:31).

## 9. Simplified daily process described by Fede (Day 35)

- Fede warns against requiring every concept taught in the Bootcamp as a daily confluence. He says Quarter Theory is not a daily tool for him.
- In his 2025 self-description, the recurring core is Daily Bias, liquidity, IFVG/FVG, higher-timeframe structure and SMT. He describes Daily/4H/1H alignment, 15m confirmation, a liquidity sweep reacting at a relevant POI, execution in the direction of the higher-timeframe trend and targeting opposing liquidity through IFVG.
- He gives SMT as a 5m confluence and liquidity/POI zones on 15m/1H/4H. He describes a previous 4H Order Block-only approach as unnecessarily restrictive/overcomplicated.
- Keep this as a 2025 self-report and not as a replacement for the definitive 2026 source.

Source: https://www.youtube.com/watch?v=RkV4Op4S3CA (Day 35, approx. 00:15-02:02 and 03:24-04:18).

## 10. Historical psychology, risk and post-trade process (Days 10, 14, 21, 23, 25, 29, 50)

- Day 14 distinguishes suppressing emotions from managing them; accepting the pre-defined loss/risk before entry is part of reducing fear.
- Day 23 states a historical 0.5% risk per trade and argues for consistent sizing across a sample rather than increasing size after a winning streak. Do not promote this into the definitive 2026 model.
- Day 25 emphasizes journaling bias, confluences, risk and reasons for each trade; reviewing losses for repeated errors such as countertrend pullbacks, FOMO and revenge trading; and following the plan rather than trying to recover a loss immediately. It also calls for daily trade-count, risk, loss and profit limits without giving one universal numeric cap.
- Day 29 describes a morning-focused session, a two-trade limit in that lesson, a full journal review across timeframes and quality over quantity. He says not to stay in lunch/PM searching for a trade after missing the intended AM window; this is his historical workflow, not a universal schedule.
- Day 50 describes few trades and mentions up to three in a day in a special example involving a break-even/closed position. This differs from the two-trade template in Days 29/31.
- These historical course examples conflict with each other and with the definitive 2026 risk rule. Preserve them as versioned statements; do not merge.

Sources: Day 14 https://www.youtube.com/watch?v=v6BQRm1QHO0; Day 23 https://www.youtube.com/watch?v=WYHsyIX40XU; Day 25 https://www.youtube.com/watch?v=MeToLHyuBes; Day 29 https://www.youtube.com/watch?v=Z33AW26cMIU; Day 50 https://www.youtube.com/watch?v=eGOv_doBfJc.

## 11. Forex backtest is a separate market-specific example (Day 44)

Day 44 applies Daily Bias, 4H/1H context, lower-timeframe structure/POI, liquidity sweep, FVG/IFVG reaction and structure break/retest to EUR/USD. Fede calls out spread and Forex-specific session/manipulation differences. Do not port the exact Forex entries, stops or timing to NQ futures.

Source: https://www.youtube.com/watch?v=2AX0Qx054CQ (Day 44).

## 12. Account scaling is not an entry model (Day 43)

Day 43 describes Fede's personal staged plan for scaling funded accounts and trade replication, emphasizing gradual progression. This is an account/business workflow, not evidence of a market edge or current firm permission.

Source: https://www.youtube.com/watch?v=FjefT1Ab5l4 (Day 43).


## Breaker Block primary role cross-check ? 2026-12-04

The full 50/50 Bootcamp caption archive was searched again. The 15 Breaker keyword hits are confined to Days 31, 38 and 44. Timestamped primary evidence: Day 31 00:13:27-00:13:33 and 00:17:11-00:17:21 lists Breaker Block as a POI and places POIs on 4H/1H/Daily; Day 38 00:09:09-00:09:15 lists FVG/OB/Breaker as POI types and 00:12:53-00:13:00 illustrates a liquidity sweep followed by reaction to a POI; Day 44 00:26:10-00:26:18 shows a Breaker reaction in a separate EUR/USD Forex backtest.

This strengthens the primary-source evidence for the **role** of Breaker Block (a POI category) but does not define its lifecycle. No primary caption defines the qualifying OB break, body-close vs wick, zone boundary, opposite-side retest/acceptance, invalidation, mitigation or expiry. The Day 44 example is Forex and must not be promoted to a definitive NQ rule. No primary lesson defines the formation. Breaker detector remains disabled.
