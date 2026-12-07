# Fede — Day 22: Daily Bias y alineación multi-timeframe

**Versión:** 1.1  
**Corte:** 6 de diciembre de 2026  
**Fuente:** audio primario en Descript, proyecto `Fede Bootcamp Day 22 - Daily Bias primary audio review`  
**Composición:** `Day 22 - Daily Bias`  
**Duración:** 35:01.17  
**Enlace al proyecto:** https://web.descript.com/82f9f438-f218-42a7-8fc7-8541c79b09e0  
**Estado:** `SOURCE_DOCUMENTED; OPERATIONAL_SPEC_PARTIAL; HISTORICAL_2025_ONLY; REPOSITORY_NOT_AUDITED`.

## 1. Alcance y reglas de procedencia

Esta especificación documenta exclusivamente lo que Fede explica en Day 22. Es material histórico del Bootcamp y no se mezcla con la estrategia definitiva 2026. Los ejemplos del gráfico no se convierten en reglas universales.

La transcripción está en español y fue exportada directamente desde la composición de Descript con timecodes por párrafo. Se normalizan para lectura algunos errores ASR evidentes (por ejemplo, variantes fonéticas de “fair value gap”); esa normalización contextual no equivale a una verificación auditiva literal de cada término.

No se asigna `VERIFIED` a una regla operativa ni a una implementación: la fuente describe metodología, pero el repositorio real de NASDAQ Strategy Lab no está disponible para inspección.

## 2. Jerarquía de temporalidades

| Temporalidad | Función descrita por Fede | Evidencia | Estado |
|---|---|---:|---|
| Weekly | Contexto general de semanas previas y zonas de liquidez que podrían alcanzarse durante la semana. Fede dice que suele revisarla los lunes. | 01:58–02:22; 08:20–08:40 | `SOURCE_CONFIRMED; CONTEXT_ONLY` |
| Daily | Dirección del día; estructura diaria; FVG; cercanía a PDH/PDL; lectura del cierre de la vela anterior. | 02:39–03:02; 10:21–15:48 | `SOURCE_CONFIRMED` |
| 4H / 1H | Estructura principal, BOS, liquidez y POIs; pilares para decidir la dirección operativa. | 03:02–03:20; 04:16–05:17; 06:42–07:06 | `SOURCE_CONFIRMED` |
| 15m | Revisar Order Flow, estructura y POIs respetados/no respetados; comprobar alineación con 1H/4H. | 04:55–05:51 | `SOURCE_CONFIRMED; INTERPRETATION_PARTIAL` |
| 5m / 3m / 1m | Bajar a ejecución solo si 4H/1H y luego 15m aportan claridad. | 06:42–07:06; 19:39–21:51 | `SOURCE_CONFIRMED; EXECUTION_DETAILS_PARTIAL` |
| 30m | Aparece en ejemplos de lectura/confirmación junto con 15m; no se formula como paso obligatorio universal. | 10:05; 33:35 | `SOURCE_CONFIRMED; EXAMPLE_ONLY` |

Fede expresa una secuencia de alineación 4H con 1H, 1H con 15m y 15m con 5m (05:17–05:51). Si 4H o 1H no tienen claridad, no recomienda seguir bajando temporalidades para forzar una entrada; se espera que se tome una de las dos zonas de liquidez (compras o ventas) y se observa la reacción en temporalidades medias (06:27–07:22).

Si Weekly y Daily difieren, Fede dice operar en base a Daily y 4H; Weekly queda como vista general (08:00–08:20). Esto no debe reescribirse como que Weekly nunca importa: la fuente sí lo utiliza como contexto.

## 3. Paso a paso de Daily Bias

1. Revisar Weekly como contexto (especialmente al inicio de semana): semanas anteriores y pools de liquidez relevantes. (01:58–02:22)
2. Identificar la tendencia y estructura de Daily; marcar FVG y proximidad a PDH/PDL. (02:39–03:02)
3. En 4H y 1H, revisar dirección estructural, BOS, liquidez y POIs. (03:02–03:20; 04:16–04:55)
4. Si existe claridad HTF, bajar a 15m para evaluar Order Flow y respeto/rechazo de POIs. (04:55–05:51; 06:42–07:06)
5. Si 15m también es claro, bajar a 5m, 3m o 1m para buscar ejecución. Si no hay claridad 4H/1H, no bajar a fabricar una señal. (06:42–07:22)
6. Buscar confluencias a favor de la tendencia mayor: toma de liquidez, reacción a POI, quiebre estructural de temporalidad inferior y reacción/respeto de FVG o IFVG. (05:51–06:08; 19:21–21:51)

