# Fede — continuación de investigación documental

**Corte:** 6 de diciembre de 2026  
**Alcance:** exclusivamente Fede. No se modifica la implementación de NASDAQ Strategy Lab.  
**Estado de este documento:** hallazgos y pistas de investigación; no constituye cierre de auditoría.

## 1. Nueva ruta oficial de recuperación del Bootcamp

- Portal oficial: https://fedeesses.com/bootcamp
- El portal anuncia 50 clases en 5 módulos y exige registro mediante nueve preguntas para desbloquearlas.
- La página pública muestra que el contenido completo no está disponible en el HTML público sin pasar por el portal.
- Próximo paso: solicitar autorización del usuario antes de completar el registro o acceder a cualquier área que requiera datos personales. No registrar al usuario ni enviar respuestas en su nombre sin autorización explícita.

## 2. Nuevas fuentes públicas oficiales identificadas

- Canal principal: https://www.youtube.com/@FedeEsses
- Canal secundario de operaciones: Fede Esses Trades (canal oficial vinculado desde el canal principal).
- Playlist pública: `Esses Bootcamp | Curso De Trading Desde Cero` (50 videos).
- Playlist pública: `Estrategia IFVG - ICT x SMC` (27 videos).
- Video oficial de Turtle Soup: https://www.youtube.com/watch?v=wlsa-_ef7vI — `ICT Turtle Soup Strategy in Spanish`, publicado el 12-ago-2024. La metadata confirma que Fede publicó una explicación específica; falta revisar el video completo.
- Video oficial de indicador: https://www.youtube.com/watch?v=rYrrDLdnge4 — `ICT Killzone & Pivots - The ONLY Indicator I Use (and Why)`, publicado el 22-jun-2025. Metadata/descrición revisadas; falta inspeccionar pantalla, autor, parámetros y uso real.
- Video de sesión asiática: https://www.youtube.com/watch?v=sWvYbPwLZJY — `I Lost $13,800 USD Day Trading in 22 Minutes (How to Avoid It) - Live Session`, publicado el 18-may-2026. La descripción anuncia una clase de estrategia para el 1-jun-2026 a las 20:00; recuperar esa clase si sigue disponible.
- Video oficial de pérdida y recap: https://www.youtube.com/watch?v=R1bwwyZnets — `Ejecución en vivo de trade tomado pérdida + Weekly Recap | Esses Bootcamp Día 45`. El título está confirmado; contenido no revisado.
- La página de canal lista además videos de operaciones en vivo, un segundo canal de operaciones y un canal Esses Club con más material. Esos elementos amplían el corpus más allá de las 50 lecciones.

## 3. Nuevas pistas metodológicas encontradas en una copia secundaria

Se localizó un documento de Scribd titulado `Curso Completo de Trading Fede Esses` (133 páginas), subido por un usuario tercero, no por Fede. No es una fuente primaria verificada ni debe utilizarse para implementar reglas. Se utiliza solo como índice de conceptos y como lista de hipótesis para cotejar contra videos/audio originales.

URL: https://es.scribd.com/document/843552995/Curso-Fede-Esses-Completo

La copia contiene un esquema de ocho módulos distinto de la estructura oficial del Bootcamp 2025:

1. Introducción al trading.
2. Análisis técnico básico.
3. Análisis técnico intermedio.
4. Análisis técnico avanzado.
5. Risk Management.
6. Psicotrading.
7. Estrategia actual — modelo IFVG.
8. Desarrollo del trader y trading plan.

La diferencia entre este índice de ocho módulos y el Bootcamp oficial de cinco módulos indica que puede tratarse de otra versión/curso o de una compilación. No deben fusionarse sin identificar la fuente original y su fecha.

### 3.1 Conceptos nuevos que deben agregarse a la cola de investigación

- Turtle Soup: estructura interna/externa, manipulación de liquidez interna y desplazamiento hacia liquidez externa; posible confluencia con FVG, OB, BB, SMT e IFVG.
- NYMO / True Day Open: apertura de medianoche de Nueva York (00:00 ET), descrita como nivel de referencia/confluencia, no como señal autónoma.
- Macros ICT: la copia lista ventanas de expansión/manipulación intradía (09:50–10:10, 10:50–11:10, 13:10–13:40 y 15:15–15:45 ET). Horarios y uso completamente pendientes de cotejo; no programar ni usar como filtros.
- Unicorn Model: confluencia FVG + Breaker Block.
- Breaker Block: bloque roto/retesteado desde el lado contrario, usado como POI.
- Calificación de setups A+, A, B+ y B; la copia sugiere construir una escala de confluencias. Criterios exactos pendientes.
- Daily Bias Parte 2: sesgo pensado para la sesión, lectura de estructura diaria, POI, cierre del día anterior frente a PDH/PDL y luego bajar a temporalidades de ejecución.
- A+ confluences: Daily Bias, POI HTF (FVG/OB/BB), BOS/MSS 15m alineado con D/4H/1H, sweep de liquidez, IFVG y SMT NQ/SP como confluencia adicional.
- Turtle Soup premarket: identificar el modelo posible antes de apertura y buscar key level + liquidez interna + POI.
- Revisión de NYMO como equilibrio diario y zona de reacción con POI; no usarlo solo para definir tendencia.
- Macro windows como periodos donde puede aumentar la probabilidad de movimiento rápido/liquidez; no son condición obligatoria de entrada en la copia.
- CISD: Change In State of Delivery; la copia relaciona el concepto con apertura del order block, cambio de entrega y cierres corporales. Definición exacta y regla de confirmación pendientes.
- Orderflow multi-timeframe: la copia afirma mayor peso en 4H y uso para construir bias.
- Tipos de entrada: Market y Limit, con implicaciones de slippage/ejecución; falta separar contenido educativo genérico de reglas personales de Fede.
- Journal de todos los trades, incluidos días sin operación, con revisión semanal y mensual de patrones.
- Checklist emocional ante FOMO, pérdidas, revenge trading, incumplimiento de plan y decisión de parar hasta el día siguiente.
- Backtesting repetido (la copia menciona 100 pruebas) y corrección de errores; validar contra Day 36/41.

