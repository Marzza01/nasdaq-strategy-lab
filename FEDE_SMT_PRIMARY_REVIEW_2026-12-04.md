# Fede Esses - SMT primary-source review

Date: 2026-12-04

**Status: primary historical definition recovered; use as confluence, not a standalone entry. Exact swing matching and quantitative thresholds remain open.**

## Primary sources

### 1. 99% of Traders Don't Know This - SMT

- Video: https://www.youtube.com/watch?v=4_45yosNbh0
- Video ID: 4_45yosNbh0
- Uploader: Fede Esses
- Upload date: 2024-02-03
- Duration: 06:12
- Caption track: es-orig (Spanish original automatic captions)
- Caption cues: 333, through 00:06:10.560
- VTT SHA-256: 883b1afd3340a36ffb1d63c807f45f660ef3c1ffda8fff11f76710248ce3bded

### 2. ICT Unicorn Model x IFVG En Espanol

- Video: https://www.youtube.com/watch?v=o--7Hb4dloA
- Video ID: o--7Hb4dloA
- Upload date: 2024-06-09
- Duration: 07:40
- Caption track: es-orig, 500 cues
- VTT SHA-256: 1768db1e3ce87d873761c58fdbc967954836ec697a2ce3a11926879683576e8c

### 3. This is the mistake made by the vast majority of ICT traders

- Video: https://www.youtube.com/watch?v=auWJG31y8dg
- Video ID: auWJG31y8dg
- Upload date: 2025-11-13
- Duration: 28:42
- Caption track: es-orig, 1,467 cues through 00:28:40.480
- VTT SHA-256: 0a2ca2a576166ec420cabfd60791e244aa0fd4b25b57d87f05bac4de8c2fb2b4

All three are primary Fede videos, but the evidence here is based on automatic captions; only the Unicorn video's selected chart frames were visually reviewed.

## Confirmed SMT concept

The 2024 SMT explainer describes SMT as divergence between correlated instruments:

- Examples of correlated instruments: Nasdaq-100 and S&P 500; EUR/USD and GBP/USD.
- A bullish/bearish SMT occurs when one instrument takes a relevant swing high/low or liquidity level while the correlated instrument fails to take its corresponding level.
- Example: NQ takes a low while ES does not. That difference is the divergence; it is not necessary for both instruments to sweep their lows.
- The divergence can be used as confluence for an IFVG / liquidity-based entry. It is not described as a standalone entry trigger.
- For Forex, he also references the inverse relationship between DXY and EUR/USD.

This corrects a common implementation mistake: requiring both NQ and ES to sweep corresponding liquidity would remove the very divergence that SMT is intended to detect.

## Historical management observation

In the 2024 Unicorn video, Fede says he closed a trade early because of strong SMT with the S&P 500; he says strong SMT often means price may not reach the target or may take longer (00:01:31-00:01:40; 00:05:40-00:05:50).

The 2025 ICT-mistake video shows further examples of SMT with the S&P 500 and discusses using it when bearish strength appears (00:19:52-00:20:22; 00:24:23-00:25:50). This is corroborating practical usage, not a quantified rule.

## What remains undefined

The sources do not establish:

- A deterministic method for choosing the corresponding swing highs/lows across instruments.
- Required timeframe matching or tolerance for non-identical swing timestamps.
- A numeric SMT strength threshold.
- A minimum distance/size of divergence.
- Whether the comparison must use ES, SPX, NQ, DXY or a specific instrument pair for each strategy version.
- An objective early-exit threshold; the strong-SMT exit remains discretionary.
- Whether the historical 2024/2025 rules are unchanged in the definitive 2026 model.

## Implementation decision

Implement only the source-supported concept as a candidate confluence: compare correlated instruments' corresponding swing/liquidity levels and preserve the one-sweeps / other-does-not condition. Do not require both instruments to sweep. Keep swing matching, timeframe synchronization, tolerance and early-exit thresholds manual/unresolved until primary 2026 confirmation.

No trade signals, backtest trades or live orders were created.


## Primary-source expiry condition - Day 26

Day 26 (video l568b_-taTY) explicitly says SMT is not respected forever. At **00:17:15.470-00:18:04.110**, Fede says to keep the SMT relevant until the movement/objective being sought is reached; after that, the former SMT becomes liquidity that may be taken later. He also advises seeking SMT in favor of higher-timeframe direction and using lower timeframes for execution.

This confirms the **SMT confluence's** historical expiry condition. It does not define expiry of a Protected High/Low swing, nor does it supply an objective-selection algorithm or quantitative SMT threshold. The objective for each of the six reviewed events remains a manual chart decision.
