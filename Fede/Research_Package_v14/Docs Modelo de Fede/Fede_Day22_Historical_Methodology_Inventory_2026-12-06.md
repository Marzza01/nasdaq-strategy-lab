# Fede — Inventario histórico detallado de Bootcamp Day 22 (2025)

**Fuente primaria:** `fede_day22_daily_bias_audio.m4a`  
**Proyecto Descript:** Fede Bootcamp Day 22 — Daily Bias primary audio review  
**Duración registrada:** 35:01.17  
**Revisión/exportación:** 6 de diciembre de 2026  
**Clasificación:** `HISTORICAL_ONLY — 2025; no promoción automática a reglas definitivas 2026`  
**Corrección de integridad:** este inventario se ha reconciliado con `Fede_Day22_Daily_Bias_Source_Spec_v2.md`. Las atribuciones antiguas de SMT y noticias se sustituyen por las correcciones de la exportación primaria directa.

## 1. Secuencia de análisis y temporalidades

| Orden / temporalidad | Función descrita por Fede | Evidencia |
|---|---|---:|
| Weekly | Revisar lo ocurrido en semanas anteriores y ubicar posibles zonas de liquidez para la semana. Fede dice que suele realizar esta lectura los lunes. | 01:58–02:22 |
| Daily | Definir la dirección del día; revisar FVG, liquidez y PDH/PDL. | 02:22–03:02 |
| 4H y 1H | Leer estructura, BOS, liquidez y puntos de interés. | 02:39–03:02 |
| 15m | Leer order flow y comprobar qué FVG/POI se respetan o invalidan. | 03:42–05:17 |
| 5m | Alinear estructura con 15m y buscar liquidez/confirmaciones. | 05:17–05:51 |
| 3m y 1m | Marcos inferiores de ejecución, solo cuando hay claridad en los superiores. | 06:42–07:22 |
| 30m | Aparece en ejemplos de lectura y confirmación; no se formula como paso obligatorio universal. | 10:05; 19:53; 33:35 |

Fede describe la alineación de marcos como 4H con 1H, 1H con 15m y 15m con 5m (05:17–05:51). También señala que los conceptos son fractales, pero la lectura de liquidez interna/externa que define más adelante está acotada explícitamente al marco Daily.

## 2. Regla de claridad y abstención

- Si 4H y 1H tienen estructura y POI claros, se puede bajar a 15m; si 15m también está claro, se puede bajar a 5m, 3m o 1m para ejecutar (06:42–07:06).
- Si 4H o 1H no tienen claridad, Fede no recomienda seguir descendiendo para fabricar una entrada (07:06–07:22).
- En acumulación, propone esperar a que el precio tome liquidez de compras o de ventas y observar la reacción en temporalidades medias (07:22–07:38).
- Si Daily y Weekly difieren, indica operar en base a Daily y 4H (08:00–08:40).

**Clasificación:** regla histórica de Day 22. No se convierte en filtro obligatorio de la estrategia definitiva 2026 sin confirmación en fuente 2026.

## 3. Herramientas, patrones y vocabulario identificados