La fuente no proporciona un score numérico ni una cantidad mínima universal de confluencias.

### Validez de una toma de liquidez previa a la apertura y referencia horaria histórica

En el ejemplo de 20:18–20:57, Fede aclara que una toma de liquidez en 1H ocurrida antes de las 09:30 (en el ejemplo, alrededor de las 08:00) puede seguir siendo suficiente como contexto para la ejecución posterior; no exige repetir después de la apertura la toma del mismo máximo. Esto no convierte el sweep previo en una entrada autónoma: a continuación describe buscar una nueva toma de liquidez o una reacción a FVG/OB con confirmación estructural en temporalidad inferior (20:38–21:51). Estado: `SOURCE_CONFIRMED; CONTEXT_RULE; HISTORICAL_2025_ONLY`.

En 17:55–18:05, mientras revisa un ejemplo gráfico, Fede dice que “nuestra sesión” arrancaría a las 09:00. El pasaje no establece zona horaria ni declara que sea un horario universal. Se conserva como `EXAMPLE_ONLY; TIMEZONE_UNSPECIFIED`; no sustituye ni modifica la ventana explícita NY AM 09:30–11:00 ET de la estrategia definitiva 2026.

## 4. Daily liquidity: PDH, PDL y PDCC

- **PDH:** máximo de la vela diaria anterior. (10:37–10:57)
- **PDL:** mínimo de la vela diaria anterior. (10:37–10:57)
- **PDCC:** Fede introduce el nombre “Previous Day Candle Close” y pide prestar atención a cómo cerró la vela diaria anterior. (12:29–13:25)

Fede propone preguntar hacia cuál de los dos niveles de liquidez (PDH o PDL) está más cerca/probablemente podría dirigirse el precio, pero condiciona la lectura a la tendencia y a las demás confluencias; no es una predicción garantizada. (11:16–11:53)

### PDH/PDL como confluencia, no como requisito obligatorio

En el ejemplo de 24:08–24:31, Fede contempla buscar una toma de liquidez del PDH para continuar hacia un mínimo, pero aclara que esa toma no ocurre y aun así el precio alcanza los mínimos. Resume que el PDH puede ayudar a identificar la toma de liquidez que busca, pero “no es una obligación”. Por tanto, en esta lección histórica no debe imponerse un filtro que exija barrer PDH/PDL antes de que el precio pueda continuar hacia otro objetivo. Estado: `SOURCE_CONFIRMED; NON_MANDATORY_CONFLUENCE; HISTORICAL_2025_ONLY`.

### Ambigüedad que debe conservarse

La fuente describe el PDCC como atención al cierre de la vela anterior y luego habla de desplazarse o fallar en desplazarse por encima del máximo/mínimo anterior (13:25–14:22; 15:31–15:48). En el ejemplo también utiliza “por encima del previous day candle close” de forma que no permite determinar con certeza si se refiere al precio de cierre como nivel independiente o al desplazamiento/cierre respecto del rango previo.

Por tanto:
- `PDH` y `PDL` sí quedan definidos como high/low de la vela diaria anterior.
- `PDCC` queda `SOURCE_TERM_CONFIRMED; OPERATIONAL_SEMANTICS_PARTIAL`.
- No programar todavía una única fórmula o línea PDCC hasta revisar el gráfico/audio y aclarar qué comparación exacta se usa.

## 5. Liquidez externa e interna

Fede describe un movimiento entre liquidez externa e interna:

- En Daily, llama **liquidez externa** a los máximos y mínimos de la temporalidad diaria.
- En Daily, llama **liquidez interna** a los vacíos/ineficiencias FVG de esa temporalidad.
- Explica el movimiento como externo → interno → externo. (16:24–17:23)
- En la explicación posterior de 4H, identifica como liquidez externa los swings high/low relevantes y como interna lo que queda dentro del último máximo y mínimo. (31:00–31:39)

Cuando se toma liquidez externa y falla el desplazamiento más allá de PDH/PDL, Fede considera que puede debilitarse la tendencia y busca confirmación estructural 1H/4H antes de esperar el recorrido hacia liquidez interna. (16:42–17:43)

