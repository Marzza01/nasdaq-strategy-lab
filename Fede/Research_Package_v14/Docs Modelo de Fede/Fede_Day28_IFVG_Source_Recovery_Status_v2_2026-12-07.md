# Fede Day 28 — estado de recuperación de fuente IFVG

**Lección del catálogo:** Day 28 — Inverse Fair Value Gap.
**Fuente oficial identificada:** [Inverse Fair Value Gap | Esses Bootcamp Day 28](https://www.youtube.com/watch?v=NTnjdu_rwWI).
**Autor/canal:** Fede Esses. **Publicación:** 16 de marzo de 2025.
**ID oficial:** `NTnjdu_rwWI`.

## Estado de recuperación

- El video oficial y su identidad quedaron identificados en la búsqueda pública.
- Las búsquedas del Drive conectado de Descript por `Day 28`, `Inverse Fair Value Gap` y el tema IFVG no devolvieron un proyecto/audio de Day 28.
- La lectura de la página oficial no expuso una transcripción utilizable.
- Se localizó una nota de terceros de cinco páginas en Scribd, subida por un usuario distinto de Fede y con el título marcado como mejorado por IA. Contiene afirmaciones sobre un único FVG en el camino, cierre del cuerpo a través del FVG, cierre en la misma temporalidad elegida, SL tras la última vela/máximo/mínimo y objetivo en liquidez contraria. Se registra solo como `SECONDARY_REFERENCE_ONLY`; no confirma por sí misma la lección ni la versión exacta.

## Hallazgo previo que requiere re-verificación

Un checkpoint anterior del proyecto afirma que Day 28 documenta la invalidación de un FVG mediante **cierre corporal**, no por simple penetración de mecha. Ese criterio se utilizó como detector histórico en la comparación de 11 variantes B-2026, y 7/11 presentaron una penetración por mecha anterior al cierre corporal; la mayor diferencia reportada fue 95 minutos.

Sin embargo, el audio/transcripción primaria de Day 28 no está disponible en el Drive actual y no se ha vuelto a cotejar en esta sesión. Por integridad, el estado correcto es:

`PRIOR_AUDIT_REFERENCE_ONLY; PRIMARY_TRANSCRIPT_NOT_RECOVERED; BODY_CLOSE_RULE_PENDING_RECHECK`.

No promover el cierre corporal de Day 28 a regla obligatoria de la estrategia definitiva 2026. Mantener separados el detector histórico y la regla 2026, que todavía no resuelve explícitamente cuerpo frente a mecha.

## Nueva pista secundaria — no equivale a transcripción

La nota de terceros titulada *Curso Completo de Day Trading Fede Esses* (5 páginas; Scribd indica que el título fue mejorado con IA y que fue cargada por `Mayer Gamer yt`) describe: (1) un solo FVG en el camino hacia la toma de liquidez; (2) invalidación cuando el cuerpo de la vela cierra a través del FVG; (3) esperar el cierre en la temporalidad elegida para el IFVG, sin mezclar un cierre de 3m con un FVG de 5m; (4) SL tras la última vela o el máximo/mínimo previo; y (5) objetivo en áreas de liquidez contraria, con EQL/EQH como posible TP final.

**Clasificación:** `SECONDARY_REFERENCE_ONLY; NOT_PRIMARY_VERIFIED`. Estos puntos se convierten en preguntas de comprobación para Day 28 (y el SL/TP para Day 17), no en reglas operativas confirmadas. Una segunda ficha de apuntes de estudio presenta restricciones adicionales (por ejemplo, máximo de tres velas y filtro horario de lunch); se dejan expresamente fuera porque no se verificaron en la fuente primaria y no deben añadirse por inferencia.

Fuente secundaria consultada: https://es.scribd.com/document/757197345/5-pasos-para-ser-rentable-en-day-trading.

## Siguiente paso

Recuperar el audio o subtítulos oficiales de la lección y verificar: definición de FVG, criterio de invalidación (cuerpo/mecha), temporalidad cuyo cierre se exige, momento de disponibilidad y cualquier excepción. Registrar timestamps y ejemplos antes de modificar detectores o adjudicar variantes.


## Actualizaci?n de recuperaci?n ? 7-dic-2026

Se recuper? y revis? el archivo de captions autom?ticos oficiales de YouTube que ya est? incluido en el corpus validado 50/50:
- VTT: 01_TRANSCRIPCIONES_VTT/Day_28_Inverse_Fair_Value_Gap.vtt
- TXT: 02_TRANSCRIPCIONES_TXT/Day_28_Inverse_Fair_Value_Gap.txt
- 906 segmentos; 15:55.319.
- VTT SHA-256: dcd7b22bc148a19c12b4f2c475bf5ec176ead955c846f24c1db8a239c4d0f003.

Esto corrige la lectura del estado anterior: los captions autom?ticos oficiales s? est?n disponibles en el corpus. Lo que sigue sin recuperarse en el Drive de Descript es el proyecto/audio independiente de Day 28 y no hay cotejo humano ni gr?ficos. La lecci?n se puede revisar como ASR_CONTENT_REVIEWED, no como transcripci?n humana verificada.

La revisi?n focalizada confirma:
- 02:44?02:49 y 12:03?12:13: el cuerpo de la vela cierra/desplaza m?s all? del FVG para invalidarlo.
- 13:09?13:24: el toque/relleno no invalida por s? solo; la mecha puede respetar la zona. Un ejemplo verbal es ambiguo sin el gr?fico.
- 04:10?04:16: menciona toma de liquidez previa.
- 07:19?07:50 y 09:24?09:37: un ?nico FVG claro en el camino hacia la liquidez; m?ltiples FVGs pueden hacer que la selecci?n no sea v?lida.
- 14:17?14:24: describe entrada directa en IFVG junto con toma de liquidez, en vez de esperar necesariamente BOS y retesteo.

Informe: Fede_Day28_IFVG_Source_Review_v1_2026-12-07.md.

Estado corregido: YOUTUBE_AUTO_CAPTIONS_RECOVERED; ASR_REVIEW_COMPLETE; HUMAN_AUDIO_AND_VISUAL_REVIEW_PENDING; DEFINITIVE_2026_BODY_VS_WICK_UNRESOLVED. El gate B-2026 permanece cerrado.
