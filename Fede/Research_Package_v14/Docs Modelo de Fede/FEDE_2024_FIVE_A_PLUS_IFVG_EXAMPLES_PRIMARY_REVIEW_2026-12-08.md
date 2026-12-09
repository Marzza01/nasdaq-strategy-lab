# Fede Esses ? 5 Examples of My Strategy: INVERSE FVG A+: primary-source review

Date: 2026-12-08

**Status: ASR_CONTENT_REVIEWED; historical example set. Review is based on Spanish original automatic captions. No independent human audio transcription or full chart-frame adjudication was performed. Two caption segments appear inconsistent about wick-vs-close invalidation and require audio/frame review before any rule is promoted.**

## Source identity

- Title: 5 Examples of My Strategy - INVERSE FVG A+
- Video ID: 8S2r0eqPt4g
- URL: https://www.youtube.com/watch?v=8S2r0eqPt4g
- Playlist position: 5/27
- Published date: not included in the recovered playlist manifest
- Duration: 19:30
- Track: Spanish original automatic captions (es-orig)
- Caption cues: 1,057
- VTT size: 188,396 bytes
- VTT SHA-256: f3372dc6eeab011696a4ddbb53e3b55033bc22867dc7e5a344c6457f8b906aaf

The video contains five chart examples, including an example on gold. The speaker's claim that the approach can be used on other pairs is a source claim, not independent cross-market validation.

## Findings across the examples

| Topic | What the source describes | Time |
|---|---|---|
| Daily bias and context | The examples begin with daily bias and prior-day / swing highs and lows; lower timeframes are used to refine the POI and execution. | 00:01:21?00:02:30 |
| A prior FVG can disqualify a new IFVG | In one example, price invalidates one FVG but another FVG remains below it. Fede says this does not yet produce the desired IFVG; he waits for a liquidity take and a cleaner route. | 00:02:32?00:02:50 |
| Liquidity target selection | The example marks nearby unliquidated lows on the 5m chart as potential sell-side liquidity objectives. The transcript's phrase about a 5m minimum is not precise enough to turn into a universal timeframe rule. | 00:02:47?00:03:07 |
| Order Block context | The last opposing candle before the move is identified as a possible Order Block confluence, in addition to the liquidity level. | 00:03:09?00:03:18 |
| Single-gap requirement | After the sweep, the example finds the same imbalance on 5m, 3m and 1m, with only one relevant FVG rather than two consecutive competing gaps. | 00:03:33?00:04:00 |
| Same-timeframe confirmation | The selected FVG and its confirming candle close must use the same timeframe. Fede says not to select a 3m FVG and then accept a 1m close as its confirmation. | 00:04:08?00:04:23 |
| Stop, targets and partials | The example places the stop below the last low, uses staged targets and describes moving the stop to break-even after TP1. The final target is a prior-day high. | 00:04:23?00:04:56 |
| Entry on candle close | A second example shows entry at the close of the confirming candle; the caption cites an approximately 2.46R example toward the prior-day high. | 00:05:18?00:05:26 |
| Daily bias and structure | A later example checks whether the prior-day high has been closed above, then reviews 4H/1H structure and whether an FVG is respected or invalidated. | 00:10:03?00:10:38 |
| BPR terminology | The captions say a wick passes through an imbalance and then transcribe a BPR in that area. This is not enough to define BPR or equate it with IFVG. | 00:10:38?00:10:56 |
| Equal highs and liquidity | The speaker identifies equal highs, waits for them to be taken, and then seeks an IFVG; entering the BPR area is described as additional context, not a replacement for the IFVG. | 00:11:09?00:11:40 |
| Competing gaps on 5m | When two FVGs appear on 5m, he prefers to wait for a clearer 15m displacement rather than forcing the 5m signal. | 00:11:40?00:11:58 |
| Swing-trader variant | A 30m candle-close confirmation and holding toward prior-day lows is described as a possible swing-trading alternative; the speaker says his own approach is day trading. | 00:15:47?00:16:21 |
| Core strategy restatement | He restates the core sequence: liquidity is taken, an FVG/imbalance is left, and price violates that imbalance to create the inverse FVG. It can appear on 1m, 3m or 5m, but two competing gaps disqualify the example. | 00:16:36?00:17:10 |

## Important caption-level ambiguity: wick vs candle close

This source must not be used to close the historical wick-vs-close question without checking the original audio and chart:

- At 00:04:00?00:04:15, the captions describe the candle closing above the FVG and require the close to match the timeframe of the selected FVG.
- At 00:07:44?00:07:49, the captions appear to say that a wick invalidated an FVG.
- At 00:10:38?00:10:56, the captions again describe a wick passing through an FVG and a BPR appearing in that area.

These may refer to different concepts or examples, or may be ASR errors. The video does not provide enough caption-only evidence to reconcile them. Preserve the contradiction as unresolved; do not silently rewrite the wick references as candle closes.

## Historical interpretation

1. The video reinforces the liquidity-sweep + IFVG + single-clear-FVG path model.
2. It adds a precise timeframe-consistency constraint: the confirming candle close must be evaluated on the same timeframe as the FVG selected for the setup.
3. The last opposing candle / Order Block and a nearby unliquidated swing may provide confluence, but the source does not make every such confluence mandatory.
4. It describes staged targets and moving the stop to break-even after TP1 in one example; this is one management variant, not a universal contract.
5. MSS appears in some examples as additional context, but the speaker also presents entries without waiting for a later MSS. It is not established as a mandatory gate across all examples.
6. BPR is mentioned separately from IFVG. The captions do not establish a precise BPR definition or justify merging BPR, VPR and IFVG.
7. The apparent wick-vs-close inconsistency requires manual source adjudication.
8. A 30m swing-trade alternative is described, but the speaker distinguishes it from his own day-trading approach.

## Version boundary and implementation decision

- Preserve this as a historical source review, not a definitive 2026 specification.
- Keep the same-timeframe confirmation observation as a historical candidate rule pending corroboration from the relevant 2026 primary source.
- Keep the wick-vs-close ambiguity unresolved; do not promote a wick rule or close rule from this video alone.
- Do not merge BPR/VPR terminology with IFVG.
- Do not change the 2026 backtest gate or production code.
- No signals, backtest trades, live orders or production-code changes were created.

## Literal BPR/VPR spelling correction

27/27 caption tracks scanned: 30 matching cues, five tracks, nine VPR and one BPR rolling-caption groups; no searched expansion text. All five source reviews reconciled. B/V spelling variation can be systematic in Spanish ASR, so recurring VPR spelling is not proof of an independent concept, and adjacent BPR/VPR captions establish neither semantic distinction nor equivalence. Preserve literal labels; no detector or 2026 authorization. See reports/fede_vpr_bpr_caption_inventory_2026-12-08.json. Earlier source-scan absence and assertions of distinct concepts are superseded; no independent audio or chart confirmation.
