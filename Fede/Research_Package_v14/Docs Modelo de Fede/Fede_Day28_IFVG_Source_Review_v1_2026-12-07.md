# Fede Bootcamp ? Day 28: Inverse Fair Value Gap ? revisi?n de captions y comparaci?n con 2026

- T?tulo: Inverse Fair Value Gap
- YouTube ID: NTnjdu_rwWI
- URL: https://www.youtube.com/watch?v=NTnjdu_rwWI
- Duraci?n: 15:55.32; 906 segmentos.
- Caption type: YouTube auto-caption, espa?ol.
- Fuente: lecci?n oficial de Fede Esses, Bootcamp 2025.
- Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; HUMAN_AUDIO_AND_VISUAL_VERIFICATION_PENDING.

## 1. Definici?n hist?rica del IFVG

En 01:40?02:10 describe IFVG como un FVG que queda invalidado cuando el precio atraviesa la zona. En 02:24?02:49 explica el patr?n de tres velas del FVG y dice expl?citamente que la invalidaci?n requiere que el cuerpo de una vela cierre por encima o por debajo del FVG. En 11:18?12:13 vuelve a distinguir entre FVG respetado e invalidado y muestra un cuerpo desplaz?ndose m?s all? de la zona.

La regla hist?rica ense?ada por captions es, por tanto, body-close beyond the FVG, no una simple penetraci?n por mecha. No obstante, los captions son autom?ticos y no se han cotejado palabra por palabra contra audio/video.

## 2. Llenado/respetado frente a invalidaci?n

En 13:09?13:24 aclara que alcanzar o rellenar una zona no significa autom?ticamente invalidarla: mientras la mecha respete el l?mite, el FVG puede seguir consider?ndose respetado. El ejemplo termina con una frase ambigua (?no importa si cerr? un poco por debajo?), cuyo significado depende del gr?fico y del l?mite exacto que se est? se?alando. Esta ambig?edad no borra los pasajes expl?citos de 02:44?02:49 y 12:03?12:10, pero s? exige revisi?n visual/audio antes de automatizar cada caso.

## 3. Requisito de liquidez y FVG ?nico en el camino

En 04:10?04:16 indica que la lectura no es tan simple y que debe haber una toma de liquidez antes, junto con confluencias y temporalidades. En 07:19?07:50, 09:24?09:37 y 14:41?15:09 a?ade un filtro importante: debe existir un ?nico FVG claro en el camino hacia la liquidez objetivo. Cuando hay dos FVG invalidados/juntos en el recorrido, dice que no habr?a un IFVG v?lido en esa selecci?n. Recomienda cambiar de temporalidad (5m, 3m, 2m o 1m en sus ejemplos) para encontrar claridad; si no aparece un escenario claro, no forzarlo.

La definici?n exacta de ??nico FVG en el camino? requiere gr?ficos y reglas de solapamiento/selecci?n de swing; no es todav?a un algoritmo reproducible.

## 4. Modelo de entrada mostrado

En 05:28?05:45 contrasta el modelo anterior de ruptura de estructura y retroceso al FVG con la alternativa basada en IFVG. En 08:15?08:55 y 14:17?14:24 muestra combinar toma de liquidez con IFVG y tomar la entrada directamente en el IFVG, en vez de esperar necesariamente BOS y retesteo. En 08:35?08:55 el ejemplo muestra el cuerpo cerrando m?s all? del FVG y una entrada al cierre/tras la invalidaci?n.

Esto es un modelo hist?rico explicado en la clase; no debe confundirse con el contrato definitivo 2026 ni asumirse que no existen excepciones.

## 5. Stop y objetivo de los ejemplos

En 06:56?07:02 y 07:51?08:03 contempla ubicar el stop m?s all? del ?ltimo high/low relevante o de la vela que crea el IFVG. En 08:43?08:55 muestra un ejemplo con stop debajo de la vela que crea el IFVG y objetivo en el m?ximo cercano. En 10:02?11:04 habla de buscar el m?ximo/m?nimo m?s pr?ximo y zonas de liquidez.

