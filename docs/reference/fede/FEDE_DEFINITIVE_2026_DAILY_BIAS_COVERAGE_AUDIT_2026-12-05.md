# Fede definitive 2026 — Daily Bias source-coverage audit

Date: 2026-12-05
Task: F01 — Daily Bias / higher-timeframe direction

## Source scope and quality

- Primary source: Fede Esses, "Estrategia definitiva 2026", video ID IzV6U0RjU7k, published 2026-08-27, duration 1,345.94 seconds.
- Audio: original M4A; Descript project 7ed08016-2e15-4725-b320-2f77bd61776f, Spanish automatic ASR transcript in FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md.
- Video: 2160p/4K VP9 primary visual review.
- Captions: Spanish YouTube automatic caption track, 1,426 non-empty cue blocks. The optional raw-caption test uses the local archive at reports/_source_caption_temp/IzV6U0RjU7k.es.vtt and verifies its SHA-256; the committed Descript transcript check still runs without that cache.
- Descript and YouTube captions are two automatic renderings of the same source audio, not independent methodology sources. They are not human-verbatim transcripts.

## Coverage search

A text search was performed across the full Descript transcript and the retained Spanish caption track.

| Search term | Descript transcript | Spanish caption track |
|---|---:|---:|
| "Daily Bias" | 0 | 0 |
| "daily" | 0 | 0 |
| "bias" | 0 | 0 |
| "diario" / "diaria" | 0 | 0 |
| "1D" | 0 | 0 |
| "4H" / "4h" literal | 1 | 0 |
| "1H" / "1h" literal | 0 | 0 |
| "15m" literal | 0 | 0 |
| "una hora" | 2 | 0 |
| "cuatro horas" | 4 | 0 |
| "quince minutos" | 2 | 0 |
| "temporalidades grandes" | 1 | 3 |
| "tendencia" | 4 | 12 |

The caption track often spells timeframe quantities in Spanish words, so literal "4H", "1H" or "15m" searches are not reliable by themselves. The Descript transcript provides the full Spanish sentence with a timestamp.

The video does use the word "día" in ordinary phrases such as "24 horas al día" (07:06–07:24) and "el día de ayer" (16:43–17:00). Those are not references to a Daily chart, Daily Bias or a 1D directional formula.

## Explicit higher-timeframe statement

At **13:28**, Fede says:

"el análisis que nosotros hacemos comienza por las temporalidades grandes y va [...] reduciéndose a las temporalidades más chicas."

At **13:53**, he says:

"Si nosotros estamos tomando el trade en un minuto, también tenemos que entender qué es lo que quiere hacer o cuál es la tendencia de una hora, de cuatro horas, de quince minutos, y poder sumarnos a ella."

This directly supports reading higher timeframes before lower-timeframe execution and explicitly names 1H, 4H and 15m as the trend context for a 1m trade. It does not rank 1H above 4H or 4H above 1H, and it does not mention Daily/1D.

At **10:00–10:02**, the spoken three-step setup is liquidity take, IFVG and a clear objective. At **14:32–14:48**, he explains the FVG/IFVG sequence. Neither passage adds a Daily Bias formula.

## Version comparison

- Historical Bootcamp Day22 (2025) discusses Daily and Weekly and gives spoken guidance to operate from Daily/4H when they differ; the screen-shared notes contain a conflicting Weekly-dominance statement.
- Historical Bootcamp Day37 (2025) names Daily Bias as one of five evaluation points and groups high timeframes as Daily/4H/1H.
- The definitive 2026 video instead explicitly names 1H/4H/15m for trend context and does not provide a spoken Daily Bias rule, Daily/1D formula, PDCC classifier or mandatory PDH/PDL filter.

## F01 conclusion

The reviewed definitive-2026 spoken source does **not establish a separate Daily Bias formula or a mandatory Daily/1D filter**. It explicitly supports 1H/4H/15m trend context before 1m execution. This is a source-coverage conclusion, not proof that Fede abandoned Daily Bias in every 2026 lesson or in every visual chart example.

Keep the 2025 Daily Bias material versioned as historical evidence. Keep the definitive-2026 1H/4H/15m gate manual. Do not import Daily Bias, PDH/PDL or PDCC as mandatory 2026 requirements without another definitive-2026 source.

No Daily Bias classifier, OHLC swing selector, trade signal, backtest trade or live order was enabled.
