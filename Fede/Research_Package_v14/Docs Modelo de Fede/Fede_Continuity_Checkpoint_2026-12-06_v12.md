# Fede — checkpoint de continuidad
**Fecha:** 6 de diciembre de 2026

## Prioridad activa
Continuar exclusivamente con Fede. No avanzar Fabio ni modelo mixto hasta completar las herramientas y metodologías de Fede. Mantener separadas las fuentes históricas de 2025 y la estrategia definitiva 2026.

## Avances nuevos de esta sesión
- Se revisó el catálogo secundario del Bootcamp: 50 lecciones y 19.5 horas.
- Se confirmaron los IDs de miniatura de Day 15 (`pYtvoK5y_Uk`), Day 17 (`nDY8aNVU0mA`) y Day 19 (`-FO1uJdtWPU`), junto con títulos y duraciones. Las páginas no entregan sus transcripciones: el campo “Full Transcript” solo contiene texto promocional.
- Se confirmó que el Drive de Descript disponible contiene tres audios: estrategia definitiva 2026, Day 22 y Day 37. Day 15/17/19 no están en ese Drive.
- Reexportación directa de las tres transcripciones: estrategia 2026 y Day 22 salen en español; Day 37 sale en inglés con errores ASR/idioma. Day 37 queda `ASR_REVIEW_REQUIRED`; no usar su texto como literal ni automatizar términos dudosos.
- Se confirmó el video oficial de Day 37 en YouTube: `nc1xNRpbQqk`, Fede Esses, publicado el 25-mar-2025. La página confirma identidad, pero no expone subtítulos en la lectura disponible.
- Se intentó recuperación no destructiva con Agent Underlord. No pudo escuchar el audio ni generar una transcripción española; no creó una composición nueva ni alteró la composición original. `get_project` confirmó que la lista de archivos/composiciones sigue igual.
- La documentación oficial de Descript confirma el flujo: menú del archivo → Re-transcribe → elegir Spanish en vez de Auto. Para preservar la transcripción actual, debe hacerse sobre una copia del archivo/proyecto.
- Se buscaron Day 38, 41, 42, 44, 45 y 47 en Descript; no aparecieron medios/proyectos coincidentes.
- Regresión local del comparador: **14/14 pruebas aprobadas** con `-W error`; `py_compile` también aprobado. No se encontraron los Parquet/CSV reales en el contenedor, así que no hubo reconciliación real.
- Nueva búsqueda conectada de GitHub: solo aparece `entukio/Nasdaq_trading_strategy_lab` como resultado homónimo, sin permiso de escritura; la lista de repositorios propios sigue sin proyecto Fede/Nasdaq.
- Se volvió a cotejar el tramo de riesgo 2026: 0.5%–0.7% por trade, una operación por día o una por sesión si opera ambas, TP o SL y fin de sesión, y BE al primer swing intermedio que no sea objetivo; la posición exacta del nuevo SL sigue sin cuantificar.
- Se creó una matriz maestra que separa fuente, precisión de regla e implementación para los componentes 2026, Day 22/37 históricos, fuentes de riesgo pendientes y bloqueos técnicos.
- Se preparó un mapa de las 50 lecciones con estado de recuperación y prioridades.
- Revisión estática del comparador HFD 10s vs MultiAlphas 1m: se corrigió la ruta de salida de `reports`, los límites inclusivos de las ventanas de foco y el rechazo explícito de timestamps nulos.
- Pruebas sintéticas del comparador: **14/14 aprobadas**, con warnings tratados como errores. Compilación sintáctica de ambos archivos Python aprobada.

## Estado de evidencia B-2026
- 11/11 variantes reconciliadas.
- 6/6 contextos HTF reconstruidos.
- 48/48 controles de revisión visual anteriores aprobados.
- 0/6 eventos adjudicados.
- 0/35 campos manuales adjudicados para el evento 25-sep.
- 0 señales y 0 operaciones de backtest.
- Ningún P&L validado; trading real deshabilitado.

## Bloqueos verificados
- Los Parquet/CSV originales no están en la Library consultada.
- `DESKTOP-VA9BGV3` (host conocido del repositorio) está offline.
- `DESKTOP-NE02F0F` está online, pero no se ha asumido que contenga el proyecto ni se ha usado como sustituto.
- La cuenta GitHub conectada no muestra un repositorio `nasdaq-strategy-lab`. Se encontró `entukio/Nasdaq_trading_strategy_lab`, que pertenece a otro propietario y solo ofrece permiso de lectura; no usarlo como repositorio del usuario.
- Las transcripciones primarias de Day 15, Day 17 y Day 19 siguen pendientes.
- Los diez fallos conocidos de la suite completa del repositorio siguen pendientes de diagnóstico cuando se recupere el entorno original.