| Elemento | Uso descrito en Day 22 | Evidencia |
|---|---|---:|
| Daily Bias | Establecer la dirección del día y buscar operaciones en continuación con el sesgo. | 00:17–01:58 |
| Weekly context | Contexto de semanas anteriores y posibles objetivos de liquidez semanal. | 01:58–02:39 |
| BOS | Leer ruptura de estructura en 4H/1H y confirmar en marcos inferiores. | 02:39–03:02; 04:16–05:17 |
| MSS | Se menciona junto con BOS como parte de la lectura estructural. | 09:24–10:05 |
| Liquidity sweep / toma de liquidez | Buscar toma de liquidez a favor de la tendencia, con reacción posterior en POI. | 01:08–01:30; 05:51–06:27 |
| Order Block (OB) | Punto de interés donde el precio puede reaccionar. | 01:08–01:30; 02:39–03:02 |
| Fair Value Gap (FVG) | Ineficiencia/POI, zonas que pueden respetarse, rellenarse o invalidarse. | 02:39–03:02; 04:16–05:17 |
| Inverse FVG (IFVG) | FVG invalidado que se usa como modelo de entrada en temporalidades inferiores. | 09:05–09:24; 21:29–21:51 |
| EQH / EQL | Mínimos o máximos iguales como pools de liquidez relevantes. | 05:17–05:51 |
| BSL / SSL | Liquidez compradora y vendedora relevante en 1H/4H. | 08:40–09:05 |
| PDH / PDL | Máximo y mínimo de la vela diaria anterior. | 10:37–10:57 |
| PDCC | “Previous Day Candle Close”; atención al cierre de la vela diaria anterior. La comparación exacta con high/low previo no queda operacionalmente inequívoca. | 12:29–14:22; 15:31–15:48 |
| Trendline liquidity | Liquidez situada alrededor de líneas de tendencia. | 15:09–15:31 |
| Fibonacci / Equilibrium | Marcar equilibrium y zona discount en Daily/4H, combinándolos con FVG u OB. | 08:40–09:05 |
| SMT Nasdaq / S&P 500 | Se anuncia como tema de un capítulo posterior; Day 22 no enseña una regla operativa de SMT. | 26:49–27:15; 33:58–34:21 |
| Internal / external liquidity | En Daily, FVGs se describen como liquidez interna y máximos/mínimos diarios como liquidez externa. No generalizar esta definición a todos los marcos. | 16:42–17:05 |
| Filtro de noticias | La exportación primaria revisada no documenta un filtro de noticias en Day 22. La atribución anterior de 10:13–10:58 a noticias era incorrecta; ese tramo corresponde a Daily/PDH/PDL y cierre/desplazamiento de la vela previa. | No se confirma regla de noticias en Day 22 |

## 4. Procedimiento de Daily Bias descrito

1. Mirar Weekly para ubicar el contexto de semanas anteriores (especialmente el lunes).
2. Mirar Daily para la dirección del día, FVG y PDH/PDL.
3. Leer estructura y POI en 4H/1H.
4. Alinear el order flow de 15m y 5m con la estructura superior.
5. Marcar BSL/SSL y zonas de liquidez relevantes de 1H/4H.
6. Usar Fibonacci/Equilibrium y zona discount como confluencias con FVG/OB.
7. Cuando el precio llega a zonas de confluencia HTF, bajar para ejecutar mediante IFVG o BOS + FVG pullback.
8. No tratar un BOS/MSS de temporalidad inferior como cambio de dirección mayor sin revisar 4H/1H; Fede explica que puede ser solo un retroceso de la tendencia superior (09:24–10:05).

## 5. PDH, PDL y PDCC

- PDH = máximo de la vela diaria anterior.
- PDL = mínimo de la vela diaria anterior (10:37–10:57).
- Fede pregunta cuál de los dos pools está más cerca y cuál es más probable que el precio alcance, pero exige respetar la tendencia/contexto (11:16–11:53).
- Fede introduce PDCC como “Previous Day Candle Close” y pide observar el cierre de la vela diaria previa (12:29–13:25).
- En los pasajes siguientes habla de desplazamiento o fallo de desplazamiento respecto del máximo/mínimo anterior (13:25–14:22; 15:31–15:48), pero no queda claro si “PDCC” es el nivel de cierre por sí mismo o una comparación del desplazamiento/cierre con el rango anterior. Estado: `SOURCE_TERM_CONFIRMED; OPERATIONAL_SEMANTICS_PARTIAL`.
- No programar una fórmula única de PDCC hasta revisar los ejemplos visuales y aclarar la comparación exacta.
- Estos niveles pueden servir como liquidez para continuación o reversión, pero no son señales de entrada independientes.
- En 24:08–24:31 Fede aclara que el PDH puede ayudar a anticipar/ubicar una toma de liquidez, pero no es obligatorio que esa toma ocurra: en el ejemplo no se da y el precio aun así alcanza los mínimos. No convertir el sweep de PDH/PDL en requisito universal. `SOURCE_CONFIRMED; EXAMPLE_CONTEXT; HISTORICAL_2025_ONLY`.
- La lectura de liquidez interna/externa que explica en 16:42–17:05 se refiere expresamente a temporalidad Daily: FVG como interna; máximos/mínimos Daily como externa.
- Day 22 no enseña una regla de SMT entre Nasdaq y S&P 500; SMT se anuncia como tema posterior (26:49–27:15; 33:58–34:21).
- Day 22 no documenta un filtro operativo de noticias. La atribución anterior de 10:13–10:58 a noticias queda retirada; ese tramo trata Daily/PDH/PDL y el cierre/desplazamiento de la vela previa.

