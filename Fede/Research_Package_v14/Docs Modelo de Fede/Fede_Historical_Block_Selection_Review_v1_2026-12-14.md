# OB / Breaker / Reject Block — selección histórica y ciclo geométrico (Section 554)

Fecha: 2026-12-14. Alcance HISTORICAL_ONLY. Código 8827ae3f336496f5d140ad972eac00150d63af7d.
Base: Fede_Day18_Order_Block_Source_Review_v1_2026-12-07.md, FEDE_ORDER_BLOCK_PRIMARY_REVIEW_2026-12-04.md, FEDE_UNICORN_BREAKER_PRIMARY_REVIEW_2026-12-04.md y FEDE_2022_ICT_MODEL_MODIFICATION_REJECT_BLOCK_PRIMARY_REVIEW_2026-12-08.md. No se altera ninguno.

## Evidencia original reabierta

| Fuente | Segmentos | SHA256 VTT |
|---|---:|---|
| Day18 cxOu2bcgDjo | 2100 | 28231b6a342005fb89ee3848461927df1516cb32f02643138566d49113db97c5 |
| Unicorn o--7Hb4dloA, 2024-06-09 | 500 | 1768db1e3ce87d873761c58fdbc967954836ec697a2ce3a11926879683576e8c |
| ICT 2022 modification Fn3ag4ZCtv8, fecha de publicación no disponible | 1361 | bde008dc3533c2265f5d9596eae67158dfdc7cf534dddd61aa56a41825bdeaba |

Day18 TXT SHA256 4e4b37ef142d777b3906c6f6b6fd48bd2f6b21e62b8b31d229d8cdecd4ee6fe6. Day18 VTT/TXT comprobados contra ZIP Bootcamp e índice; los otros dos VTT originales se recuperaron de Fede/Source_Library/IFVG_Playlist_2024 y sus bytes se comprobaron en la prueba. Las pistas son captions automáticos. No se reabrieron los frames ni se resolvió atribución de hablante.

| Tramo | Observación respaldada | Límite |
|---|---|---|
| Day18 02:57–03:10; 13:05–13:45; 20:36–21:20 | Cuerpo, cuerpo/mecha, última vela o serie; ejemplo de refinamiento 4H–1H–30m y preferencia narrada por cuerpo. | No hay un límite universal ni selector automático. |
| Day18 05:40–07:10 | Checklist de estrategia previa: FVG, BOS/MSS, toma de liquidez previa a creación y/o contacto, no mitigado. | No resolver orden exacto ni identificación de MSS, inducement o FVG asociado. |
| Day18 13:05–13:25; 21:34–22:23 | Ejemplo de doble uso y refinamiento; OB como confluencia, no obligación. | No equiparar primer toque con mitigación ni convertir todo contacto posterior en invalidez. |
| Unicorn 05:19–05:38 | Breaker asociado al punto/área de estructura rota, rechazo contextual. | No identifica un OB fallido como condición universal, ni vela, límites, retorno/expiry exactos. |
| ICT 2022 modification 19:49–20:06 | Reject Block como descripción de OB enfocada en mecha/rechazo. | No detector autónomo ni equivalencia con Breaker/VPR/BPR. |

## Implementación

fede_historical_block_review.py reutiliza inventory, block y scan_reference sin modificar los originales. Solicitud: bars (OHLC exacto por minuto, prefijo contiguo de hasta 1500), cut, timeframe, width, selection (pivot_id, zone_id, selected_at, evidence_ref, liquidity_id/fvg_id opcionales expresados como null cuando faltan, reject_wick upper/lower/null). Las referencias se eligen explícitamente; deben existir en el inventario a selected_at. Se reproduce la misma variante al corte final. last_full, last_body y series_full permanecen alternativas, no selección de fuente. Los relojes son cierre nominal de barra, no recepción autenticada. El hash liga selección y prefijos, no autentica datos del proveedor.

Se separan contacto de rango OHLC, umbral alcanzado aun por salto, penetración estricta, cierre de minuto, cierre de timeframe nativo y contacto posterior al cierre nativo (no en la misma barra). Se cuentan tramos consecutivos de contacto separados por una barra sin contacto, no eventos de mitigación. No se certifica fill, uso, retest de lado opuesto, invalidación de fuente ni caducidad. Comparación de Breaker únicamente diagnóstica; no convierte el OB en Breaker. Mecha elegida del último candle contrario es comparación de geometría, no selección certificada de Reject Block. Se rechaza mecha de longitud cero.

Opcionalmente se liga un pivot opuesto y un FVG de la misma dirección disponibles al corte seleccionado. La penetración del pivot se compara con comienzo de la última vela, disponibilidad del bloque y primer contacto; una coincidencia nominal de minuto no resuelve orden intrabar. El FVG distingue solapamiento positivo, mero límite común y disjunción. No se declara calidad, inducement ni MSS confirmado. No se establece regla adicional 2026.

Uso: `python fede_historical_block_review.py request.json --output review.json`. Exportación exclusiva JSON.

## Validación y pendientes

14/14 pruebas focalizadas en Windows (7 nuevas y 7 anteriores de geometría de bloques), incluyen archivo original, corte previo, selección de las tres variantes, múltiples tramos de contacto, salto, cierre/retorno, mecha explícita, vínculo liquidez/FVG con referencia futura rechazada y exportación. El fixture es sintético; no reproducción del caso visual fuente. Regresión acumulada registrada en Issue #1. No se modifica informe histórico ni se certifica mercado original. Mantener como PARTIAL la categoría 09 hasta contar con selección, mitigación, refinamiento y semántica Breaker/Reject adjudicadas.