## Próximos pasos
1. Re-transcribir Day 37 en una copia del medio/proyecto, seleccionando Spanish y añadiendo el glosario técnico; luego cotejar el resultado contra el audio.
2. Recuperar audios/transcripciones primarias de Day 15, Day 17 y Day 19.
3. Cuando el host original vuelva a estar disponible, ejecutar el comparador corregido contra ambos Parquet reales y guardar hashes, cobertura, diferencias y ventanas.
4. Resolver el evento 25-sep sin completar campos por inferencia: POI HTF, secuencia de apertura, modelo M1/M2/M3, IFVG y elegibilidad temporal del sweep.
5. Continuar con los otros cinco eventos y sus 35 campos por evento.
6. Diagnosticar los diez fallos de la suite completa.
7. Revisar las lecciones restantes del catálogo, empezando por Day 38, Day 41/42/44/45 y Day 47, sin inferir reglas desde los títulos.

## Guardrails
- No mezclar Day 22/37 de 2025 con la estrategia definitiva 2026.
- No promover material de CourseHive/Scribd a fuente primaria.
- No inferir reglas de títulos, ejemplos o datos de mercado.
- No crear señales, backtests ni ejecución real antes de la adjudicación documentada.
- No modificar repositorios, crear commits, publicar o desplegar sin acceso correcto y autorización.

## Actualización de investigación — 6 de diciembre de 2026 (segunda pasada)

### Nuevas fuentes y rutas de recuperación
- Se localizó el portal oficial `https://fedeesses.com/bootcamp`. Anuncia 50 clases en 5 módulos: Arrancar con base (6), Leer el mercado como Smart Money (11), Modelos de entrada y gestión de riesgo (9), Psicotrading (9), Tu sistema: plan, backtesting y escala (15). Para abrir las 50 clases solicita registro mediante nueve preguntas. No se completó el registro ni se enviaron respuestas en nombre del usuario.
- Se identificó la playlist pública oficial `Estrategia IFVG - ICT x SMC` con 27 videos; debe revisarse como corpus separado del Bootcamp.
- Se confirmó metadata del video oficial `ICT Turtle Soup Strategy in Spanish` (12-ago-2024): https://www.youtube.com/watch?v=wlsa-_ef7vI. Su contenido completo sigue pendiente.
- Se confirmó metadata del video oficial `ICT Killzone & Pivots - The ONLY Indicator I Use (and Why)` (22-jun-2025): https://www.youtube.com/watch?v=rYrrDLdnge4. Falta revisar visualmente el indicador, autor/script y parámetros.
- Se localizó la masterclass oficial `Los 6 Pasos para Convertirte en Trader Profesional` (16-oct-2026): https://www.youtube.com/watch?v=yXh5EhnxCfo. Metadata revisada, contenido pendiente; prioridad P0.
- Se localizó la sesión asiática en vivo `Trading the Asian Session in Pursuit of the TP Live - Live Session 6` (26-may-2026): https://www.youtube.com/watch?v=oDHku7ivJWM. La descripción anuncia una clase completa para 1-jun-2026 a las 20:00; recuperar el enlace/clase asociada.
- Se identificó el video de pérdida `Live Trading Perdiendo -$12,109 USD (perdí más de lo que esperaba)` (12-dic-2025): https://www.youtube.com/watch?v=isxYJ7e4XLc. Contenido pendiente.
- Se confirmó el video de Day 45 por título: https://www.youtube.com/watch?v=R1bwwyZnets. Contenido pendiente.
- El canal principal indexado muestra 1.6K videos y una playlist IFVG de 27 videos; la investigación debe cubrir videos de actualización, ejemplos, sesiones en vivo y masterclasses además de las 50 lecciones.

### Nuevas pistas históricas no verificadas
- Se encontró una copia de curso en Scribd, subida por un usuario tercero (133 páginas), con un índice de ocho módulos distinto del Bootcamp oficial de cinco módulos. Clasificar como `SECONDARY_TRANSCRIPT_LEAD`; no tratarla como fuente primaria ni implementar reglas desde ella.
- La copia menciona Turtle Soup, NYMO/True Day Open, macros ICT, Unicorn Model (FVG + Breaker Block), Breaker Block, setups A+/A/B+/B, Daily Bias Parte 2, orderflow 4H, market/limit orders, journal de días sin operar, revisión semanal/mensual, checklist de FOMO/revenge trading y backtesting repetido.
- La copia describe una regla histórica de una sola FVG en camino a la liquidez, cierre corporal IFVG, 1.5% de riesgo máximo diario, máximo una operación diaria y RR preferido 1:2–1:4. Todo queda como `HISTORICAL_CANDIDATE`, pendiente de cotejo oficial y reconciliación con la estrategia primaria 2026 (riesgo 0.5%–0.7% por trade y M1/M2/M3).
- Se detectó inconsistencia interna: la copia llama a la estrategia “3 pasos” pero desarrolla cinco. Esto reduce su fiabilidad como transcripción literal.