### 3.2 Reglas históricas potencialmente conflictivas con 2026

La copia secundaria describe, para su versión histórica IFVG:

- Un solo FVG en el camino a la liquidez; dos FVG consecutivos invalidarían ese escenario o exigirían subir de temporalidad.
- IFVG confirmado por cierre completo del cuerpo a través del FVG, en la misma temporalidad del FVG.
- Entrada market después de invertir el FVG, SL por encima/debajo de vela o swing previo, objetivo en liquidez contraria.
- Riesgo diario máximo de 1.5%, máximo una operación al día, solo setups A+ y no más de una pérdida por día.
- RR preferido de 1:2 a 1:4 según la copia.
- Para NQ, la copia indica SMT con S&P como confluencia.

Estas reglas son `SECONDARY_TRANSCRIPT_LEAD / HISTORICAL_CANDIDATE`, no `SOURCE_CONFIRMED`. Deben cotejarse con material oficial 2024/2025 y luego reconciliarse con la estrategia primaria 2026. No importarlas automáticamente: la fuente primaria 2026 ya confirma M1/M2/M3, riesgo 0.5–0.7% por trade y una operación por sesión cuando se operan ambas sesiones. La diferencia entre 1.5% diario histórico y 0.5–0.7% por operación 2026 requiere análisis de contexto, no suposición.

## 4. Diferencias que deben investigarse explícitamente

1. Bootcamp oficial público: 50 clases / 5 módulos. Copia secundaria: curso de ocho módulos con secciones adicionales (Daily Bias Parte 2, Turtle Soup, NYMO, Breaker Block, A+ setups, macros, CISD y plan de escalamiento). Identificar fecha, versión y si la copia corresponde a curso distinto.
2. Versión IFVG histórica: una FVG, cierre corporal, entrada market y RR 1:2–1:4 según copia secundaria. Versión 2026: tres modelos M1/M2/M3 y riesgo/gestión actualizados en audio primario. Reconciliar sin mezclar.
3. Risk cap histórico de 1.5% diario frente a riesgo 0.5–0.7% por trade en 2026.
4. Jerarquía histórica Weekly/Daily/4H/1H/15m/1m frente al contexto explícito 2026 de 1H/4H/15m y temporalidad de ejecución mostrada en ejemplos. Confirmar qué temporalidades siguen vigentes y con qué función.
5. Turtle Soup, NYMO, macros, Unicorn y A+ grading: comprobar si son reglas vigentes, confluencias opcionales o solo contenido histórico.

## 5. Estado de evidencia

- `PRIMARY_AUDIO_REVIEWED`: estrategia definitiva 2026 y Day 22.
- `PRIMARY_AUDIO_AVAILABLE / ASR_REVIEW_REQUIRED`: Day 37.
- `PRIMARY_PUBLIC_METADATA`: video oficial Turtle Soup, video de indicador, video Day 45, canal y playlists; no se ha revisado el contenido completo.
- `SECONDARY_TRANSCRIPT_LEAD`: copia de curso en Scribd; usar solo para generar tareas de cotejo.
- `NOT_REVIEWED`: la mayoría de las 50 lecciones y la playlist IFVG de 27 videos.

## 6. Siguientes tareas de investigación

1. Recuperar el contenido completo del portal oficial de Bootcamp (con autorización del usuario si requiere registro).
2. Revisar la playlist IFVG de 27 videos y mapear las tres variantes de entrada mencionadas en fuentes editoriales.
3. Revisar video oficial Turtle Soup y cotejar con la copia secundaria.
4. Revisar el video de ICT Killzone & Pivots y documentar script exacto/configuración visible.
5. Revisar el video Day 45, la clase de sesión asiática anunciada y los videos de operaciones ganadoras/perdedoras del canal Fede Esses Trades.
6. Cotejar uno por uno los conceptos nuevos de esta nota contra audio/video oficial.
7. Actualizar la matriz de 50 lecciones y el inventario de herramientas sin elevar ninguna pista secundaria a verificada.

**No modificar código ni marcar la investigación como terminada.**

## 7. Segunda pasada: jerarquía oficial del Bootcamp y nuevas fuentes de proceso

### 7.1 Estructura oficial de los cinco módulos

La página pública oficial `https://fedeesses.com/bootcamp` indexa la distribución del curso de esta forma:

| Módulo oficial | Tema | Clases |
|---|---|---:|
| 1 | Arrancar con base | 6 |
| 2 | Leer el mercado como Smart Money | 11 |
| 3 | Modelos de entrada y gestión de riesgo | 9 |
| 4 | Psicotrading | 9 |
| 5 | Tu sistema: plan, backtesting y escala | 15 |
| **Total** | | **50** |

Esta división oficial debe ser la taxonomía principal para el Bootcamp 2025. La copia de Scribd de ocho módulos se conserva aparte como posible curso/versión histórica, pendiente de procedencia.

### 7.2 Fuentes oficiales adicionales para el proceso completo

