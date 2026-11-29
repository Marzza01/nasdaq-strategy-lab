# Fede rules source audit — 2026-11-28

## Primary source evidence
- Official channel: https://www.youtube.com/channel/UCHy4HPyx9VoLHNWGlCKj0Xw . The channel description says he developed a free training with 50 videos and identifies IFVG as the breakthrough in his trading.
- Official Bootcamp playlist: https://www.youtube.com/watch?v=CSPhJll-ovE&list=PL4hId-DTkHg50047_yeFJOvPK1rOCrSoR .
- Official video `SMT | Esses Bootcamp Día 26`: https://www.youtube.com/watch?v=l568b_-taTY , published 2025-03-14, 19:06.
- Official video `Inverse Fair Value Gap | Esses Bootcamp Día 28`: https://www.youtube.com/watch?v=NTnjdu_rwWI , published 2025-03-16, 15:54. Its caption transcript was obtained and rule extraction with timestamps is in `FEDE_IFVG_DAY28_EXTRACTION_2026-11-28.md`. The transcript is auto-generated and may contain errors.
- Official video `CISD | Esses Bootcamp Day 34`: https://www.youtube.com/watch?v=9p50OI_ZkOQ , published 2025-03-22, 20:08.
- Official video `My ULTIMATE trading strategy for 2026`: https://www.youtube.com/watch?v=IzV6U0RjU7k , published 2026-08-27, 22:26. This is a high-priority update to compare against the 2025 Bootcamp.
- Official secondary channel `Fede Esses Trades` includes live-trading material. Example loss recap: https://www.youtube.com/watch?v=isxYJ7e4XLc (2025-12-12; title claims -$12,109; creator-provided figure, not independently audited).
- Mítico Podcast #63, 2026-10-02: https://podcasts.apple.com/es/podcast/63-fede-esses-joven-millonario-argentino-revela-su/id1569002289?i=1000792673826 . Useful for routine, scaling and risk context; not a substitute for entry rules.

## Bootcamp map
The official site confirms 50 classes and five modules but gates the lesson portal behind registration. CourseHive describes itself as a curator of free YouTube courses (not an official school) and lists 50 lesson titles and durations. The map shows relevant lessons: Daily Bias (22), SMT (26), IFVG (28), Quarters Theory (30), internal/external structure (32), CISD (34), backtesting (36), when not to trade (37), lifelong strategy (38), futures backtesting (41), live winning execution (42), live losing execution + weekly recap (45), and top-down analysis (47). It does not provide full lesson transcripts.

## Day 28 extraction
The caption transcript for Day 28 states that IFVG requires a three-candle FVG and a subsequent body close through the gap; a wick-only touch/fill is not enough. Fede says he wants a single clear FVG on the path to the liquidity target, and changes timeframe if multiple gaps obstruct the path. He repeatedly says a prior liquidity sweep and multi-timeframe context are needed; the lesson itself is the IFVG concept, not the complete strategy. He describes stops around the IFVG-creating candle or relevant swing and targets around nearby liquidity, but does not specify a universal numeric stop/target. See `FEDE_IFVG_DAY28_EXTRACTION_2026-11-28.md` with timestamps.

## Secondary summaries
Scribd/Studocu documents uploaded by third parties describe a possible HTF bias → liquidity sweep → CISD 5M → pullback → IFVG 1M/3M → SL beyond sweep/structure → opposite liquidity target, with SMT as an optional confluence. These are not authenticated Fede transcripts and must not be treated as confirmed rules.

## Current proxy gap
Our current B proxy is materially simpler than the Day 28 explanation: it lacks the single-FVG-on-path rule, verified HTF bias, key liquidity levels, inducement, a validated CISD 5M, verified pullback sequencing, liquidity-based stop/target, verified session/news filters, and an authenticated SMT definition. Therefore the negative 132-session results apply only to the proxies, not the full Fede method.

## Decision
Do not optimize the existing proxy into profitability. Extract the original rules from primary videos first, record timestamps and examples, then implement a separate faithful candidate while preserving the current proxy as baseline. Keep a future chronological holdout untouched.


## Recuperacion de subtitulos del video definitivo 2026 - 2026-11-29

Se obtuvo la pista de subtitulos automaticos en espanol del video oficial https://www.youtube.com/watch?v=IzV6U0RjU7k: 721 segmentos, duracion 22:27.84, SHA-256 del payload ce6135c0d2de128162fd91728a05a168ea5a3cf9dcb8a801cc3dc0318029f3b7. Los subtitulos no se consideran transcripcion humana verificada. Por proteccion de la fuente, el transcript completo no se conserva; solo metadatos/hash y hallazgos timestamped en FEDE_PRIMARY_VIDEO_RULE_AUDIT_2026-11-29.md.

Nuevas precisiones: (1) una vez que se toma una variable y se obtiene TP o SL, se cierra esa sesion y no se busca otro modelo; (2) el ejemplo de continuacion usa POI FVG de 5m e IFVG de entrada de 1m; (3) break-even se mueve a una zona protectora despues de un primer swing intermedio no objetivo, pero el trigger no es universal; (4) la alineacion con tendencia se recomienda para modelos 1 y 2, mientras que la direccion del modelo 3 no queda resuelta por la transcripcion. El motor mantiene modelo 3 en revision manual y bloqueado para backtest.