### Trabajo documental guardado
- Se creó y actualizó `/Fede_Research_Continuation_2026-12-06.md` en Library con rutas oficiales, conceptos nuevos, diferencias entre versiones y prioridades P0/P1.
- No se modificó código, repositorios ni herramientas de trading.

### Próximas tareas prioritarias
1. Obtener autorización antes de completar el registro del Bootcamp si requiere respuestas/datos personales.
2. Recuperar y revisar la masterclass de seis pasos y la clase de sesión asiática.
3. Revisar Day 38, Day 41, Day 42, Day 45 y Day 47 en fuente primaria.
4. Revisar los 27 videos de la playlist IFVG y mapear variantes de entrada.
5. Revisar Turtle Soup y el indicador ICT Killzone & Pivots.
6. Cotejar cada pista de Scribd con video/audio oficial y mantenerla histórica/no verificada hasta entonces.

**La investigación sigue abierta. Fede continúa siendo el único alcance activo; Fabio y el modelo híbrido permanecen pausados.**


## Actualización de investigación — 6 de diciembre de 2026 (tercera pasada)

- Se recuperó una transcripción secundaria extensa del video de estrategia 2025 de Fede (publicado 22-dic-2024). Añade reglas candidatas: Daily Bias desde Daily; 4H/1H para estructura y POI; mapa de liquidez; sweep con fallo de desplazamiento en un ejemplo; FVG/OB/BB como POI; IFVG como continuación; filtro de un solo FVG en el recorrido; SL bajo la vela que creó el IFVG en la actualización 2025; TP en el primer swing relevante; journal y backtesting.
- La transcripción 2025 dice que el modelo principal es continuación y no un retroceso; la estrategia primaria 2026 incorpora M3 como modelo de retroceso. Mantener ambas versiones separadas y reconciliar cronológicamente.
- La transcripción secundaria contiene una ambigüedad en el ejemplo de escalado 1m/2m/3m y no debe elevarse a regla sin revisar el video oficial.
- Se detectó y corrigió una atribución errónea: la transcripción OpenTools “ICT Killzones & Indicator Settings” pertenece a TTrades, no a Fede. No usar sus settings para caracterizar la configuración de Fede.
- Se confirmó por metadata oficial el video propio de Fede sobre ICT Killzone & Pivots (22-jun-2025), pero sigue sin transcripción completa.
- El canal principal público muestra 1.6K videos y dos playlists relevantes: Bootcamp de 50 videos e IFVG de 27 videos. El corpus de investigación debe incluir videos de trading relevantes fuera del Bootcamp.
- La masterclass “Los 6 Pasos para Convertirte en Trader Profesional” (16-oct-2026) sigue sin transcripción. La URL de YouTube no pudo importarse directamente a Descript porque no es un enlace directo a archivo multimedia; no se creó proyecto.
- No se modificó código, repositorio ni implementación.

### Próxima prioridad
1. Revisar la fuente oficial del video de estrategia 2025 y confirmar sus cinco pasos, reglas de IFVG y ejemplos.
2. Obtener fuente/transcripción primaria para la masterclass de seis pasos.
3. Recuperar el contenido del video oficial del indicador de Fede y sus settings reales.
4. Seguir con Day 15/17/19 y Day 38/41/42/45/47.
5. Mapear los 27 videos IFVG y buscar Q&A/premarket que aporten reglas no presentes en el Bootcamp.

**Fede sigue siendo el único alcance activo; Fabio y el modelo híbrido permanecen pausados.**


### Pista adicional secundaria — IFVG y ejecución multi-timeframe
- Una copia secundaria del curso de Fede menciona esperar el cierre del IFVG en la misma temporalidad del FVG; no validar un FVG 5m con cierre 3m.
- También menciona Quarterly Theory en NY, posible fallback a MSS 1m cuando no aparece IFVG, SMT NQ/SP como confluencia, objetivos BSL/SSL/EQH/EQL y Turtle Soup como key level + liquidity + POI + sweep + IFVG.
- Todo permanece `SECONDARY_TRANSCRIPT_LEAD`; requiere cotejo con Day 28/30/32/34 y videos oficiales. No se usa para código ni para la estrategia 2026.