- Masterclass oficial: https://www.youtube.com/watch?v=yXh5EhnxCfo — `Los 6 Pasos para Convertirte en Trader Profesional`, publicada el 16-oct-2026. Metadata oficial revisada; contenido completo pendiente. Prioridad P0 porque puede resumir el proceso operativo actual y el camino de consistencia.
- Sesión asiática en vivo: https://www.youtube.com/watch?v=oDHku7ivJWM — `Trading the Asian Session in Pursuit of the TP Live - Live Session 6`, publicada el 26-may-2026. Su descripción anuncia una clase completa el 1-jun-2026 a las 20:00; recuperar esa clase asociada.
- Pérdida en vivo del canal secundario: https://www.youtube.com/watch?v=isxYJ7e4XLc — `Live Trading Perdiendo -$12,109 USD (perdí más de lo que esperaba)`, publicada el 12-dic-2025. Revisar para documentar ejecución, riesgo, respuesta a pérdida y diferencia entre reglas declaradas y comportamiento observado.
- Indicador oficial: https://www.youtube.com/watch?v=rYrrDLdnge4 — descripción confirma invitación a Q&A y sesiones premarket los martes y jueves. Estas grabaciones son una fuente recurrente que debe buscarse, no solo un único video.
- El canal principal indexado contiene 1.6K videos y la playlist IFVG 27 videos. No limitar la investigación a las 50 lecciones; clasificar los videos por metodología, ejemplo, actualización, sesión en vivo o material no operativo.

### 7.3 Nuevas tareas de cotejo extraídas de la copia secundaria

La copia de Scribd desarrolla temas adicionales que no deben quedar fuera del rastreo:

- Modelo Turtle Soup y su relación con liquidez interna/externa, key levels, POI y IFVG.
- NYMO / True Day Open a las 00:00 de Nueva York.
- Macros de ICT y sus ventanas horarias; comprobar zona horaria, vigencia y si son observación contextual o filtro.
- Breaker Block y Unicorn Model (FVG + Breaker Block).
- Clasificación de calidad de setups A+, A, B+ y B.
- Ordenflow con mayor peso atribuido a 4H.
- Daily Bias Parte 2, PDH/PDL y cierre diario.
- Journal de trades y días sin operar, revisión semanal/mensual y patrones repetitivos.
- Checklist de FOMO/revenge trading y reglas de parar tras pérdidas.
- Tipos de orden Market/Limit y relación con SL/TP.
- Un plan histórico de escalamiento de cuentas con Apex y un replicador que la copia denomina “Apex Investing”. No tratarlo como herramienta vigente ni como dato operativo actual sin confirmación primaria.

La copia se contradice en su propio encabezado: llama a la estrategia “3 pasos”, pero desarrolla cinco pasos. Esto refuerza que sus reglas solo son pistas de cotejo y no una transcripción primaria fiable.

## 8. Actualización de prioridades

**P0 nuevo:**
1. Recuperar y revisar la masterclass `Los 6 Pasos para Convertirte en Trader Profesional` (16-oct-2026).
2. Recuperar la clase de estrategia asiática anunciada para 1-jun-2026.
3. Revisar Day 38, Day 41, Day 42, Day 45 y Day 47 en fuente primaria.
4. Revisar el video de pérdida del canal Fede Esses Trades.
5. Revisar los 27 videos de la playlist IFVG, empezando por las tres variantes de entrada y actualizaciones 2024–2025.

**P1 nuevo:**
1. Revisar el video Turtle Soup del 12-ago-2024.
2. Revisar el video del indicador ICT Killzone & Pivots y las sesiones Q&A/premarket asociadas.
3. Cotejar NYMO, macros, Unicorn, Breaker Block, A+ grading y Daily Bias Parte 2 contra fuentes oficiales.

**Acceso:** el Bootcamp oficial requiere registro para abrir las 50 clases. No se ha completado el registro ni se han enviado respuestas en nombre del usuario. Si el portal exige datos personales, pedir autorización antes de continuar por esa vía.


## 9. Nueva revisión documental — estrategia histórica 2025 y control de atribución

**Fecha de actualización:** 6-dic-2026  
**Alcance:** investigación exclusivamente documental de Fede. No se modificó código ni se integró ninguna regla.

### 9.1 Transcripción secundaria extensa de la actualización 2025

Se localizó una transcripción extensa de terceros para el video de Fede **“La Mejor Estrategia Para Hacer Day Trading En 2025”**, publicado el 22-dic-2024. La fuente secundaria presenta el video como la estrategia que Fede aplicó durante 2024 y actualizó para 2025, y la denomina también “estrategia definitiva” o “mi estrategia de por vida”.

- Video oficial asociado a la evolución anterior: https://www.youtube.com/watch?v=rg6Pk9doyAU (2023-12-27; ICT x SMC / estrategia 2024).
- Transcripción secundaria de la actualización 2025: https://lilys.ai/es/notes/day-trading-strategy-20251030/best-day-trading-strategy-2025
- Estado: `SECONDARY_TRANSCRIPT_LEAD / REVIEW_REQUIRED_AGAINST_OFFICIAL_VIDEO`. No elevar a `PRIMARY_AUDIO_REVIEWED`.

### 9.2 Reglas históricas candidatas extraídas de la transcripción 2025