## 6. FVG y ejecución

- Fede describe el FVG como patrón de tres velas, con vacío entre la primera y la tercera; la vela semanal debe cerrar antes de considerar confirmado el FVG semanal (26:09–26:27).
- En ejemplos, una entrada inferior puede combinar toma de liquidez, reacción a OB/FVG, BOS en temporalidad baja e IFVG.
- Un ejemplo menciona stop por encima del último máximo (21:29–21:51); es un ejemplo, no una fórmula universal de stop.
- Si no hay desplazamiento/confirmación suficiente o el riesgo-beneficio no es bueno, Fede dice que no toma la operación (34:21–34:39).

## 7. Diferencia respecto a la estrategia definitiva 2026

La transcripción definitiva 2026 (22:25.9 de audio) no establece explícitamente Weekly, Daily Bias, PDH, PDL ni PDCC como filtros obligatorios. Sí establece:

- análisis de temporalidades grandes a pequeñas;
- comprender tendencia de 1H, 4H y 15m al ejecutar en 1m (13:28–13:53);
- los tres modelos de entrada M1/M2/M3;
- toma de liquidez, reacción a POI/FVG, IFVG y objetivo claro;
- ventana Asia expresada en la fuente 2026 como “08:00–09:30 ET”, sin AM/PM (20:00–21:30 ET es plausible, no confirmado; guardrail fail-closed), y NY AM 09:30–11:00 ET;
- riesgo 0.5%–0.7%, frecuencia y reglas de salida descritas en la auditoría 2026;
- abstenerse si el día presenta malas condiciones generales (12:21–12:39).

Por tanto, todo el inventario detallado de este documento permanece `HISTORICAL_ONLY` hasta que una fuente 2026 confirme expresamente su vigencia.

## 8. Estado de otras fuentes históricas de gestión de riesgo

Los metadatos públicos oficiales de YouTube confirman estos tres videos de Fede Esses:

| Lección | ID oficial | Fecha | Estado de transcripción |
|---|---|---:|---|
| Day 15 — Risk Management | `pYtvoK5y_Uk` | 2025-03-03 | No recuperada |
| Day 17 — Where to Place Your Stop Loss and Take Profit | `nDY8aNVU0mA` | 2025-03-05 | No recuperada |
| Day 19 — Calculate Risk and Entry Types | `-FO1uJdtWPU` | 2025-03-07 | No recuperada |

**Desambiguación de Day 15:** el ID `q-tkd0tBfeg`, encontrado en una nota secundaria, corresponde a otro Order Flow Bootcamp Day 15 del canal `cbrackn`, no al video oficial de Fede Esses. No debe usarse como sustituto ni mezclarse con el ID oficial `pYtvoK5y_Uk`.

No se extraen reglas de riesgo de Day 15/17/19 hasta recuperar las transcripciones correctas.

## 9. Próximas comprobaciones

1. Recuperar las transcripciones oficiales completas de Day 15, Day 17 y Day 19.
2. Contrastar sus reglas históricas con la estrategia definitiva 2026, sin mezclarlas.
3. Confirmar qué herramientas históricas siguen activas en 2026.
4. Cuando vuelva el acceso al repositorio, revisar la implementación real antes de marcar cada herramienta como `VERIFIED`.
5. Mantener los seis eventos B-2026 sin adjudicar hasta completar los campos manuales y la revisión causal.