### Fuente primaria adicional: entrevista Mítico (24-sep-2026)
- Video oficial: `Young Argentine Millionaire Reveals His Investment Portfolio | Fede Esses`, https://www.youtube.com/watch?v=W_x4Zg1RBVM.
- Capítulos relevantes para revisar: 06:22 sesiones horarias de Nasdaq; 10:57 cuentas de fondeo; 19:36 primeros años de pérdidas; 43:39 replicación de 47 cuentas con gestión conservadora; 48:27 cuentas live; 51:27 IA vs instinto del trader.
- Metadata/description confirman los temas, pero no reemplazan la transcripción. Queda `PRIMARY_PUBLIC_METADATA / FULL_CONTENT_NOT_REVIEWED`.


### Discrepancia P0 adicional — posibles entradas escalonadas
- Una copia secundaria describe 0.5% en la primera entrada IFVG y otro 0.5% en una segunda entrada con MSS o retroceso a FVG, promediando el precio.
- Esto podría ser una variante histórica o una mezcla de fuentes. Entra en conflicto potencial con el 0.5%–0.7% por operación declarado en el audio primario 2026.
- No sumar ni aplicar estos porcentajes. Investigar Day 15/17/19/28 y fuentes IFVG para determinar riesgo por fill vs riesgo total por trade y si la mecánica fue retirada en 2026.


### Nuevas fuentes primarias de operativa en vivo
- `I Lost $13,800 USD Day Trading in 22 Minutes (How to Avoid It) - Live Session`, 18-may-2026: https://www.youtube.com/watch?v=sWvYbPwLZJY. Contenido pendiente; revisar pérdida, riesgo, stop y respuesta.
- `Learn how I made +$1247 trading across 30 accounts - Live Session 5`, 22-may-2026: https://www.youtube.com/watch?v=EYw9RE4z4pQ. Contenido pendiente; revisar trade copier, sizing, riesgo agregado y ejecución en 30 cuentas.
- Ambas descripciones enlazan una clase completa anunciada para 1-jun-2026 a las 20:00. El enlace de la clase no se pudo recuperar con búsqueda pública; queda `OFFICIAL_LINK_UNRESOLVED`.


## Actualización — horario Asia fail-closed y regresión v12 (6-dic-2026)

- La transcripción primaria 2026 da Asia 08:00–09:30 ET sin AM/PM. 20:00–21:30 ET parece la lectura contextual más probable, pero no está confirmada por el gráfico ni por otra fuente primaria.
- Se corrigió la copia local del Strategy Guard para bloquear toda solicitud Asia (`ASIA_WINDOW_UNRESOLVED`) hasta resolver la hora. NY AM 09:30–11:00 ET continúa activo.
- Se añadieron/ajustaron pruebas para asegurar que ni 08:00 AM ni 08:00 PM quedan autorizados por inferencia.
- Regresión limpia v12: 151/151 unittest; 151/151 pytest con warnings como errores; `py_compile` aprobado.
- El video oficial `The Best Trading Strategy for the Asian Session` (28-may-2026) y el live `Trading the Asian Session in Pursuit of the TP Live` (26-may-2026) quedan como fuentes primarias siguientes para confirmar la ventana. Sus transcripciones no están aún en el Drive de Descript.
- La consulta read-only a Agent Underlord para cotejar un nombre en el audio fue denegada por permisos; no se alteró el proyecto. Se envió feedback genérico a Descript.
- No se usó Desktop Commander Remote. No hubo commits, integración ni publicación de Issue.
- Estado global: 0/6 eventos B-2026 adjudicados; 0/35 campos manuales del 25-sep; Parquet reales ausentes; repositorio original offline; P&L y trading real no validados.

**Siguiente paso P0:** obtener la etiqueta visual del gráfico o una transcripción primaria del video asiático de mayo de 2026. Mantener Asia bloqueada hasta entonces.

### Continuidad 10 — ampliación del corpus IFVG
- Se confirmó metadata de una playlist IFVG oficial separada del Bootcamp (27 videos); el ID y los 27 elementos no se recuperaron.
- Se identificaron videos oficiales 2023/2024/2025: estrategia 2024, Secrets of My IFVG Strategy, Leaked Class #2 y Day 28. Son metadata-only; reglas habladas pendientes.
- Una fuente editorial no avalada por Fede afirma tres variantes IFVG en 2024 y dos preferidas en 2025. Se mantiene como pista, no como regla.
- Se identificó TranscriptYT como ruta de recuperación de captions; no se enviaron videos ni se consumieron créditos.
- Los dos videos de Asia se mantienen pendientes de transcripción; horario Asia continúa `AM_PM_UNRESOLVED` y bloqueado.
- No hubo cambios de código, pruebas, repositorio ni uso de Desktop Commander Remote.