1. **Daily Bias:** comenzar en temporalidad diaria, identificar estructura por máximos y mínimos. La transcripción explica tendencia alcista mediante máximos y mínimos crecientes, y bajista mediante máximos y mínimos decrecientes. En el ejemplo, si la estructura diaria es alcista, evita buscar ventas.
2. **Contexto HTF:** bajar de Daily a 4H para estudiar estructura, posibles tomas de liquidez y POI; si 4H no está claro, bajar a 1H.
3. **Mapa de liquidez:** marcar máximos y mínimos relevantes como posibles pools de liquidez, asociados a órdenes resting/stops. Analizar de dónde viene el precio y hacia dónde podría dirigirse.
4. **Lectura de sweep (ejemplo, no regla universal):** un mínimo es barrido y el precio no logra desarrollar desplazamiento por debajo; Fede interpreta ese ejemplo como rechazo a continuar bajando. El ejemplo previo a la apertura usa la vela de 08:00 que barre un mínimo y cierra por encima de un máximo de una vela de 15m, inclinando la búsqueda hacia compras a la apertura. Debe comprobarse en pantalla/audio antes de formalizarlo.
5. **POI:** esperar reacción en un punto de interés. FVG es el POI destacado; también menciona Order Blocks y Breaker Blocks. El FVG se explica como ineficiencia entre velas que puede ser revisitada.
6. **Objetivo y obstáculos:** buscar una zona de liquidez relevante (ejemplo: swing high de 1H) y evaluar cuántos obstáculos hay en el camino al TP; operar contra la tendencia o con un FVG amplio en medio se presenta como escenario desfavorable.
7. **IFVG como continuación:** la transcripción describe el IFVG como modelo de continuación acompañado de toma de liquidez. En el ejemplo alcista, un cierre de vela por encima del FVG situado en el camino hacia la liquidez activa el modelo. No convertir ese ejemplo en regla simétrica sin verificar la explicación bajista original.
8. **No tomar el retroceso como modelo principal (versión 2025):** el hablante dice explícitamente que el setup descrito necesita ser de continuación y que no se debe tomar un retroceso. Esto difiere de la estrategia primaria 2026, que introduce M3 como modelo de retroceso.
9. **Filtro de FVG en el recorrido:** si hay dos FVG en el camino hacia la liquidez objetivo, la operación se considera no válida en esa versión; se debe escalar temporalidad hasta encontrar un único FVG. La transcripción contiene una frase ambigua al describir el ejemplo de 1m/2m/3m (menciona un único Order Block en 3m), por lo que ese ejemplo requiere audio/imagen.
10. **Stop Loss:** la transcripción distingue una práctica anterior (SL bajo el último swing low) de la actualización 2025 (SL bajo la vela que creó el IFVG).
11. **Take Profit:** ejemplo con TP en el primer swing high relevante. Se muestra un RR de 1:2.59, que es un ejemplo, no una regla universal.
12. **Alternativa si el IFVG no ofrece buen RR:** esperar un retroceso hacia el FVG y entrar desde esa zona. Debe distinguirse de convertir M3 en modelo principal; la propia fuente 2026 desarrolla M3 por separado.
13. **Duración y sesiones:** la transcripción dice que los trades pueden durar 4–5 minutos, 15 minutos, 30 minutos o una hora según la liquidez objetivo; afirma que el modelo puede aparecer en Londres, Asia y otras sesiones. Fede dice que lo opera en Nasdaq y que también aparece en Forex. Son descripciones de ejemplos/alcance, no límites temporales obligatorios.
14. **Proceso:** recomienda journal y backtesting, y recalca que el modelo de entrada no sustituye los pasos previos ni el trabajo psicológico.

**Pendiente de verificación:** recuperar y revisar el video oficial completo, confirmar los cinco pasos exactos y su numeración, comprobar el ejemplo de 08:00/15m y las capturas de los FVG, y distinguir regla general de ejemplo.

### 9.3 Corrección de atribución: transcripción de Killzones no pertenece a Fede

Se comprobó que una página de OpenTools titulada **“ICT Killzones & Indicator Settings”** atribuye expresamente el video a **TTrades**, no a Fede Esses. La transcripción menciona 100,000 suscriptores y un tutorial de TTrades. Por tanto:

- No usar esa transcripción para describir la configuración personal de Fede.
- No atribuir a Fede las horas de Asia/Londres/NY, colores, filtros de temporalidad ni opciones de pivots que aparecen en ese tutorial.
- La fuente oficial de Fede sigue siendo su video https://www.youtube.com/watch?v=rYrrDLdnge4, publicado el 22-jun-2025, titulado **“ICT Killzone & Pivots - The ONLY Indicator I Use (and Why)”**. La metadata confirma autoría y título, pero no se recuperó su transcripción ni la configuración visual.
- Estado del video de Fede: `PRIMARY_PUBLIC_METADATA / FULL_CONTENT_NOT_REVIEWED`.
- La transcripción de TTrades es una pista técnica general del script, no evidencia del uso de Fede.

### 9.4 Nuevos metadatos oficiales y estado de recuperación

- El canal principal de Fede muestra aproximadamente 109K suscriptores y 1.6K videos; también muestra una playlist oficial de 50 videos del Bootcamp y otra playlist IFVG de 27 videos. La cifra de videos hace inviable asumir que el Bootcamp es todo el corpus; se debe filtrar contenido de trading, actualizaciones, backtests, operaciones en vivo y Q&A.
- La masterclass **“Los 6 Pasos para Convertirte en Trader Profesional”** aparece publicada el 16-oct-2026; su descripción la presenta como un paso a paso para lograr retiros consistentes. El contenido completo sigue sin transcripción recuperada.
- Se intentó enviar el enlace de YouTube de la masterclass a la acción de transcripción de Descript; falló porque el enlace de YouTube devuelve una página HTML y no un archivo de medios descargable. No se creó proyecto ni se alteró el Drive.
- La búsqueda del Drive de Descript y la lista actual de proyectos confirman que siguen disponibles solo tres proyectos: estrategia definitiva 2026, Day 22 y Day 37. No se encontraron nuevos medios de Day 38/41/42/45/47.
- La página OpenTools de Killzones es de TTrades: atribución corregida antes de usar cualquier contenido técnico.