Son alternativas ilustrativas. No hay una regla universal de SL/TP, buffer, tama?o de riesgo ni selecci?n de objetivo completamente especificada en esta lecci?n.

## 6. Contexto y temporalidades

En 04:50?05:17 dice que el mercado es fractal y que el concepto puede observarse en distintas temporalidades. En 07:40?08:03 recomienda escalar temporalidades para elegir el marco con mayor claridad. En 10:17?10:35 advierte que un IFVG aislado y contra la tendencia mayor puede terminar en stop; requiere contexto. En 13:45?14:24 dice que el IFVG debe ser claro, no forzado, y acompa?arse de otros conceptos como toma de liquidez.

## 7. Reglas hist?ricas registrables

- IFVG = FVG invalidado; la clase hist?rica ense?a invalidaci?n por cierre del cuerpo m?s all? de la zona.
- Rellenar/tocar el FVG no equivale autom?ticamente a invalidarlo; la mecha puede penetrar o volver a la zona y el FVG seguir respetado.
- La toma de liquidez previa es parte del contexto descrito.
- Se busca un ?nico FVG claro en el camino hacia la liquidez objetivo; m?ltiples FVGs en el camino pueden invalidar la selecci?n.
- Se escala de temporalidad para encontrar la lectura m?s clara, sin forzar el patr?n.
- Se combina con contexto HTF y otros POI/confluencias.
- El ejemplo permite entrar directamente tras la invalidaci?n IFVG, sin esperar necesariamente el modelo anterior de BOS + retesteo.
- SL/TP se ilustran con extremos de vela/swing y liquidez cercana, pero no se define una regla ?nica.

## 8. Comparaci?n con la fuente definitiva 2026

La composici?n definitive_2026_strategy.f140.m4a revisada en la adjudicaci?n primaria 2026 es audio-only, sin video ni gr?ficos. En 14:50?15:00 define IFVG como un FVG que el mercado invalida y que se utiliza como entrada, pero no dice si el umbral debe ser cuerpo o mecha. En 19:40?19:50 aparece un ejemplo de entrada al cierre de una vela; no establece que el cuerpo deba cerrar m?s all? del borde del FVG en todos los casos.

Por tanto:
- Day 28/2025: ASR respalda body-close beyond FVG, con una frase posterior que requiere adjudicaci?n visual/audio.
- Fuente definitiva 2026: confirma el concepto general de FVG invalidado, pero no resuelve body vs wick.
- Las reglas de un ?nico FVG en el camino, sweep previo, entrada directa, stops y objetivos de Day 28 no se promueven autom?ticamente a la metodolog?a 2026.

Decisi?n: IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 = False; IFVG_RULE_STATUS_FOR_DEFINITIVE_2026 = unresolved_body_vs_wick. El gate de backtest B-2026 permanece cerrado. No se cambia c?digo ni se ejecuta backtest.

## 9. Pendientes

- Revisar audio original y gr?fico en los pasajes 02:44?02:49, 12:03?12:13 y 13:09?13:24.
- Adjudicar visualmente la frontera del FVG y confirmar qu? significa el ejemplo ambiguo de 13:19.
- Definir objetivamente ?un ?nico FVG en el camino? y el swing/objetivo de liquidez.
- Contrastar el requisito de sweep previo y la entrada directa con la fuente definitiva 2026.
- Mantener separado el stop/target hist?rico de las reglas de riesgo/ejecuci?n 2026.

## Estado
- YouTube caption availability: VERIFIED in 50/50 corpus.
- ASR content review: COMPLETE for this focused lesson.
- Historical body-close rule: ASR_SUPPORTED; HUMAN_VERIFICATION_PENDING.
- Single-FVG-path / liquidity-first: ASR_SUPPORTED; VISUAL_ADJUDICATION_PENDING.
- Definitive 2026 body-vs-wick: UNRESOLVED.
- B-2026 backtest gate: CLOSED.