Esta es una descripción de lectura de contexto; no especifica umbrales cuantitativos para definir “fallo de desplazamiento”, ni reglas universales para medir el tamaño o antigüedad de una ineficiencia.

## 6. Order Flow y BOS/MSS

Fede usa 15m para observar si el precio respeta FVGs, crea nuevos máximos/mínimos y genera liquidez, y para contrastar esa lectura con la estructura 4H/1H. (04:55–05:51)

Un BOS alcista en 15m no invalida automáticamente una estructura bajista de 4H/1H: puede ser un retroceso que rellena FVGs de temporalidades superiores. Fede da un ejemplo en el que 4H, Daily, 1H y Weekly eran bajistas y el movimiento alcista de 15m/30m se interpretó como retroceso hacia ineficiencias HTF. (09:24–10:21; 24:47–25:38)

La fuente favorece reaccionar a lo que el precio demuestra y no anticipar una reversión. Para buscar compras contra una estructura bajista, Fede exige en su ejemplo un quiebre estructural relevante en temporalidades mayores o una reacción desde una zona importante; no define una fórmula universal de reversión. (27:54–29:51; 30:34–31:39)

## 7. Herramientas, indicadores y componentes nombrados

| Elemento | Uso descrito | Evidencia | Estado |
|---|---|---:|---|
| PDH / PDL | Niveles de liquidez del día anterior. | 10:37–11:53 | `SOURCE_CONFIRMED` |
| PDCC | Lectura del cierre de la vela diaria previa. | 12:29–14:22 | `SEMANTICS_PARTIAL` |
| FVG | Ineficiencia/void; patrón de tres velas. | 16:42–17:05; 26:09–26:27 | `SOURCE_CONFIRMED; IMPLEMENTATION_UNSPECIFIED` |
| IFVG | FVG invalidado; en el ejemplo se combina con otro FVG respetado para una entrada de continuación. | 21:29–21:51 | `EXAMPLE_CONFIRMED; GENERAL_RULE_PARTIAL` |
| Order Block | POI para posible reacción y confluencia. | 04:16–04:55; 08:40–09:05; 21:29–21:51 | `SOURCE_CONFIRMED; SELECTION_RULE_PARTIAL` |
| EQH / EQL | Máximos/mínimos iguales como pools de liquidez. | 05:17–05:51 | `SOURCE_CONFIRMED` |
| BSL / SSL | Áreas de liquidez compradora/vendedora en 1H/4H. | 08:40–09:05 | `SOURCE_CONFIRMED` |
| Fibonacci / Equilibrium / Discount | Herramienta para localizar zona de descuento en Daily/4H y unirla a FVG u OB. | 08:40–09:05 | `SOURCE_CONFIRMED; PARAMETERS_PARTIAL` |
| Trendline liquidity | Liquidez en torno a trendlines. | 15:09–15:31 | `EXAMPLE_CONFIRMED` |
| SMT Nasdaq / S&P 500 | Mencionado como tema de un capítulo posterior; no se enseña una regla completa aquí. La transcripción de 33:58 tiene una variante ASR (“SMP”), por lo que solo queda confirmado que el concepto se anuncia para más adelante. | 26:49–27:15; 33:58–34:21 | `MENTIONED_ONLY; RULE_NOT_TAUGHT` |
| Weekend gap | Ineficiencia entre cierre del viernes y apertura de Asia del domingo; se comenta que puede rellenarse. | 29:51–30:34 | `PARTIAL; FUTURE_TOPIC` |

El FVG se describe como patrón de tres velas; Fede indica que un FVG de Weekly no está completo hasta que cierre la vela semanal. (26:09–26:27) No se fija en este audio una regla completa de cuerpo/mecha para validar un FVG o IFVG.

## 8. Reglas de abstención y cautela

- Si 4H/1H no dan claridad, no bajar a temporalidades inferiores para buscar una entrada. Esperar a que se tome buy-side o sell-side liquidity y observar la reacción. (06:27–07:22)
- En acumulación/lateralización, la fuente no recomienda forzar operaciones; espera una toma de liquidez y claridad posterior. (06:27–07:22; 18:02–18:25)
- No operar contra la tendencia mayor por el solo hecho de ver un BOS inferior. (09:24–10:21; 24:47–25:38)
- No anticipar una reversión sin confirmación relevante; Fede insiste en reaccionar al precio y no a la predicción propia. (25:14–25:38; 27:15–29:51)
- Si el mercado está lateral o no se desplaza con claridad por encima/debajo de highs/lows, se considera mal contexto para operar. (32:40–33:13; el audio de cierre vuelve sobre la idea de acumulación/lateralización)

