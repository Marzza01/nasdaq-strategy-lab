# Fede B-2026 - objetivos disponibles al IFVG (2026-12-03)

## VERIFIED

The six unique cases have a separate decision-only review gallery at reports/fede_b2026_decision_target_review/index.html. Each card combines the existing causal chart, reference-level history, all candidate target levels from 2x2 and 1x1 pivot research, and the original versus nearest-target FVG path counts at the IFVG timeframe. The alternative September 25 15m card is on a separate linked page, not embedded in the primary card. The evidence JSON includes both variants and must not be used as a blind primary review interface.

All 14 candidate lists were reconstructed exactly from the local MNQ series with the data physically truncated before IFVG availability. Session completeness, decision price, context availability, and chart/history identity were checked. The prior full-session target engine had required post-event bars even when only pre-event target candidates were needed; a decision_only option now permits that use while preserving the original research default. Explicit pivot width avoids mutating module globals in the review generator. No historical report was overwritten.

| Date | IFVG TF | Original | Nearest 2x2 | Nearest 1x1 | FVG geometric original / 2x2 / 1x1 |
|---|---:|---:|---:|---:|---|
| June 3 | 1 | 30317.75 | 30495.50 | 30495.50 | 3 / 3 / 3 |
| July 31 | 5 | 28410.00 | 28392.00 | 28274.00 | 7 / 6 / 0 |
| August 7 | 5 | 29241.00 | 29596.00 | 29644.25 | 33 / 7 / 3 |
| September 25 | 5 | 30370.75 | 30767.25 | 30767.25 | 18 / 9 / 9 |
| September 25 | 15 | 30370.75 | 30695.50 | 30695.50 | 1 / 1 / 1 |
| October 7 | 1 | 30356.50 | 31200.75 | 31219.00 | 23 / 21 / 20 |
| October 14 | 1 | 30905.50 | 30615.00 | 30615.00 | 181 / 0 / 0 |

## PROVISIONAL

Nearest does not mean relevant external liquidity. The existing 1x1 and 2x2 parameters and mitigation definitions remain research proxies. Prior-week targets are screened for touches in the current session, not certified untouched throughout the week. Candidate source timestamps for pivots denote candle starts, not confirmation availability; all right-hand confirmation bars were closed before the decision. The original July 31 target had already been reached during the session. The new cards identify this instead of silently replacing it.

The path counts vary sharply with the target; choosing an objective because it yields one gap would be circular. Visual relevance, POI, model sequence and source fidelity remain unadjudicated. The generated gallery references local SVGs; its structure and link integrity are tested, not a claim of direct visual inspection of the original strategy videos.

## PENDING

All six cases require adjudication, and all 35 manual decision fields per case remain outside this diagnostic. Zero signals, execution specs, backtest trades or P&L are generated. No broker or live trading. Fabio and Mixta unchanged.

Reproduce with .venv/Scripts/python.exe fede_b2026_decision_target_review.py. Open ABRIR_OBJETIVOS_FEDE.cmd for the primary review page.
