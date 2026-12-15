# Section 584 — IFVG: contraste de audio de octubre 2026

Fecha: 2026-12-14. Fede exclusivamente. Alcance: confirmar contenido de dos explicaciones posteriores a agosto mediante una segunda ASR. No especificación ejecutable.

## Evidencia nueva recuperada
Dos fragmentos originales de 30 segundos, audio m4a obtenido de URL pública, transcrito localmente con whisper.cpp b5907 CPU, modelo multilingüe base SHA1 465707469ff3a37a2b9b8d8f89f2f99de7299dac verificado, español sin prompt ni glosario, WAV mono 16 kHz, cuatro threads. Descarga, ASR y copia de ambos archivos verificadas: 2/2, exit 0, 37.24s. No escucha humana. Tiempos de fuente aproximados según recorte; no tiempo de decisión en mercado.

| Video | Fecha publicada (Section409) | Intervalo solicitado | SHA256 audio | SHA256 SRT |
|---|---|---|---|---|
| rah441q2CXU | 2026-10-16 | 525–555 s | 3a17b4d63577584caf5d35c17d5d5888812ccdd897169b3aba735d06d8c115f4 | 910d0580cdad26958d0e65197099047d7165e119855bdc862e48cf8506b173af |
| f95Gt3-iIvo | 2026-10-28 | 965–995 s | 43059e9598f132938fee76396af19fea6e2459f8a93b6296a2f9f7a4d8c25b91 | 2937d0aa0f100f6fb765f9877a8c57b94fcdc141455c3bdff1044d39d3556198 |

Copias locales: reports/_source_video_temp/<ID>_<inicio>_<fin>_section584.m4a y reports/_source_caption_temp/<ID>_<inicio>_<fin>_section584_whisper_base.es.srt. No publicación de media.

## Adjudicación
- 16-oct, 8.58–13.76s relativos (~08:53.58–08:58.76 de fuente): segunda ASR reproduce de manera clara la definición de invalidación de FVG por cierre de vela contraria. A 17.90–27.92s enfatiza criterio único y continuación de tendencia. Coincide con el contenido de captions auditado en Section409 (commit a790c5e21a8c12cb5540387881223e0ee68c4bc9). Estado: formulación de cierre respaldada por dos ASR sobre una misma fuente. No determina borde lejano, igualdad, color exacto de vela ni aplicabilidad universal a agosto.
- 28-oct, 4.42–8.16s relativos (~16:09–16:13): IFVG en 15s y nueva toma de mínimo, según contexto (acrónimo deformado en ASR). 8.16–16.08s: entrada anticipada y explicación de cierre por encima del 50%, descrita como expectativa probable, no garantía. Coincide con captions Section409 y con el ejemplo visual ya documentado allí (51/68 ticks de penetración estimada, 17 ticks antes del borde; no medición nueva ni OHLC autenticado). Estado: evidencia de variante anticipada alcista posterior, no invalidación estricta completa ni regla universal de 50%. Objeto exacto del 50%, igualdad y simetría bajista pendientes. No inferir política de adición de contratos a partir de la mención posterior de cantidad.
- Diferencia entre formulación general de cierre y alternativa anticipada: documentar por fecha de publicación/contexto; no declarar sustitución, contradicción necesaria ni cronología de adopción. Son dos explicaciones, no dos observaciones de fills verificados.

## Impacto en B-2026
Reabierto reports/fede_2026_ifvg_discrimination_packet_2026-12-10.json. En agosto M1 presenta un candidato distinguible por 120s entre mecha y cierre y otro sin diferencia; M2 uno por 60s; M3 no tiene comparadores originales de 30s. Los tres siguen sin identidad del gap fuente autenticada y sin aceptación/rechazo causal certificado. Estos audios de octubre no completan esos campos, ni prueban equivalencia de perfiles. No se modifica IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 ni el selector de estrategia. Tampoco se amplían comparadores ya existentes de 15/30/60s. Próximo insumo discriminante: evidencia de aceptación de una señal en el intervalo mecha/cierre con feed y zona identificados; datos nativos M3 del 20-ago; alcance explícito de la entrada anticipada. Evitar repetir los mismos clips sin información nueva.

27 checks técnicos cerrados, tres bloqueos formales abiertos. No código, tests nuevos, backtest, orden, compra de datos, instalaciones o minutos de Descript. Desktop Commander exclusivamente recuperación y transcripción local dirigida. Fabio/Hybrid pausados, main/project-main intactos.