### 9.5 Nuevas tareas priorizadas

1. Conseguir una transcripción primaria o revisar directamente el video oficial 2025 y cotejar todos los puntos 1–14.
2. Recuperar una vía de transcripción para la masterclass del 16-oct-2026 sin crear proyectos duplicados ni consumir importaciones innecesarias.
3. Recuperar la transcripción primaria del video de Fede sobre ICT Killzone & Pivots; registrar script exacto, versión, autor, inputs visibles y settings realmente activados.
4. Revisar la playlist oficial IFVG de 27 videos, identificando las tres variantes de entrada históricas y los videos de actualización 2024–2025.
5. Mantener separados los datos del tutorial TTrades y los de Fede; no transferir settings de un canal al otro.
6. Seguir con Day 15/17/19 y Day 38/41/42/45/47, que continúan sin transcripción primaria disponible.

**Estado general:** investigación abierta. Esta actualización añade una transcripción secundaria útil y una corrección de atribución importante, pero no cierra la revisión primaria de 2025 ni la auditoría de herramientas.


## 10. Segunda pista secundaria de la metodología IFVG histórica

Se localizó otra vista de una compilación de curso subida por terceros a Scribd/Studocu. Contiene apartados técnicos más específicos, pero su procedencia, fecha y correspondencia exacta con una clase oficial de Fede no están demostradas. Todo lo siguiente queda en `SECONDARY_TRANSCRIPT_LEAD`; no es una regla verificada.

### 10.1 Reglas adicionales que deben cotejarse

- **Confirmación en la temporalidad del FVG:** la copia dice que se debe esperar el cierre de la vela en la misma temporalidad del FVG elegido; por ejemplo, no validar un FVG de 5m con un cierre de 3m. Esta regla es especialmente importante para evitar confirmaciones cross-timeframe incorrectas.
- **Quarterly Theory:** la copia afirma que Fede presta especial atención a la teoría de los cuartos durante la sesión de Nueva York para entender posibles ventanas de manipulación y distinguir Q1/Q2/Q3/Q4.
- **Ejecución top-down:** la copia describe un contexto de FVG en 1H, confluencia de Order Block y quiebre de estructura interno en 15m, y luego descenso a temporalidades menores para ejecutar.
- **Fallback cuando no aparece IFVG:** en un ejemplo sin IFVG, la copia dice que utiliza MSS en temporalidades menores (por ejemplo 1m) y observa qué FVG son respetados. Confirmar si es una variante autorizada de la estrategia histórica y si sigue vigente.
- **Confluencia SMT NQ/SP:** la copia presenta SMT con S&P como confluencia adicional al operar Nasdaq; no confirma que sea obligatoria.
- **Objetivos:** aparecen BSL/SSL y EQH/EQL como zonas de objetivo final en la descripción del setup.
- **Turtle Soup:** se describe identificar el posible modelo antes de la apertura, combinar un key level con un posible low/high de liquidez y un POI (BB/OB/FVG/OTE), esperar sweep y luego IFVG. Mantener como candidato hasta revisar el video oficial Turtle Soup.
- **Macros:** la copia menciona macros ICT como los últimos 10 minutos y primeros 10 minutos de cada hora, además de cuatro ventanas destacadas. Las horas exactas, zona horaria y uso personal de Fede no están comprobados; no programar filtros horarios desde esta pista.

### 10.2 Diferencias y preguntas que quedan abiertas

1. ¿La confirmación IFVG en la misma temporalidad del FVG es obligatoria en todas las variantes históricas o solo una regla del curso/versión antigua?
2. ¿El MSS de 1m es una alternativa al IFVG, una confirmación secundaria o solo un ejemplo donde no apareció IFVG?
3. ¿La confluencia SMT NQ/SP es requisito, filtro opcional o únicamente mejora de calidad?
4. ¿Quarterly Theory define timing de manipulación o modifica la selección de entrada?
5. ¿Las macros ICT son filtros personales de Fede o contenido educativo general?
6. ¿Los objetivos BSL/SSL/EQH/EQL son objetivos obligatorios, alternativas o ejemplos?
7. ¿Turtle Soup forma parte de la estrategia IFVG histórica, es un setup independiente o una confluencia?

### 10.3 Fuentes y límites

- Vista secundaria con contenido técnico: https://es.scribd.com/document/843552995/Curso-Fede-Esses-Completo
- Vista adicional de la misma compilación/índice en Studocu: https://www.studocu.com/es-ar/document/universidad-siglo-21/contabilidad-de-costos/curso-fede-esses-trading-ict-smc-modulos-completos-y-estrategias/159096823
- No asumir que los documentos son una transcripción literal de Fede; contienen señales de compilación, encabezados de módulos inconsistentes y texto que puede mezclar material de varias fuentes.
- Los datos no se incorporan a la estrategia 2026, no se convierten en filtros y no se usan para rellenar campos de backtesting.

**Nueva prioridad:** verificar primero la regla de confirmación IFVG same-timeframe, el fallback MSS, la confluencia SMT NQ/SP y el uso de Quarterly Theory en fuentes primarias Day 28/30/32/34 y en videos oficiales de la playlist IFVG.


## 11. Entrevista Mítico — fuente primaria oficial y capítulos relevantes

Se recuperó la metadata completa del video oficial de EL MÍTICO con Fede:

- URL: https://www.youtube.com/watch?v=W_x4Zg1RBVM
- Título: `Young Argentine Millionaire Reveals His Investment Portfolio | Fede Esses`
- Publicación: 24-sep-2026.
- Duración aproximada: 1 h 45 min.
- Descripción oficial: presenta a Fede hablando de su estrategia y de la operación simultánea de 47 cuentas de fondeo.
- Fuente: canal EL MÍTICO en YouTube (`PRIMARY_PUBLIC_METADATA`; todavía no hay transcripción completa revisada).

### Capítulos que deben revisarse con prioridad

| Timecode | Capítulo | Qué extraer |
|---|---|---|
| 06:22 | Trading the Nasdaq by Hourly Sessions | Si opera por ventanas, bloques horarios o cambios de comportamiento intrasesión |
| 10:57 | What is a Funding Account? | Tipo de cuentas y restricciones |
| 19:36 | His First Years of Losing Money | Evolución de errores, riesgo y psicología |
| 22:57 | Eight Income Streams Around Trading | Separar negocio/ingresos de reglas de trading |
| 43:39 | Replicating 47 Accounts with Conservative Management | Arquitectura de cuenta líder, replicador, sizing y riesgo agregado |
| 48:27 | Live Accounts | Tipo/estado de cuentas y operativa real |
| 51:27 | Artificial Intelligence vs. Trader Instinct | Qué tareas automatiza y qué deja a criterio humano |

**Límite:** el título y la descripción confirman los temas, pero no las reglas detalladas ni la exactitud de las cifras. No usar los capítulos como prueba de una regla hasta revisar el contenido hablado.

### Nuevas preguntas de investigación derivadas

1. ¿Qué significa exactamente “por sesiones horarias” al operar Nasdaq: sesión Asia/NY, ventanas de una hora, o ambas?
2. ¿Las reglas de entrada cambian según la hora o solo cambia la liquidez/volatilidad?
3. ¿Qué significa “conservative management” en las 47 cuentas: riesgo por cuenta, límite de pérdida agregado, sizing o distribución entre empresas?
4. ¿TradeSyncer es el replicador usado efectivamente, y cómo se conecta la cuenta líder con las cuentas seguidoras?
5. ¿Qué límites de riesgo y reglas de cada prop firm condicionan el número de cuentas?
6. ¿Qué parte de la lectura/ejecución considera discrecional frente a automatizable/IA?

Esta entrevista se agrega al corpus principal de investigación de Fede porque el propio episodio está dedicado a su estrategia y a su operativa multi-cuenta. La transcripción y revisión auditiva siguen pendientes.


## 12. Nueva discrepancia de riesgo y entradas escalonadas encontrada en material secundario

Una segunda vista de la compilación secundaria de Scribd contiene una afirmación adicional que requiere investigación prioritaria:

- Describe una primera entrada con **0.5%** al aparecer la primera confirmación clave (IFVG).
- Después describe una segunda entrada con **otro 0.5%** al aparecer MSS o un retroceso a un FVG respetado.
- Afirma que ambas entradas promedian el precio de entrada.
- El mismo documento contiene frases sobre entrar con IFVG directamente, usar SL detrás del último swing y apuntar a liquidez opuesta.

**Estado:** `SECONDARY_TRANSCRIPT_LEAD / HIGH_PRIORITY_CONFLICT`. No es una regla confirmada ni debe trasladarse al modelo 2026.

### Por qué importa

La estrategia primaria 2026 revisada declara riesgo de 0.5%–0.7% por operación. La copia secundaria podría describir:
- una variante histórica de scaling-in;
- dos entradas que juntas forman una única operación con riesgo total definido;
- o una transcripción/compilación que mezcló contenidos distintos.

No asumir que son dos riesgos independientes ni sumar porcentajes como exposición real sin revisar el audio y la colocación de stops.

### Preguntas P0 para Day 15, Day 17, Day 19, Day 28 y fuentes IFVG

1. ¿Fede utilizó entradas parciales o escalonadas en una versión histórica?
2. ¿El 0.5% de cada entrada es riesgo individual, riesgo incremental o porcentaje nominal de capital?
3. ¿La segunda entrada requiere MSS, FVG respetado, retroceso o alguna combinación?
4. ¿Se modifica el stop de la primera entrada al añadir la segunda?
5. ¿El riesgo total combinado se limita a 0.5%–0.7%, 1.0% histórico u otro valor?
6. ¿Esta mecánica fue eliminada o sustituida en la estrategia definitiva 2026?
7. ¿La regla de una operación por sesión cuenta una secuencia de dos fills como un solo trade?

Esta discrepancia se eleva a P0 porque afecta directamente la reconstrucción de riesgo, sizing, número de fills, definición de trade y resultados de backtesting.

### Otros candidatos que se mantienen en revisión secundaria

- Liquidity sweep como confluencia prácticamente obligatoria.
- FVG como POI/confluencia principal.
- IFVG confirmado por cierre completo del cuerpo a través del FVG.
- External Bias + Internal Bias alineados como condición de setup A+.
- MMXM / Market Maker Model como patrón de retroceso en HTF.
- Quarterly Theory y AMD (Accumulation–Manipulation–Distribution).
- SMT entre NQ y S&P como confluencia.
- Objetivos de liquidez opuesta BSL/SSL y EQH/EQL.

No elevar estos puntos a reglas actuales sin revisar sus videos/clases originales y fechar cada versión.


## 13. Nuevas sesiones oficiales en vivo — pérdidas y replicación

Se recuperaron dos fuentes adicionales del canal oficial de Fede con metadata pública:

### 13.1 Sesión de pérdida
- URL: https://www.youtube.com/watch?v=sWvYbPwLZJY
- Título: `I Lost $13,800 USD Day Trading in 22 Minutes (How to Avoid It) - Live Session`
- Publicación: 18-may-2026.
- Metadata consultada: 6,700 vistas y 403 likes en la captura indexada.
- Descripción: vuelve a anunciar una clase completa de estrategia para el 1-jun-2026 a las 20:00.
- Estado: `PRIMARY_PUBLIC_METADATA / FULL_CONTENT_NOT_REVIEWED`.
- Investigación requerida: qué provocó la pérdida, si fue un trade o varias cuentas replicadas, cuánto arriesgó realmente, qué reglas se incumplieron o se mantuvieron, cómo gestionó el stop, y qué cambió después. No inferir ninguna de estas respuestas desde el título.

### 13.2 Sesión con 30 cuentas
- URL: https://www.youtube.com/watch?v=EYw9RE4z4pQ
- Título: `Learn how I made +$1247 trading across 30 accounts - Live Session 5`
- Publicación: 22-may-2026.
- Estado: `PRIMARY_PUBLIC_METADATA / FULL_CONTENT_NOT_REVIEWED`.
- Investigación requerida: distinguir resultado por cuenta vs agregado, plataforma, trade copier, tamaño de posición por cuenta, simultaneidad, riesgo agregado, número de fills y reglas de las empresas de fondeo.

### 13.3 Clase completa anunciada para 1-jun-2026

Ambas descripciones (sesión de pérdida del 18-may y sesión de 30 cuentas del 22-may) anuncian `Full class with my detailed strategy on June 1st at 8 PM` y enlazan un video. La búsqueda pública por esa frase, fecha y nombre no permitió recuperar el URL de la clase. Mantenerla como `OFFICIAL_LINK_UNRESOLVED`; no reemplazarla con otro video.

### 13.4 Relevancia para el modelo completo

Estas dos sesiones son importantes porque permiten contrastar:
- la estrategia declarada en el audio 2026;
- las reglas de riesgo frente a una pérdida real;
- la diferencia entre riesgo por operación y exposición replicada en múltiples cuentas;
- el comportamiento del trade copier y los límites por prop firm;
- la disciplina de terminar la sesión después de TP/SL.

No usar las cifras de ganancias/pérdidas del título como resultados auditados. La investigación debe revisar la ejecución y las reglas, no validar marketing por sí solo.


## 14. Revisión de la ventana Asia 2026 y protección fail-closed — 6-dic-2026

### 14.1 Evidencia y ambigüedad

La transcripción primaria de `Mi estrategia DEFINITIVA de trading para 2026` (audio `definitive_2026_strategy.f140.m4a`, 22:25.94) indica en 07:24–08:36 que:
- Asia: “ocho a nueve y media”, en horario de Nueva York.
- NY AM: 09:30–11:00, en horario de Nueva York.
- Fede recomienda conectarse 15 minutos antes y cerrar los gráficos al finalizar.

La transcripción no incluye AM/PM en la ventana Asia. El contexto de sesión hace que 20:00–21:30 ET sea la interpretación más plausible; 08:00–09:30 AM ET sería una franja premarket inmediatamente anterior a NY AM, no una sesión asiática. Sin embargo, esa plausibilidad no reemplaza una etiqueta visual o confirmación verbal primaria.

### 14.2 Fuentes públicas adicionales para resolverla

- Video oficial `The Best Trading Strategy for the Asian Session` (Fede Esses, 28-may-2026): https://www.youtube.com/watch?v=6gD2P6kXFsQ. Es una fuente primaria prioritaria para revisar la ventana exacta, pero su audio/transcripción no está en el Drive de Descript conectado.
- Video oficial `Trading the Asian Session in Pursuit of the TP Live - Live Session 6` (26-may-2026): https://www.youtube.com/watch?v=oDHku7ivJWM. Confirma que Fede publicó una sesión operada como Asia, pero el título/descripción no especifican el horario de ejecución.
- Perfil editorial MarketFramework: https://www.marketframework.com/traders/fede-esses. Señala que Fede opera por ventanas y publicó una estrategia de sesión asiática; es una pista secundaria, no prueba del reloj exacto.
- La búsqueda de materiales secundarios encuentra horarios nocturnos para Asia, pero no se promueven a regla de Fede 2026 sin cotejo primario.

### 14.3 Corrección preventiva del guardrail local

La versión local anterior interpretaba 08:00–09:30 como horario de mañana y podía autorizar operaciones durante el premarket de Nueva York por una ambigüedad de transcripción. Para no convertir una inferencia en permiso operativo, se aplicó una protección fail-closed en la copia local:
- `Session.ASIA` devuelve `SessionPhase.UNRESOLVED`.
- `request_trade(session=ASIA, ...)` devuelve `ASIA_WINDOW_UNRESOLVED`.
- No se autoriza 08:00 AM ni 08:00 PM hasta confirmar la etiqueta del gráfico o una fuente primaria equivalente.
- NY AM sigue autorizado de 09:30 a 11:00 ET.
- No se modifica ni borra el historial de resultados/snapshots.

La suite se ejecutó desde extracción limpia de v12: **151/151 unittest**, **151/151 pytest con `-W error -p no:asyncio`** y `py_compile` aprobado. La corrección es local y no está integrada en el repositorio original.

### 14.4 Intentos de recuperación y límites