No hay un filtro automático cuantitativo para detectar acumulación, sobrecompra, falta de claridad o un día de malas condiciones. En 34:21–34:39 Fede explica que no tomó un trade porque esperaba invalidar algunas zonas y el riesgo-beneficio no le parecía suficientemente bueno; es un ejemplo de abstención, no un umbral RR universal. No se encontró en la transcripción revisada un filtro operativo de noticias; no importar referencias de noticias desde otros pasajes o lecciones.

## 9. Ejemplo de entrada descrito (no universal)

En el ejemplo 19:21–21:51, con bias HTF bajista, Fede espera BOS a la baja en 15m y considera reacción a FVG en 5m/3m. En un ejemplo posterior identifica una toma de liquidez de un máximo en 1m, un IFVG (FVG invalidado) junto con un FVG respetado y una posible entrada de continuación; menciona stop por encima del último máximo y objetivo hacia el mínimo relevante.

Esto es un ejemplo de ejecución, no una regla universal de stop, objetivo, distancia, RR o secuencia obligatoria para todos los trades.

## 10. Elementos no definidos / no automatizar

- Fórmula inequívoca del PDCC.
- Definición cuantitativa de desplazamiento o fallo de desplazamiento.
- Umbrales para declarar estructura clara, acumulación, sobrecompra o lateralización.
- Regla universal de cuerpo/mecha para FVG/IFVG.
- Distancia, antigüedad o prioridad de FVG/OB.
- Fórmula de Fibonacci/Equilibrium y límites exactos de Discount.
- Score o número mínimo de confluencias.
- Regla completa de SMT Nasdaq/S&P 500.
- Filtro de noticias o calendario macro: no queda establecido por esta clase.
- Fórmula universal de stop loss, take profit, break-even o RR derivada de Day 22.
- Enumeración completa de “tres pilares” y “cinco puntos” en esta clase: Day 22 desarrolla el primer pilar y remite a conceptos de otras clases; no se debe rellenar la lista por inferencia.

## 11. Diferenciación respecto de la estrategia 2026

Day 22 aporta contexto histórico para el inventario de herramientas y la evolución metodológica de Fede. Sus conceptos no se convierten en requisitos obligatorios del modelo 2026 sin confirmación en la fuente 2026. En particular, la lectura PDH/PDL/PDCC, la lógica externa/interna y SMT no deben añadirse al clasificador M1/M2/M3 de 2026 por simple similitud terminológica.

## 12. Próxima verificación

1. Revisar visualmente los ejemplos de PDCC y liquidez externa/interna para cerrar su semántica sin adivinar.
2. Recuperar/revisar la fuente Day 37 en español para contrastar el inventario de “tres pilares” y “cinco puntos”.
3. Recuperar Day 15, Day 17 y Day 19 para la gestión de riesgo/SL/TP; las búsquedas actuales del Drive de Descript no los devolvieron.
4. Integrar al repositorio real solo después de recuperar acceso y comprobar el código existente.


## 13. Correcciones frente al inventario histórico anterior

La reexportación directa de la composición y el cotejo de los párrafos con timecodes permiten corregir dos atribuciones del inventario histórico anterior:

- **SMT:** no se enseña una regla de SMT entre 09:28–10:05. Ese tramo trata BOS/MSS, alineación de temporalidades y la lectura 15m/30m. SMT se anuncia como contenido posterior en 26:49–27:15 y vuelve a mencionarse en 33:58–34:21, con una variante ASR (“SMP”). Por ello se clasifica `MENTIONED_ONLY`, no como herramienta explicada en Day 22.
- **Noticias:** el tramo 10:13–10:58 trata el marco Daily, PDH/PDL y el cierre/desplazamiento de la vela anterior; no documenta una regla de noticias. La clase no establece un filtro cuantitativo de noticias.
- **30m:** sí aparece en ejemplos concretos junto con 15m (10:05 y 33:35), pero no como paso obligatorio universal.
- **Abstención por RR:** en 34:21–34:39 Fede dice que no tomó un trade porque esperaba invalidar zonas y el riesgo-beneficio no le parecía bueno. No se define un mínimo RR universal.

Estas correcciones sustituyen las atribuciones de timestamps anteriores que no coinciden con la exportación directa revisada.
