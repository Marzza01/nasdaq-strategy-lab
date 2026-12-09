# Fede Esses - 2024 IFVG strategy primary-source review

Date: 2026-12-04

**Status: primary auto-caption reviewed; historical version only. Do not merge into the definitive 2026 model.**

## Source identity

- YouTube video: https://www.youtube.com/watch?v=rg6Pk9doyAU
- Title: La Mejor Estrategia Para Hacer Day Trading En 2024 - ICT x SMC
- Video ID: rg6Pk9doyAU
- Channel/uploader: Fede Esses
- Upload date: 2023-12-27
- Duration: 24:21
- Retrieved track: es-orig (Spanish original automatic captions)
- Caption coverage: 1,287 cue timestamps through 00:24:18.919
- Caption VTT SHA-256: 4c4e64d89a568092bc5f5085a4b2bb392666a063130b44b4618b16d0ad8e27ed
- This pass reviewed the auto-caption track, not the original audio or chart frames.
- Original chart frames were not reviewed in this pass.

## Timestamped historical rules

| Topic | What the 2024 video says | Time |
|---|---|---|
| Version boundary | Fede says this is the strategy he used during the final months of 2023 and intended to use through 2024. | 00:00 |
| Market/session | He says the method can be used on Forex and synthetic indices, while he personally trades Nasdaq-100 and S&P 500. Preferred New York window: 09:30-11:00 ET. | 00:00-01:20 |
| HTF context | Start with higher-timeframe structure and discount. A 4H/1H FVG or Order Block can be a POI. He mentions 65-78% retracement but says he does not use it much; he prefers 0-50% discount. | 01:15-02:20 |
| Daily Bias | "Previous Day Candle Close": for bullish context, the current daily candle closes above the previous daily candle; for bearish context, below it. This is not automatically a close above PDH / below PDL. | 02:20-03:00 |
| Liquidity | Take BSL or SSL in confluence with bias; references daily/weekly swing highs, equal highs/lows, and internal/external liquidity. | 03:00-04:20 |
| Reversal confirmation | After liquidity is taken, seek MSS / CHoCH. The IFVG requirement is a candle-body close through the relevant FVG; a wick alone is not enough. A new FVG forming in the reversal direction is preferred. | 04:15-06:40 |
| Entry variants | Conservative: wait for MSS after FVG inversion. Aggressive: enter after the FVG is closed through, before full MSS. Fede presents these as alternatives to test. | 06:30-08:00; 16:00-18:00 |
| Entry location | After MSS, seek a retracement to 50% of an FVG or Order Block in discount. He prefers a limit at 50%; another option is a lower-timeframe reaction (1m/3m/5m). | 07:20-08:20 |
| Trade management | Take partials at nearby liquidity, move stop to break-even at TP1, and target the next liquidity area. A 1:3 and +3% day are individual examples, not universal settings. | 12:00-15:00 |
| One-clear-FVG preference | In a later example he prefers one clear imbalance on the selected execution timeframe; 1m shows multiple imbalances while 3m provides a clearer single one. Example-specific, not a universal threshold. | 16:00-17:00 |

## Negative findings

The complete 1,284-cue caption track contains no explicit mention of Breaker Block, CISD, SMT divergence or Unicorn Model. This video therefore does not verify the Breaker or CISD definitions found in the third-party Scribd course-text mirror.

## Unresolved VPR label

The captions label an event as VPR at 12:00, 16:04, 16:41 and 18:18, and explicitly distinguish it from IFVG and MSS. The video does not expand the acronym or define its geometry. A cross-caption search of the recovered Fede VTT files found no other VPR/BPR/Balanced Price Range occurrence. The token may be an ASR error; do not silently reinterpret it as BPR or implement it without original audio/chart confirmation.

## Caption ambiguity

At approximately 20:07-21:00, the auto-caption appears to say a candle should close above the imbalance "or at least the wick" should close above. This conflicts with the clearer 06:13-06:23 statement that the candle body must close beyond the FVG and a wick is insufficient. Preserve the ambiguity until original audio/chart review.

## Version comparison and implementation decision

- 2024 video: previous-day candle-close bias, 09:30-11:00 ET, HTF discount/POI, liquidity sweep, IFVG body-close inversion, optional MSS confirmation, 50% FVG/OB entry and liquidity targets.
- 2025 Bootcamp: adds and formalizes additional historical topics, including SMT and CISD; keep version-specific evidence separate.
- Definitive 2026 video: has its own model/risk examples and remains the governing 2026 source. Do not backfill its gaps with 2024 settings.
- Scribd course-text mirror: shares the broad IFVG approach but adds Breaker/CISD lesson content absent from this public 2024 strategy video. The mirror remains third-party, unverified secondary evidence.

**Implementation decision:** historical reference only. Do not use this video to close 2026 manual adjudications, enable a Breaker detector, select a canonical CISD anchor or generate a trade signal. No signals, backtest trades or live orders were created.

## Superseding cross-caption inventory

27/27 caption tracks scanned: 30 matching cues, five tracks, nine VPR and one BPR rolling-caption groups; no searched expansion text. All five source reviews reconciled. B/V spelling variation can be systematic in Spanish ASR, so recurring VPR spelling is not proof of an independent concept, and adjacent BPR/VPR captions establish neither semantic distinction nor equivalence. Preserve literal labels; no detector or 2026 authorization. See reports/fede_vpr_bpr_caption_inventory_2026-12-08.json. Earlier source-scan absence and assertions of distinct concepts are superseded; no independent audio or chart confirmation.