- Se volvieron a buscar los medios/transcripciones de Day 15, Day 17, Day 19 y Day 38. Los resultados públicos confirman identidad/metadata de los videos, pero no recuperan el contenido hablado completo.
- El Drive de Descript accesible continúa mostrando solo tres proyectos: estrategia definitiva 2026, Day 22 y Day 37. No aparecen los audios de Day 15/17/19 ni los videos Day 38/41/42/45/47.
- Se intentó una consulta de solo lectura a Agent Underlord para cotejar auditivamente el nombre del journal en la fuente 2026; el agente devolvió un error de acceso al proyecto. No se inició edición, no se cambió la composición ni se publicó nada. Se envió a Descript feedback genérico sobre la diferencia entre permisos de lectura/exportación y permisos del agente.
- No se usó Desktop Commander Remote.

**Estado de salida:** `ASIA_WINDOW_UNRESOLVED; LOCAL_GUARD_FAIL_CLOSED; NY_AM_GUARD_ACTIVE; PRIMARY_RISK_TRANSCRIPTS_PENDING`. No se han creado señales ni trades, no hay backtest/P&L validado y la integración al repositorio original sigue bloqueada.

## 15. Ampliación del corpus IFVG y recuperación de transcripciones — 6-dic-2026

### 15.1 Corpus oficial separado del Bootcamp

La metadata pública del canal oficial `@FedeEsses` muestra aproximadamente 1.6K videos, una playlist del Bootcamp de 50 videos y otra playlist `Estrategia IFVG - ICT x SMC` de 27 videos. La playlist IFVG debe auditarse como corpus separado; el Bootcamp no representa por sí solo todo el material de metodología de Fede.

La lista completa de los 27 elementos y el ID de la playlist no se recuperaron desde las rutas consultadas. No declarar revisada la playlist ni inventar su URL.

### 15.2 Videos oficiales IFVG localizados

| Video | Fecha | URL | Estado |
|---|---|---|---|
| La Mejor Estrategia Para Hacer Day Trading En 2024 - ICT x SMC | 27-dic-2023 | https://www.youtube.com/watch?v=rg6Pk9doyAU | `PRIMARY_PUBLIC_METADATA; CONTENT_REVIEW_PENDING` |
| Secrets of My IFVG Strategy | 26-feb-2024 | https://www.youtube.com/watch?v=h5I5_FT42H8 | `PRIMARY_PUBLIC_METADATA; CONTENT_REVIEW_PENDING` |
| Inverse Fair Value Gap - Leaked Class #2 | 03-abr-2024 | https://www.youtube.com/watch?v=cMCl9lxQeEs | `PRIMARY_PUBLIC_METADATA; CONTENT_REVIEW_PENDING` |
| Inverse Fair Value Gap — Esses Bootcamp Day 28 | 16-mar-2025 | https://www.youtube.com/watch?v=NTnjdu_rwWI | `PRIMARY_PUBLIC_METADATA; CONTENT_REVIEW_PENDING` |

La secuencia cronológica permite rastrear evolución del IFVG. Ninguno de estos metadatos demuestra por sí solo las reglas habladas.

### 15.3 Pista editorial sobre tres variantes y dos preferidas

MarketFramework afirma que Fede enseñó tres tipos de entrada IFVG en 2024 y luego, en 2025, volvió a enseñar dos que consideraba más eficaces. También menciona un video explicador 2025 titulado `¿Qué es un iFVG y cómo usarlo para mejorar tus entradas?` con más de 63K vistas.

La página indica que el perfil es editorial y no está avalado por Fede. Por ello, la afirmación queda `EDITORIAL_LEAD`; no se identificó con certeza el ID del explicador 2025 y no se inventa. La cantidad, definición y preferencia de las variantes siguen pendientes de fuente primaria.

### 15.4 Asia: metadata oficial y contexto secundario

Se revalidaron los dos videos oficiales:
- https://www.youtube.com/watch?v=6gD2P6kXFsQ — `The Best Trading Strategy for the Asian Session`, 28-may-2026.
- https://www.youtube.com/watch?v=oDHku7ivJWM — `Trading the Asian Session in Pursuit of the TP Live - Live Session 6`, 26-may-2026.

Ambos son `PRIMARY_PUBLIC_METADATA`, no transcripciones revisadas. La ventana de la estrategia 2026 sigue sin AM/PM. Una compilación secundaria contiene horarios nocturnos genéricos de Asia, pero no acredita el horario operativo de Fede en 2026. El guardrail Asia permanece bloqueado.

### 15.5 Nueva ruta de transcripción

Se localizó TranscriptYT, que anuncia transcripción de videos públicos de YouTube con timestamps y un nivel gratuito limitado sin registro; la documentación programática API requiere clave. No se envió ningún video, no se creó cuenta ni se consumieron créditos. La vista web de esta sesión no permite enviar el formulario interactivo. Estado: `RECOVERY_PATH_IDENTIFIED`, no `TRANSCRIPT_RECOVERED`.

Descript sigue mostrando solo los tres proyectos previos; no hay nuevos medios de Day 15/17/19 ni de Asia. No repetir la importación fallida de URLs de YouTube como si fueran archivos multimedia directos.

### 15.6 Estado y decisiones

- No cambió código, M1/M2/M3, risk guard ni reglas 2026.
- No se promovió ninguna regla histórica a `VERIFIED`.
- No se resolvió el riesgo escalonado `0.5% + 0.5%` frente al riesgo primario `0.5%–0.7%` por operación.
- No se usó Desktop Commander Remote; no hubo commits ni publicación de la Issue.
- No se ejecutaron pruebas nuevas porque no hubo cambios de código. La última regresión v12 permanece como referencia: 151/151 unittest, 151/151 pytest (`-W error -p no:asyncio`) y `py_compile` aprobados.

**Siguiente foco:** transcribir Day 15/17/19 y las dos fuentes de Asia; luego revisar en orden cronológico los cuatro videos IFVG y recuperar la lista de 27 videos.
